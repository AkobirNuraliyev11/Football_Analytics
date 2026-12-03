"""Current-image support for pitch exclusion; never a metric accuracy claim."""
from dataclasses import fields
from .calibration import Calibration, CalibrationError, Landmark, transform
from .config import PitchConfig
from .models import PixelPoint, PitchPoint
from .pitch_paint import paint_mask


def calibration_from_record(raw):
    values = {f.name: raw[f.name] for f in fields(Calibration) if f.name in raw}
    values['pitch'] = PitchConfig(**raw['pitch'])
    values['landmarks'] = tuple(Landmark(p['name'], PixelPoint(**p['pixel']),
                                       PitchPoint(**p['pitch'])) for p in raw['landmarks'])
    return Calibration(**values)


def boundary_evidence(rgb, calibration):
    """Require broad paint support on the actual boundary, not interior markings.

    No stale boundary is carried over. Occlusion or bad fits cause abstention.
    Six pixels is an image tolerance, not proof of physical positional accuracy.
    """
    import cv2
    import numpy as np
    if calibration is None:
        return {'supported_edges': [], 'reason': 'calibration_unavailable'}
    h, w = rgb.shape[:2]
    if (w,h) != (calibration.width,calibration.height):
        return {'supported_edges': [], 'reason': 'raster_mismatch'}
    mask = paint_mask(rgb)
    distance = cv2.distanceTransform((~mask).astype(np.uint8),cv2.DIST_L2,3)
    length,width=calibration.pitch.length_m,calibration.pitch.width_m
    edges={'left':((0,0),(0,width)), 'right':((length,0),(length,width)),
           'far':((0,0),(length,0)), 'near':((0,width),(length,width))}
    result={}
    try:
        inverse=np.linalg.inv(calibration.matrix)
    except np.linalg.LinAlgError:
        return {'supported_edges': [], 'reason': 'singular_geometry'}
    tolerance=max(3.,w/213.)
    for name,(a,b) in edges.items():
        try:
            pixels=transform(inverse,np.linspace(a,b,1200))
        except CalibrationError:
            continue
        pixels=pixels[(pixels[:,0]>=0)&(pixels[:,0]<w)&(pixels[:,1]>=0)&(pixels[:,1]<h)]
        pixels=np.unique(pixels.astype(int),axis=0)
        if len(pixels)<80:
            continue
        span=float(np.linalg.norm(np.ptp(pixels,axis=0)))
        hits=distance[pixels[:,1],pixels[:,0]]<=tolerance
        # Spatial bins prevent a short marking/advertisement dominating support.
        axis=int(np.argmax(np.ptp(pixels,axis=0)))
        order=np.argsort(pixels[:,axis]);bins=np.array_split(hits[order],4)
        supported=span>=.25*w and all(float(b.mean())>=.5 for b in bins) and hits.mean()>=.65
        result[name]={'supported':bool(supported),'fraction':float(hits.mean()),'samples':len(pixels),'span_px':span}
    return {'supported_edges':[k for k,v in result.items() if v['supported']],
            'edges':result,'tolerance_px':tolerance,'reason':'current_boundary_paint_check'}


def checked_membership(calibration, anchor, evidence, **scope):
    """Outside requires support for the specific edge crossed by all probes."""
    import numpy as np
    line=evidence.get('near_touchline')
    evidence_scope=evidence.get('frame_scope')
    if evidence_scope is not None and any(scope.get(k)!=v for k,v in evidence_scope.items()):
        return 'unknown'
    if line and line.get('current_frame'):
        width,height=scope['width'],scope['height']
        if 3<=anchor.x<width-3 and 3<=anchor.y<height-3:
            clearance=anchor.y-(line['slope']*anchor.x+line['intercept'])
            if clearance>line['margin_px']+3*(1+abs(line['slope'])):
                return 'outside'
    if calibration is None:
        return 'unknown'
    state=calibration.field_membership(anchor,**scope)
    if state!='outside':
        return state
    probes=[[anchor.x+dx,anchor.y+dy] for dx in (-3.,3.) for dy in (-3.,3.)]
    try:
        xy=transform(calibration.matrix,probes)
    except CalibrationError:
        return 'unknown'
    supported=set(evidence.get('supported_edges',[]))
    tests={'left':np.all(xy[:,0]<-1.),'right':np.all(xy[:,0]>calibration.pitch.length_m+1.),
           'far':np.all(xy[:,1]<-1.),'near':np.all(xy[:,1]>calibration.pitch.width_m+1.)}
    return 'outside' if any(tests[k] for k in supported if k in tests) else 'unknown'


