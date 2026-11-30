import math
import unittest
import json
import tempfile
from pathlib import Path

from football_intelligence.motion_window import fit_motion_window
from football_intelligence.motion_review import compare
from football_intelligence.config import AppConfig
from football_intelligence.model_assets import sha256
from test_telemetry import frame
from scripts.export_hosted_results import checked_speed_rows


class MotionWindowTests(unittest.TestCase):
    def test_known_motion_and_time_origin(self):
        for offset in (0.,3600.):
            rows=[(offset+t,10+3*t,20+4*t,0.) for t in (0.,.08,.2,.36,.52)]
            result=fit_motion_window(rows)
            self.assertEqual(result['status'],'estimated')
            self.assertAlmostEqual(result['speed_kmh'],18.)
            self.assertAlmostEqual(result['speed_pixel_range_kmh'][0],18.)
            self.assertAlmostEqual(result['speed_pixel_range_kmh'][1],18.)

    def test_endpoint_jitter_has_less_influence_than_two_point_speed(self):
        rows=[(i*.04,10+3*i*.04,20.,.3) for i in range(14)]
        rows[0]=(0.,9.8,20.,.3);rows[-1]=(.52,11.76,20.,.3)
        result=fit_motion_window(rows)
        endpoint=(rows[-1][1]-rows[0][1])/.52*3.6
        self.assertEqual(result['status'],'estimated')
        self.assertLess(abs(result['speed_kmh']-10.8),abs(endpoint-10.8))
        self.assertLessEqual(result['speed_pixel_range_kmh'][0],10.8)
        self.assertGreaterEqual(result['speed_pixel_range_kmh'][1],10.8)

    def test_middle_jump_cannot_hide_behind_good_endpoints(self):
        rows=[(i*.04,10+3*i*.04,20.,.15) for i in range(14)]
        t,x,y,r=rows[6];rows[6]=(t,x+1,y,r)
        result=fit_motion_window(rows)
        self.assertEqual(result['reason'],'inconsistent_motion_window')
        self.assertNotIn('speed_kmh',result)

    def test_zero_speed_and_uncertainty_are_distinct(self):
        result=fit_motion_window([(i*.04,10.,20.,.1) for i in range(14)])
        self.assertEqual(result['speed_kmh'],0.)
        self.assertEqual(result['speed_pixel_range_kmh'][0],0.)
        self.assertGreater(result['speed_pixel_range_kmh'][1],0.)

    def test_known_velocity_is_inside_bounds_for_bounded_noise(self):
        for phase in range(10):
            rows=[(i*.04,10+3*i*.04+.08*math.sin(i+phase),
                   20+2*i*.04+.08*math.cos(i+phase),.15) for i in range(14)]
            result=fit_motion_window(rows)
            self.assertEqual(result['status'],'estimated')
            self.assertLessEqual(result['speed_pixel_range_kmh'][0],math.hypot(3,2)*3.6)
            self.assertGreaterEqual(result['speed_pixel_range_kmh'][1],math.hypot(3,2)*3.6)

    def test_short_and_invalid_input(self):
        self.assertEqual(fit_motion_window([])['reason'],'insufficient_samples')
        self.assertEqual(fit_motion_window([(0,0,0,.1),(.1,0,0,.1),(.2,0,0,.1)])['reason'],'incomplete_window')
        for rows in [[(0,0,0,.1),(.1,0,0,.1),(.1,0,0,.1)],
                     [(0,0,0,.1),(.2,0,0,.1),(.6,0,0,-1)],
                     [(0,0,0,.1),(.2,float('nan'),0,.1),(.6,0,0,.1)]]:
            with self.assertRaises(ValueError):fit_motion_window(rows)


class MotionReviewTests(unittest.TestCase):
    def fixture(self,root,*,gap=False):
        tracks=root/'tracks.jsonl';review=root/'review';review.mkdir()
        frames=[frame(i/10,measurement_evidence={'status':'line_checked_estimate',
            'ground_evidence':'visible_feet_candidate','camera_stable':True,
            'pixel_localization_radius_m':.1}) for i in range(41)]
        if gap:frames[24]['detections'][0]['measurement_evidence']['camera_stable']=False
        tracks.write_text(''.join(json.dumps(f)+'\n' for f in frames))
        (review/'quality.jsonl').write_text(tracks.read_text())
        (review/'manifest.json').write_text(json.dumps({'status':'completed',
            'source_sha256':'fixture','tracks_sha256':sha256(tracks),'config':AppConfig().to_dict()}))
        return tracks,review

    def test_camera_gap_requires_new_complete_window(self):
        with tempfile.TemporaryDirectory() as folder:
            tracks,review=self.fixture(Path(folder),gap=True)
            result=compare(tracks,review)
        rows=result['samples']
        self.assertTrue(any(r['timestamp_s']<2.4 for r in rows))
        self.assertFalse(any(2.4<=r['timestamp_s']<3. for r in rows))
        recovered=[r for r in rows if r['timestamp_s']>=3.]
        self.assertTrue(recovered)
        for row in recovered:
            self.assertAlmostEqual(row['window']['speed_kmh'],10.8)

    def test_wrong_tracks_are_rejected_before_scoring(self):
        with tempfile.TemporaryDirectory() as folder:
            tracks,review=self.fixture(Path(folder))
            tracks.write_text(tracks.read_text()+'\n')
            with self.assertRaisesRegex(ValueError,'exact tracks'):compare(tracks,review)

    def test_export_only_accepts_matching_player_and_time(self):
        from copy import deepcopy
        frames=[frame(2.)]
        accepted=dict(frame_index=2000,timestamp_s=2.,track_id=1,window=dict(
            status='estimated',speed_kmh=10.8,speed_pixel_range_kmh=[9.,12.],duration_s=.5))
        withheld=dict(frame_index=2000,timestamp_s=2.,track_id=2,
                      window=dict(status='withheld',reason='inconsistent_motion_window'))
        self.assertEqual(len(checked_speed_rows({'samples':[accepted,withheld]},frames)),1)
        for field,value in [('frame_index',1999),('timestamp_s',2.1),('track_id',5)]:
            bad=deepcopy(accepted);bad[field]=value
            with self.assertRaises(ValueError):checked_speed_rows({'samples':[bad]},frames)
        with self.assertRaises(ValueError):checked_speed_rows({'samples':[accepted,accepted]},frames)

    def test_identity_and_reference_changes_restart_windows(self):
        for field in ('continuity_segment','coordinate_reference_id'):
            with self.subTest(field=field),tempfile.TemporaryDirectory() as folder:
                tracks,review=self.fixture(Path(folder))
                frames=[json.loads(l) for l in tracks.read_text().splitlines()]
                for row in frames[24:]:row['detections'][0][field]=1 if field=='continuity_segment' else 'new-pitch'
                tracks.write_text(''.join(json.dumps(f)+'\n' for f in frames))
                (review/'quality.jsonl').write_text(tracks.read_text())
                meta=json.loads((review/'manifest.json').read_text());meta['tracks_sha256']=sha256(tracks)
                (review/'manifest.json').write_text(json.dumps(meta))
                rows=compare(tracks,review)['samples']
                self.assertFalse(any(2.4<=r['timestamp_s']<2.9 for r in rows))
