"""Create review contact sheets of boundary-flagged people from the exact source."""
import argparse,json,sys
from pathlib import Path
from contextlib import closing
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from football_intelligence.model_assets import sha256
from football_intelligence.video import iter_frames


def review(source,tracks,output):
    import cv2,numpy as np
    proof=json.loads((tracks.parent/'review.json').read_text())
    if sha256(source)!=proof['source_sha256']:raise ValueError('Source mismatch')
    rows={r['frame_index']:r for r in map(json.loads,tracks.open())};images=[];index=[]
    output.mkdir(parents=True,exist_ok=False)
    with closing(iter_frames(source)) as frames:
        for f in frames:
            row=rows[f.frame_index]
            if abs(row['timestamp_s']-f.timestamp_s)>1e-6:raise ValueError('Frame timing mismatch')
            height,width=f.rgb.shape[:2]
            for d in row['detections']:
                if d.get('field_membership')!='outside':continue
                b=d['bbox'];x=int((b['x_min']+b['x_max'])/2);y=int(b['y_max'])
                cw,ch=min(200,width),min(150,height)
                left=max(0,min(width-cw,x-cw//2));top=max(0,min(height-ch,y-100))
                im=f.rgb[top:top+ch,left:left+cw].copy()
                cv2.rectangle(im,(int(b['x_min'])-left,int(b['y_min'])-top),(int(b['x_max'])-left,y-top),(255,50,30),1)
                cv2.putText(im,f"{f.frame_index} #{d['track_id']} {d['role']}",(3,14),cv2.FONT_HERSHEY_SIMPLEX,.38,(255,255,255),1)
                index.append(dict(frame_index=f.frame_index,track_id=d['track_id'],bbox=b,
                    sheet=len(images)//32,cell=len(images)%32,classification_reason=d['classification_reason']))
                images.append(cv2.resize(im,(200,150)))
    for offset in range(0,len(images),32):
        batch=images[offset:offset+32]
        while len(batch)%4:batch.append(np.zeros_like(batch[0]))
        sheet=np.vstack([np.hstack(batch[i:i+4]) for i in range(0,len(batch),4)])
        cv2.imwrite(str(output/f'review-{offset//32}.jpg'),cv2.cvtColor(sheet,cv2.COLOR_RGB2BGR))
    (output/'index.json').write_text(json.dumps(dict(source_sha256=proof['source_sha256'],tracks_sha256=sha256(tracks),observations=index),indent=2)+'\n')
    print(json.dumps({'observations':len(index),'sheets':(len(index)+31)//32}))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','tracks','output'):p.add_argument(name,type=Path)
    a=p.parse_args();review(a.source,a.tracks,a.output)
