import importlib.util
import unittest

@unittest.skipUnless(importlib.util.find_spec('cv2'),'OpenCV required')
class FieldBoundaryTests(unittest.TestCase):
    def setUp(self):
        import cv2,numpy as np
        from football_intelligence.calibration import Landmark,fit_calibration
        from football_intelligence.models import PixelPoint,PitchPoint
        self.scope=dict(match_id='field',shot_id=0,frame_index=0,width=640,height=480)
        self.rgb=np.full((480,640,3),(35,110,35),dtype=np.uint8)
        cv2.rectangle(self.rgb,(60,60),(585,400),(245,245,245),2)
        points=[((60,60),(0,0)),((585,60),(105,0)),((585,400),(105,68)),((60,400),(0,68))]
        self.cal=fit_calibration([Landmark(str(i),PixelPoint(*a),PitchPoint(*b)) for i,(a,b) in enumerate(points)],**self.scope)

    def test_supported_near_edge_excludes_but_margin_protects_touchline(self):
        from football_intelligence.field_boundary import boundary_evidence,checked_membership
        from football_intelligence.models import PixelPoint
        e=boundary_evidence(self.rgb,self.cal)
        self.assertIn('near',e['supported_edges'])
        self.assertEqual(checked_membership(self.cal,PixelPoint(320,430),e,**self.scope),'outside')
        self.assertEqual(checked_membership(self.cal,PixelPoint(320,402),e,**self.scope),'boundary')

    def test_missing_current_paint_never_reuses_previous_support(self):
        from football_intelligence.field_boundary import boundary_evidence,checked_membership
        from football_intelligence.models import PixelPoint
        boundary_evidence(self.rgb,self.cal)
        self.rgb[:]=(35,110,35)
        e=boundary_evidence(self.rgb,self.cal)
        self.assertEqual(e['supported_edges'],[])
        self.assertEqual(checked_membership(self.cal,PixelPoint(320,430),e,**self.scope),'unknown')

    def test_support_for_different_edge_does_not_authorize_exclusion(self):
        from football_intelligence.field_boundary import checked_membership
        from football_intelligence.models import PixelPoint
        self.assertEqual(checked_membership(self.cal,PixelPoint(320,430),{'supported_edges':['far']},**self.scope),'unknown')

    def test_wrong_frame_scope_abstains(self):
        from football_intelligence.field_boundary import boundary_evidence,checked_membership
        from football_intelligence.models import PixelPoint
        e=boundary_evidence(self.rgb,self.cal)
        self.assertEqual(checked_membership(self.cal,PixelPoint(320,430),e,**(self.scope|{'frame_index':1})),'unknown')

    def test_current_line_can_follow_a_small_camera_shift_without_calibration(self):
        import numpy as np
        from football_intelligence.field_boundary import FieldBoundaryTracker,checked_membership
        from football_intelligence.models import PixelPoint
        tracker=FieldBoundaryTracker()
        first=tracker.update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id="field")
        self.assertIn('near_touchline',first)
        moved=np.roll(self.rgb,4,axis=0)
        current=tracker.update(moved,None,timestamp_s=.04,shot_id=0,frame_index=1,match_id="field")
        self.assertIn('near_touchline',current)
        self.assertEqual(checked_membership(None,PixelPoint(320,440),current,**(self.scope|{'frame_index':1})),'outside')
        self.rgb[:]=(35,110,35)
        self.assertNotIn('near_touchline',tracker.update(self.rgb,None,timestamp_s=.08,shot_id=0,frame_index=2,match_id="field"))

    def test_camera_cut_and_time_gap_clear_line_search_seed(self):
        from football_intelligence.field_boundary import FieldBoundaryTracker
        tracker=FieldBoundaryTracker()
        tracker.update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id="field")
        self.assertNotIn('near_touchline',tracker.update(self.rgb,None,timestamp_s=.04,shot_id=1,frame_index=1,match_id="field"))
        tracker.update(self.rgb,self.cal,timestamp_s=.08,shot_id=1,frame_index=2,match_id="field")
        self.assertNotIn('near_touchline',tracker.update(self.rgb,None,timestamp_s=.3,shot_id=1,frame_index=3,match_id="field"))

    def test_line_evidence_cannot_be_used_in_another_frame(self):
        from football_intelligence.field_boundary import FieldBoundaryTracker,checked_membership
        from football_intelligence.models import PixelPoint
        tracker=FieldBoundaryTracker()
        evidence=tracker.update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id='field')
        self.assertEqual(checked_membership(None,PixelPoint(320,440),evidence,**(self.scope|{'frame_index':1})),'unknown')

    def test_fragmented_touchline_can_propose_a_globally_supported_line(self):
        import cv2
        from football_intelligence.field_boundary import FieldBoundaryTracker
        self.rgb[:]=(35,110,35)
        for x in (0,160,320,480):
            cv2.line(self.rgb,(x,400),(x+115,400),(245,245,245),2)
        evidence=FieldBoundaryTracker().update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id='field')
        self.assertIn('near_touchline',evidence)
        self.assertGreaterEqual(evidence['near_touchline']['paint_fraction'],.65)

    def test_short_isolated_marking_does_not_become_a_touchline(self):
        import cv2
        from football_intelligence.field_boundary import FieldBoundaryTracker
        self.rgb[:]=(35,110,35)
        cv2.line(self.rgb,(260,400),(380,400),(245,245,245),2)
        evidence=FieldBoundaryTracker().update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id='field')
        self.assertNotIn('near_touchline',evidence)

    def test_dim_neutral_paint_is_recovered_without_metric_mask_change(self):
        import cv2
        from football_intelligence.field_boundary import FieldBoundaryTracker
        from football_intelligence.pitch_paint import paint_mask
        self.rgb[:]=(25,70,25)
        cv2.line(self.rgb,(0,400),(639,400),(85,85,85),2)
        self.assertFalse(paint_mask(self.rgb)[400].any())
        evidence=FieldBoundaryTracker().update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id='field')
        self.assertIn('near_touchline',evidence)

    def test_partial_person_occlusion_requires_distributed_visible_paint(self):
        import cv2
        from football_intelligence.field_boundary import FieldBoundaryTracker
        self.rgb[:]=(35,110,35)
        cv2.line(self.rgb,(0,400),(639,400),(245,245,245),2)
        people=[]
        for x in (50,210,370,530):
            cv2.rectangle(self.rgb,(x,380),(x+50,420),(15,15,15),-1)
            people.append({'kind':'person','bbox':dict(x_min=x,y_min=380,x_max=x+50,y_max=420)})
        evidence=FieldBoundaryTracker().update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id='field',detections=people)
        self.assertIn('near_touchline',evidence)
        self.assertGreaterEqual(evidence['near_touchline']['visible_fraction'],.6)
        all_hidden=[{'kind':'person','bbox':dict(x_min=0,y_min=380,x_max=640,y_max=420)}]
        evidence=FieldBoundaryTracker().update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id='field',detections=all_hidden)
        self.assertNotIn('near_touchline',evidence)

    def test_dull_green_turf_without_paint_does_not_pass(self):
        from football_intelligence.field_boundary import FieldBoundaryTracker
        self.rgb[:]=(60,90,60)
        evidence=FieldBoundaryTracker().update(self.rgb,self.cal,timestamp_s=0,shot_id=0,frame_index=0,match_id='field')
        self.assertNotIn('near_touchline',evidence)
