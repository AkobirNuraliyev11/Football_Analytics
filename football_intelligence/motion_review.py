"""Check whole-window motion consistency on exact reviewed experimental inputs."""
from collections import Counter, deque
import json
from pathlib import Path
from football_intelligence.config import AppConfig
from football_intelligence.model_assets import sha256
from football_intelligence.motion_window import fit_motion_window
from football_intelligence.tactical_io import input_frames
from football_intelligence.telemetry import TelemetryEngine


def compare(tracks,review):
    paths=[tracks,review/'manifest.json',review/'quality.jsonl']
    hashes={str(p):sha256(p) for p in paths}
    meta=json.loads(paths[1].read_text())
    if meta['status']!='completed' or meta['tracks_sha256']!=hashes[str(tracks)]:
        raise ValueError('Completed review of exact tracks required')
    config=AppConfig.from_dict(meta['config'])
    engine=TelemetryEngine(config,experimental=True,separate_identity_maturity=True,
                           uncertainty_aware_displacement=True)
    histories={};rows=[];decisions=Counter()
    for frame in input_frames(tracks,review):
        result=engine.update(frame);active={};t=frame['timestamp_s']
        for item,value in zip(frame['detections'],result['observations']):
            fragment=value['fragment_id']
            if fragment is None:continue
            samples=histories.get(fragment,deque())
            point=item['pitch_position_candidate']
            radius=item.get('measurement_evidence',{}).get('pixel_localization_radius_m')
            if radius is None:continue
            samples.append((t,point['x_m'],point['y_m'],radius))
            # Retain the observed sample at or just before the cutoff, never a
            # synthesized endpoint. Duration is explicit in every output row.
            cutoff=t-config.analytics.smoothing_window_s
            while len(samples)>2 and samples[1][0]<=cutoff+1e-9:samples.popleft()
            active[fragment]=samples
            if value['status']!='measured':continue
            fitted=fit_motion_window(list(samples),minimum_duration_s=config.analytics.smoothing_window_s)
            if fitted['status']=='estimated' and fitted['speed_pixel_range_kmh'][1]>config.analytics.max_speed_kmh:
                fitted=dict(fitted,status='withheld',reason='speed_bound_exceeds_limit')
            decisions[fitted['reason'] or 'estimated']+=1
            rows.append(dict(frame_index=frame['frame_index'],timestamp_s=t,track_id=item['track_id'],
                             fragment_id=fragment,endpoint_speed_kmh=value['speed_kmh'],
                             endpoint_pixel_range_kmh=value['speed_pixel_range_kmh'],window=fitted))
        histories=active
    if any(sha256(p)!=hashes[str(p)] for p in paths):raise ValueError('Input changed during comparison')
    return dict(source_sha256=meta['source_sha256'],input_sha256=hashes,
                endpoint_summary=engine.finish(),window_decisions=dict(decisions),samples=rows,
                scope='Experimental constant-velocity fit only; not validated real-player speed. '
                      'All observed positions must fit within assumed pixel-localization disks. '
                      'No missing observations are filled. Bounds exclude calibration, camera, '
                      'scale, identity and foot-contact errors. No sprint or distance outputs.')