def boundary_paint_mask(rgb):
    """Boundary-only faint ridges; does not loosen metric calibration screens."""
    import cv2
    import numpy as np
    colors=rgb.astype(np.float32);w=rgb.shape[1]
    grass=((colors[:,:,1]>1.1*colors[:,:,0])&(colors[:,:,1]>1.1*colors[:,:,2])).astype(np.uint8)
    radius=max(3,round(w/320))
    nearby=cv2.dilate(grass,np.ones((2*radius+1,2*radius+1),np.uint8))>0
    gray=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    ridge=cv2.morphologyEx(gray,cv2.MORPH_TOPHAT,
        cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*radius+1,2*radius+1)))
    faint=(colors.min(2)>60)&(colors.max(2)-colors.min(2)<.22*colors.max(2))&(ridge>10)&nearby
    return paint_mask(rgb)|faint


class FieldBoundaryTracker:
    """Track a near touchline only when white paint is observed in this frame.

    A previous line supplies a search region, never a persisted exclusion mask.
    This image-space fallback does not create homography or metric positions.
    """
    def __init__(self):
        self.previous=None
        self.shot=None
        self.time=None
        self.frame=None
        self.match=None

    def update(self,rgb,calibration,*,timestamp_s,shot_id,frame_index,match_id,detections=()):
        import cv2
        import numpy as np
        if self.time is not None and timestamp_s<=self.time:
            raise ValueError('Boundary timestamps must increase')
        continuous=(self.shot==shot_id and self.match==match_id and self.frame is not None
                    and frame_index==self.frame+1 and self.time is not None and timestamp_s-self.time<=.12+1e-9)
        if not continuous:self.previous=None
        self.shot,self.time,self.frame,self.match=shot_id,timestamp_s,frame_index,match_id
        if calibration is not None and (calibration.match_id,calibration.shot_id,calibration.frame_index)!=(match_id,shot_id,frame_index):
            calibration=None
        evidence=boundary_evidence(rgb,calibration)
        evidence["frame_scope"]=dict(match_id=match_id,shot_id=shot_id,frame_index=frame_index,width=rgb.shape[1],height=rgb.shape[0])
        h,w=rgb.shape[:2];seeds=[]
        if self.previous is not None:seeds.append((*self.previous,.04*h))
        if calibration is not None:
            try:
                p=transform(np.linalg.inv(calibration.matrix),[[0,calibration.pitch.width_m],[calibration.pitch.length_m,calibration.pitch.width_m]])
                if abs(p[1,0]-p[0,0])>w*.15:
                    m=float((p[1,1]-p[0,1])/(p[1,0]-p[0,0]));b=float(p[0,1]-m*p[0,0])
                    if abs(m)<.3 and .55*h<m*w/2+b<h:seeds.append((m,b,.12*h))
            except (CalibrationError,np.linalg.LinAlgError):pass
        self.previous=None
        if not seeds:return evidence
        mask=boundary_paint_mask(rgb)
        occluded=np.zeros((h,w),dtype=bool)
        for item in detections:
            if item.get('kind')!='person':continue
            box=item['bbox']
            x1,y1,x2,y2=[int(box[k]) for k in ('x_min','y_min','x_max','y_max')]
            occluded[max(0,y1-3):min(h,y2+4),max(0,x1-3):min(w,x2+4)]=True
        mask[occluded]=False
        # Short paint segments may propose a line; the unchanged whole-width
        # support check below still decides whether it is safe to use.
        lines=cv2.HoughLinesP(mask.astype(np.uint8)*255,1,np.pi/1800,threshold=max(40,w//20),
                              minLineLength=w*.12,maxLineGap=w*.04)
        if lines is None:return evidence
        distance=cv2.distanceTransform((~mask).astype(np.uint8),cv2.DIST_L2,3)
        candidates=[]
        for x1,y1,x2,y2 in lines.reshape(-1,4):
            if abs(x2-x1)<w*.12:continue
            m=float((y2-y1)/(x2-x1));b=float(y1-m*x1)
            if not any(abs(m-sm)<=.08 and abs((m-sm)*w/2+b-sb)<=radius for sm,sb,radius in seeds):continue
            xs=np.arange(w);ys=np.rint(m*xs+b).astype(int);valid=(ys>=0)&(ys<h)
            if valid.mean()<.8:continue
            visible=valid.copy()
            visible[valid]&=~occluded[ys[valid],xs[valid]]
            if visible.mean()<.6:continue
            hits=np.zeros(w,dtype=bool)
            hits[visible]=distance[ys[visible],xs[visible]]<=max(2.,w/426.)
            bins=np.array_split(np.arange(w),4)
            if (hits[visible].mean()<.65 or any(visible[part].mean()<.4 or
                hits[part][visible[part]].mean()<.4 for part in bins)):continue
            candidates.append((float(hits[visible].mean()),m,b,float(visible.mean())))
        if candidates:
            score,m,b,visible_fraction=max(candidates)
            self.previous=(m,b)
            evidence['near_touchline']={'slope':m,'intercept':b,'paint_fraction':score,
                                       'margin_px':max(8.,h*.012),'current_frame':True,
                                       'visible_fraction':visible_fraction,'paint_method':'faint_ridges_person_masked'}
        return evidence
