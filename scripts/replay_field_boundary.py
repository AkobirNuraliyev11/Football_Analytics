"""Replay current-frame boundary and classification on exact saved boxes/IDs; no video output."""
import argparse,json,sys
from collections import Counter
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from football_intelligence.field_boundary import calibration_from_record,FieldBoundaryTracker,checked_membership
from football_intelligence.classification import TeamRoleClassifier
from football_intelligence.models import PixelPoint
from football_intelligence.model_assets import sha256
from football_intelligence.video import iter_frames


def replay(source,analysis,tracks,output,boundary_cache=None):
    manifest=json.loads((analysis/'manifest.json').read_text())
    source_hash=sha256(source)
    if source_hash!=manifest['source_sha256'] or manifest['status']!='completed':
        raise ValueError('Exact completed source required')
    output.mkdir(parents=True,exist_ok=False)
    cals={c.frame_index:c for c in (calibration_from_record(json.loads(l))
          for l in (analysis/'calibrations.jsonl').open())}
    cached={}
    if boundary_cache:
        proof=json.loads((boundary_cache.parent/"review.json").read_text())
        if (proof["source_sha256"]!=source_hash or proof["source_tracks_sha256"]!=sha256(tracks)
            or proof["source_calibrations_sha256"]!=sha256(analysis/"calibrations.jsonl")):
            raise ValueError("Boundary cache provenance mismatch")
        cached={r["frame_index"]:r["field_boundary_evidence"] for r in map(json.loads,boundary_cache.open())}
        if len(cached)!=manifest["processed_frames"]:raise ValueError("Incomplete boundary cache")
    classifier=TeamRoleClassifier();boundary=FieldBoundaryTracker();counts=Counter();raw_counts=Counter();changed=Counter();audit=[];n=0
    with tracks.open() as source_rows,(output/'tracks.jsonl').open('x') as dest,closing(iter_frames(source)) as video:
        from itertools import zip_longest
        for line,frame in zip_longest(source_rows,video):
            if line is None or frame is None:raise ValueError('Frame counts differ')
            row=json.loads(line)
            if row['frame_index']!=frame.frame_index or abs(row['timestamp_s']-frame.timestamp_s)>1e-6:
                raise ValueError('Frame timing differs')
            cal=cals.get(frame.frame_index);evidence=(cached[frame.frame_index] if cached else boundary.update(frame.rgb,cal,timestamp_s=frame.timestamp_s,shot_id=row["shot_id"],frame_index=frame.frame_index,match_id=row["match_id"],detections=row["detections"]));records=[];excluded=[];raw_out=[]
            scope=dict(match_id=row['match_id'],shot_id=row['shot_id'],frame_index=frame.frame_index,width=frame.rgb.shape[1],height=frame.rgb.shape[0])
            for d in row['detections']:
                item=dict(d);item.pop('telemetry',None)
                if d['kind']=='person':
                    anchor=PixelPoint(**d['image_anchor'])
                    raw=cal.field_membership(anchor,**scope) if cal else 'unknown'
                    state=checked_membership(cal,anchor,evidence,**scope)
                    item['field_membership']=state;counts[state]+=1;raw_counts[raw]+=1
                    if raw=='outside':raw_out.append(d['track_id'])
                    if state=='outside':excluded.append(d['track_id'])
                records.append(item)
            result=classifier.update(frame.rgb,records,timestamp_s=frame.timestamp_s,shot_id=row['shot_id'])
            for old,new in zip(row['detections'],result):
                new['measurement_link_eligible']=(new.get('confirmed') and new.get('continuity_safe')
                    and new.get('field_membership')!='outside' and not new.get('classification_conflict') and not new.get('team_changed'))
                for key in ('team','role'):
                    changed[key]+=old.get(key)!=new.get(key)
            row.update(detections=result,field_boundary_evidence=evidence)
            dest.write(json.dumps(row,allow_nan=False)+'\n');n+=1
            audit.append(dict(frame_index=frame.frame_index,raw_outside=raw_out,checked_outside=excluded,supported_edges=evidence['supported_edges'],near_touchline=evidence.get('near_touchline')))
    if n!=manifest['processed_frames']:raise ValueError('Incomplete replay')
    report=dict(frames=n,source_sha256=source_hash,source_tracks_sha256=sha256(tracks),
        source_calibrations_sha256=sha256(analysis/'calibrations.jsonl'),raw_membership=dict(raw_counts),
        checked_membership=dict(counts),changed_labels=dict(changed),
        scope='Fixed boxes and identities, current-image boundary check, causal reclassification. No detector or identity accuracy claim.',
        classifier=classifier.summary())
    (output/'review.json').write_text(json.dumps(report,indent=2)+'\n')
    (output/'boundary-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','analysis','tracks','output'):p.add_argument(name,type=Path)
    p.add_argument("--boundary-cache",type=Path)
    a=p.parse_args();replay(a.source,a.analysis,a.tracks,a.output,a.boundary_cache)
