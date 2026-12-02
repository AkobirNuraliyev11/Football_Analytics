import importlib.util
import unittest

from football_intelligence.classification import TeamRoleClassifier, ClassificationConfig, torso_feature


@unittest.skipUnless(importlib.util.find_spec("numpy"),"Install NumPy")
class ClassificationTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np=np
        self.classifier=TeamRoleClassifier()
        self.time=-.04
        self.colors=[(210,30,30)]*4+[(210,210,210)]*4

    def frame(self,colors=None,roles=None,shot=0,step=.04,points=None,segments=None,memberships=None):
        colors=colors or self.colors
        rgb=self.np.zeros((100,40*len(colors),3),dtype=self.np.uint8)
        records=[]
        for i,color in enumerate(colors):
            rgb[:,i*40:(i+1)*40]=color
            records.append({"track_id":i+1,"kind":"person","confirmed":True,"confidence":.95,
                "bbox":{"x_min":i*40,"y_min":0,"x_max":(i+1)*40,"y_max":100},
                "role_candidate":roles[i] if roles else "outfield",
                "pitch_position_candidate":points[i] if points else None})
            if memberships is not None:
                records[-1]['field_membership']=memberships[i]
            if segments is not None:
                records[-1]['continuity_segment']=segments[i]
        self.time+=step
        return self.classifier.update(rgb,records,timestamp_s=self.time,shot_id=shot)

    def warmup(self):
        for _ in range(10): result=self.frame()
        return result

    def test_two_teams_learned_without_manual_labels(self):
        result=self.warmup()
        self.assertEqual(len({x["team"] for x in result}),2)
        self.assertNotEqual(result[0]["team"],result[4]["team"])
        self.assertNotIn("unknown",{x["team"] for x in result})
        self.assertEqual(self.classifier.summary()["bootstrap_track_support"],[4,4])

    def test_sideline_person_loses_team_and_cannot_reuse_old_vote(self):
        self.warmup()
        row=self.frame(memberships=['outside']+['inside']*7)[0]
        self.assertEqual((row['team'],row['role']),('unknown','unknown'))
        self.assertEqual(row['classification_reason'],'outside_playing_area')
        self.assertNotIn(1,self.classifier.bootstrap)
        self.assertEqual(self.frame(memberships=['inside']*8)[0]['team'],'unknown')

    def test_sideline_people_cannot_initialize_teams(self):
        for _ in range(15):
            rows=self.frame(memberships=['outside']*8)
        self.assertIsNone(self.classifier.centers)
        self.assertEqual(self.classifier.bootstrap,{})
        self.assertTrue(all(r['role']=='unknown' and r['team']=='unknown' for r in rows))

    def test_sideline_official_is_retained_without_team(self):
        for _ in range(10):
            rows=self.frame(roles=['official']+['outfield']*7,
                            memberships=['outside']+['inside']*7)
        self.assertEqual((rows[0]['role'],rows[0]['team']),('official','unknown'))

    def test_recent_official_stays_visible_when_current_role_is_uncertain(self):
        for _ in range(10):
            self.frame(roles=['official']+['outfield']*7,memberships=['outside']+['inside']*7)
        for _ in range(4):
            row=self.frame(memberships=['outside']+['inside']*7)[0]
        self.assertEqual(row['team'],'unknown')
        self.assertNotEqual(row['classification_reason'],'outside_playing_area')
        for _ in range(20):row=self.frame(memberships=['outside']+['inside']*7)[0]
        self.assertEqual(row['classification_reason'],'outside_playing_area')

    def test_boundary_margin_does_not_exclude_players(self):
        original=self.warmup()
        rows=self.frame(memberships=['boundary']*8)
        self.assertEqual([r['team'] for r in rows],[r['team'] for r in original])

    def test_identity_break_discards_prior_team_and_role_votes(self):
        for _ in range(10):old=self.frame(segments=[0]*8)
        centers=self.classifier.summary()['team_centers']
        current=self.frame(segments=[1]+[0]*7)
        self.assertEqual(current[0]['team'],'unknown')
        self.assertEqual(current[0]['role'],'unknown')
        self.assertEqual(current[0]['classification_reason'],'identity_continuity_reset')
        self.assertEqual([r['team'] for r in current[1:]],[r['team'] for r in old[1:]])
        self.assertEqual(self.classifier.summary()['team_centers'],centers)
        for _ in range(6):current=self.frame(segments=[1]+[0]*7)
        self.assertEqual(current[0]['team'],old[0]['team'])
        self.assertEqual(current[0]['role'],'outfield')

    def test_identity_break_removes_unfinished_bootstrap_votes(self):
        self.classifier=TeamRoleClassifier(ClassificationConfig(min_bootstrap_tracks=10))
        for _ in range(6):self.frame(segments=[0]*8)
        self.assertIn(1,self.classifier.bootstrap)
        self.frame(segments=[1]+[0]*7)
        self.assertNotIn(1,self.classifier.bootstrap)

    def test_uniform_shadow_preserves_assignment(self):
        original=self.warmup()
        darker=[tuple(int(v*.35) for v in color) for color in self.colors]
        for _ in range(20): result=self.frame(darker)
        self.assertEqual([x["team"] for x in original],[x["team"] for x in result])

    def test_single_wrong_color_does_not_switch_team(self):
        original=self.warmup()
        changed=self.colors.copy();changed[0]=self.colors[4]
        result=self.frame(changed)
        self.assertEqual(result[0]["team"],"unknown")
        self.assertTrue(result[0]["classification_conflict"])
        self.assertFalse(result[0]["team_changed"])

    def test_sustained_new_color_corrects_identity_with_flag(self):
        original=self.warmup()
        changed=self.colors.copy();changed[0]=self.colors[4]
        flags=[]
        for _ in range(25):
            result=self.frame(changed)
            flags.append(result[0]["team_changed"])
        self.assertEqual(result[0]["team"],original[4]["team"])
        self.assertEqual(sum(flags),1)

    def test_single_color_does_not_force_two_teams(self):
        for _ in range(15): result=self.frame([(210,30,30)]*8)
        self.assertEqual(self.classifier.summary()["status"],"insufficient_kit_evidence")
        self.assertTrue(all(x["team"]=="unknown" for x in result))

    def test_shot_reset_retains_prototypes_but_not_track_votes(self):
        original=self.warmup()
        centers=self.classifier.summary()["team_centers"]
        result=self.frame(shot=1)
        self.assertTrue(all(x["team"]=="unknown" for x in result))
        for _ in range(6): result=self.frame(shot=1)
        self.assertEqual([x["team"] for x in original],[x["team"] for x in result])
        self.assertEqual(self.classifier.summary()["team_centers"],centers)

    def test_official_never_receives_team_and_not_in_bootstrap(self):
        roles=["outfield"]*8+["official"]
        colors=self.colors+[(220,220,30)]
        for _ in range(12): result=self.frame(colors,roles)
        self.assertEqual(result[-1]["role"],"official")
        self.assertEqual(result[-1]["team"],"unknown")
        self.assertEqual(sum(self.classifier.summary()["bootstrap_track_support"]),8)

    def test_goalkeeper_needs_distinct_kit_and_penalty_geometry(self):
        self.warmup()
        colors=self.colors+[(30,80,220)]
        roles=["outfield"]*8+["goalkeeper"]
        for _ in range(4): result=self.frame(colors,roles)
        self.assertEqual(result[-1]["role"],"unknown")
        points=[None]*8+[{"x_m":5,"y_m":34}]
        result=self.frame(colors,roles,points=points)
        self.assertEqual(result[-1]["role"],"goalkeeper")
        self.assertEqual(result[-1]["team"],"unknown")
        points[-1]={"x_m":52.5,"y_m":34}
        self.assertEqual(self.frame(colors,roles,points=points)[-1]["role"],"unknown")

    def test_dark_crop_stales_to_unknown(self):
        self.warmup()
        for _ in range(52): result=self.frame([(0,0,0)]*8)
        self.assertTrue(all(x["team"]=="unknown" for x in result))

    def test_clipped_and_tiny_crops_are_rejected(self):
        rgb=self.np.zeros((20,20,3),dtype=self.np.uint8)
        box={"x_min":0,"y_min":0,"x_max":2,"y_max":3}
        self.assertIsNone(torso_feature(rgb,box))

    def test_unknown_role_evidence_does_not_stay_confirmed_forever(self):
        self.warmup()
        for _ in range(52): result=self.frame(roles=["unknown"]*8)
        self.assertTrue(all(x["role"]=="unknown" and x["team"]=="unknown" for x in result))

    def test_desaturated_number_crop_not_forced_into_white_team(self):
        original=self.warmup()
        colors=self.colors.copy();colors[0]=(105,80,65)
        for _ in range(55):
            result=self.frame(colors)
            self.assertNotEqual(result[0]["team"],original[4]["team"])
        self.assertEqual(result[0]["team"],"unknown")

    def test_isolated_third_kit_does_not_block_bootstrap(self):
        colors=self.colors+[(20,230,30)]
        for _ in range(12): result=self.frame(colors)
        self.assertEqual(self.classifier.summary()["status"],"ready")
        self.assertNotEqual(result[0]["team"],result[4]["team"])
        self.assertEqual(result[-1]["team"],"unknown")

    def test_low_saturation_distinct_kits_can_initialize(self):
        colors=[(90,100,110)]*4+[(210,210,210)]*4
        for _ in range(12): result=self.frame(colors)
        self.assertEqual(self.classifier.summary()["status"],"ready")
        self.assertNotEqual(result[0]["team"],result[4]["team"])

    def test_invalid_configuration_and_time(self):
        with self.assertRaises(ValueError): ClassificationConfig(min_samples=0)
        with self.assertRaises(ValueError): ClassificationConfig(min_bootstrap_tracks=2)
        self.frame()
        with self.assertRaises(ValueError): self.frame(step=0)



    def test_sideline_official_candidate_is_visible_without_forced_role_or_team(self):
        row=self.frame(roles=['official']+['outfield']*7,memberships=['outside']+['inside']*7)[0]
        self.assertEqual((row['team'],row['role']),('unknown','unknown'))
        self.assertEqual(row['classification_reason'],'sideline_official_candidate')

if __name__=="__main__": unittest.main()
