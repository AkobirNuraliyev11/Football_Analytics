"""Recompute analytics after label changes, reusing only identical-box geometry."""
import json,sys
from pathlib import Path
from itertools import zip_longest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from football_intelligence.model_assets import sha256
from football_intelligence.config import AppConfig
from football_intelligence.telemetry import TelemetryEngine
from football_intelligence.tactical_io import build_tactics
from football_intelligence.benchmarks.classification_reference import score_classification_review
from build_events import build_events


def rebuild(root):
    base=root/'context-integrated-replay';target=root/'boundary-faint-trial'
    old_geometry=root/'context-transport-measurements';geometry=root/'boundary-faint-trial-measurements'
    manifest=json.loads((old_geometry/'manifest.json').read_text())
    review=json.loads((target/'review.json').read_text())
    if manifest['status']!='completed' or manifest['tracks_sha256']!=sha256(base/'tracks.jsonl'):
        raise ValueError('Geometry baseline provenance mismatch')
    if review['source_tracks_sha256']!=sha256(base/'tracks.jsonl') or review['source_sha256']!=manifest['source_sha256']:
        raise ValueError('Replay provenance mismatch')
    geometry.mkdir(exist_ok=False)
    engine=TelemetryEngine(AppConfig.from_dict(manifest['config']),experimental=True);count=0
    with (base/'tracks.jsonl').open() as before,(target/'tracks.jsonl').open() as after,(old_geometry/'quality.jsonl').open() as qualities,(geometry/'quality.jsonl').open('x') as out,(geometry/'estimates.jsonl').open('x') as estimates:
        for a,b,c in zip_longest(before,after,qualities):
            if None in (a,b,c):raise ValueError('Geometry frame counts differ')
            old,new,quality=map(json.loads,(a,b,c))
            for key in ('frame_index','timestamp_s','shot_id','match_id'):
                if old[key]!=new[key]:raise ValueError('Frame scope differs')
            if quality['frame_index']!=new['frame_index'] or quality['timestamp_s']!=new['timestamp_s']:
                raise ValueError('Geometry timing differs')
            if len(old['detections'])!=len(new['detections']) or len(new['detections'])!=len(quality['detections']):raise ValueError('Detection counts differ')
            records=[]
            for x,y,z in zip(old['detections'],new['detections'],quality['detections']):
                for key in ('track_id','kind','bbox','image_anchor','continuity_segment'):
                    if x.get(key)!=y.get(key) or x.get(key)!=z.get(key):raise ValueError('Geometry inputs differ: '+key)
                item=dict(z)
                for key in ('role','team','role_confidence','team_confidence','team_changed','classification_conflict','classification_reason','role_evidence','field_membership','measurement_link_eligible'):
                    item.pop(key,None)
                    if key in y:item[key]=y[key]
                if y.get('field_membership')=='outside':
                    item.update(pitch_position_candidate=None,measurement_evidence={},measurement_rejection='outside_playing_area')
                item.pop('telemetry',None);records.append(item)
            measured=engine.update(new|{'detections':records})
            for item,value in zip(records,measured['observations']):item['telemetry']=value
            quality['detections']=records
            out.write(json.dumps(quality,allow_nan=False)+'\n');estimates.write(json.dumps(measured,allow_nan=False)+'\n');count+=1
    if count!=review['frames']:raise ValueError('Incomplete replay')
    (geometry/'summary.json').write_text(json.dumps(engine.finish(),indent=2)+'\n')
    manifest.update(tracks_sha256=sha256(target/'tracks.jsonl'),write_preview=False,
        artifacts=['quality.jsonl','estimates.jsonl','summary.json'],
        geometry_reuse={'method':'Exact frame, identity, kind, box and anchor match; recomputed labels and telemetry',
            'source_quality_sha256':sha256(old_geometry/'quality.jsonl'),'source_manifest_sha256':sha256(old_geometry/'manifest.json')})
    (geometry/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    build_tactics(target/'tracks.jsonl',root/'boundary-faint-trial-maps',review=geometry,separate_identity_maturity=True,position_only=True,write_preview=False)
    build_events(target/'tracks.jsonl',target/'events.json')
    refs=root/'kit-sequence-references.json'
    with (target/'tracks.jsonl').open() as f:
        score=score_classification_review(json.loads(refs.read_text()),map(json.loads,f),source_sha256=manifest['source_sha256'])
    score.update(references_sha256=sha256(refs),predictions_sha256=sha256(target/'tracks.jsonl'))
    (target/'role-score.json').write_text(json.dumps(score,indent=2)+'\n')
    print(json.dumps({'frames':count,'role_score':score}))

if __name__=='__main__':rebuild(Path('data/upload-review'))
