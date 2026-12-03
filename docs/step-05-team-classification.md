# Step 5 — Stable team and role classification

## December 2, 2026 — faint paint and partial occlusion

Validation completed December 3: all 293 tests passed, including faint paint, partial occlusion and fully hidden-line rejection.

Boundary-only paint detection now recognizes dim neutral ridges with local contrast and nearby grass. The existing metric calibration paint mask is unchanged. Person boxes are masked out before line proposals and support scoring, so shirts cannot supply line evidence and occluded pixels do not count as absent paint. Acceptance still requires at least 60% of the image width to be visible, usable support in all four spatial bins and 65% paint support over visible samples. Completely hidden lines remain unknown; no stale mask or unsupported camera-motion extrapolation is used.

On the same 375-frame clip, supported near-touchline frames increased 94 → 104 and hidden staff observations 38 → 48. All 112 boundary-flagged crops were visually reviewed by the agent; none of the reviewed on-field players or assistant-referee observations is hidden. Frames 194–199 still cause zero exclusions. The selected role/team scores remain 82/96 and 64/64, and the radar and all 33 speed estimates are unchanged. This is development-video evidence, not held-out accuracy. There are still 271 frames without an accepted near touchline.

Reproduction now uses `data/upload-review/boundary-faint-trial`, `boundary-faint-trial-measurements` and `boundary-faint-trial-maps`. Export and rebuild scripts select those artifacts. `scripts/review_boundary_crops.py` creates reproducible contact sheets and an indexed, source-hashed review manifest without generating video. Results and reviewed exclusion boxes are in `evaluations/field-boundary-faint-dec02.json`. The next step is independent footage/annotations and a separately evaluated camera-motion model for fully occluded intervals; do not claim that fully hidden boundaries are solved.

## December 2, 2026 — fragmented touchline improvement

Short paint segments can now propose a near touchline (12% image width rather than 35%). The final acceptance checks are unchanged: at least 65% current-image paint support, support in all four spatial bins, bounded seed proximity, current-frame scope and reset rules. This improves candidate discovery without accepting isolated short markings. Detector-proposed sideline officials whose role is still uncertain remain visible with unknown role/team (`sideline_official_candidate`); this does not certify them as officials.

Same 375-frame replay: supported near-touchline frames increased 38 → 94; hidden nonparticipant observations increased 15 → 38. Agent visual review covered all 94 boundary-flagged crops. No reviewed on-field players or assistant-referee observations were hidden. Three uncertain official candidates remain visible. The known faulty-homography sequence (194–199) still produces zero exclusions. Selected classification scores remain role 82/96 and team 64/64; the existing official/team errors remain. All 33 speed estimates and radar data are unchanged after rebuilding analytics. These results are development-clip evidence, not independent accuracy or complete sideline recall.

Validation: all 290 tests passed, including fragmented paint, isolated markings, and uncertain official retention. New artifacts: `data/upload-review/boundary-dec02`, `boundary-dec02-measurements`, `boundary-dec02-maps`. `scripts/rebuild_boundary_results.py` and the hosted exporter now select this release. Reproduction uses `scripts/replay_field_boundary.py` with the original completed analysis and context-integrated retained tracks, followed by rebuild and export. `evaluations/field-boundary-dec02.json` records the before/after comparison and reviewed exclusions. No new video generated. Remaining priority: faint/occluded boundaries in the other 281 frames and held-out validation; do not interpolate an old boundary without fresh evidence.

## December 1, 2026 — verified boundary follow-up

This supersedes the initial homography-only exclusion below. Visual review found that frames 194–199 had a bad homography that would reject real players. Exclusion now requires current-image paint support for the specific pitch edge. A near-touchline tracker uses prior evidence only to search for a newly observed line, with frame/match/shot scope, gap resets and a touchline margin. No stale line is used as an exclusion mask. Recent detector-confirmed officials can retain their role for up to 0.5 seconds through mixed evidence; clothing alone cannot create that exception.

On the 375-frame retained-box replay, 32 observations were boundary-flagged: all were visually reviewed. Fifteen sideline nonparticipant observations are hidden from the product (five previously had a team assignment), and 17 assistant-referee observations remain visible. No on-field player was removed among those reviewed observations. The six faulty-homography frames now cause zero exclusions. These are observation counts, not unique people, and the review is agent-generated development evidence, not independent ground truth. Only 38 frames have a currently supported near touchline; many unverified sideline detections remain possible.

Boxes and identities were deliberately unchanged. Classification was replayed causally. Selected role score remains 82/96 and team score 64/64; existing 14 wrong-team official observations in that selected review remain unresolved. Geometry was reused only after exact source, frame, box, ID, kind and anchor checks; telemetry, events, radar and occupancy were rebuilt with the new labels. Radar data and all 33 speed estimates match the previous export. This does not improve or validate physical speed accuracy.

Validation: 287 tests passed. Reproduction: `scripts/replay_field_boundary.py`, then `scripts/rebuild_boundary_results.py`, then `scripts/export_hosted_results.py DESTINATION`. Baseline inputs are `data/upload-review/context-integrated-replay` and `context-transport-measurements`; new artifacts are `boundary-verified-replay`, `boundary-verified-measurements`, and `boundary-verified-maps`. No new video was generated. Visual-review labels and limitations are in `evaluations/field-boundary-visual-dec01.json`. Next priorities: broader boundary coverage on held-out footage, independent annotation, and the remaining official/team confusion. Do not describe the sideline problem as fully solved.

Implemented in `football_intelligence/classification.py` and integrated into the existing
`analyze-video` pipeline. No additional model downloads or manual kit selection are required.

## Run

Use the existing detection environment and cached models:

```sh
.venv/bin/python -m football_intelligence analyze-video /path/to/match.mp4 --match-id my-match --output data/my-match/step05-001 --max-frames 100
.venv/bin/python -m unittest discover -s tests -v
```

The output directory must be new. Remove the frame limit to process the full match.
The default command performs detection, tracking, calibration, and classification together.
The video is silent, as in Step 4. No retrospective relabeling is performed: warmup frames
remain unknown in the exported records and preview, preserving what was known at that time.

## Color mathematics

The classifier crops the central upper torso to reduce head, shorts, and grass contamination.
It rejects tiny crops, very dark pixels, and completely clipped highlights. Each remaining
RGB pixel is divided by its channel sum: `[R,G,B] / (R+G+B)`. A uniform brightness change
multiplies all channels by the same amount, so the ratios remain similar. The median ratio
across the crop is the kit feature. This is a simple exposure-resistant descriptor, not a
general solution to arbitrary shadows, white-balance shifts, or multicolored jerseys.

One averaged feature per tracked person prevents a frequently visible player from dominating
initialization. At least eight supported outfield tracks are required, each with repeated
observations. A deterministic two-cluster fit needs at least three tracks per cluster,
sufficient separation, and limited within-cluster spread. If those checks fail, the system
keeps collecting evidence and returns unknown rather than forcing a split.
The reliability pass filters isolated color samples before fitting and compares separation
with within-group variation. Learned per-team acceptance radii and a separation-dependent
margin allow compact, less saturated groups without accepting every nearest color.

The more chromatic group is labeled A; ties use deterministic feature ordering. The two
reference colors are then frozen for the match, preventing A/B swaps at camera cuts.
These are anonymous team labels, not club names. Display colors are fixed red/white and
need not reproduce the actual jerseys. The manifest stores the learned color references,
track support, configuration, and readiness status for inspection.

## Temporal stability

A current feature must be close enough to one team reference and sufficiently farther
from the other to be usable. Initial assignment requires three consecutive usable samples.
Changing an already assigned team additionally requires 0.8 seconds of consistent opposing
evidence. Such changes emit `team_changed: true`, which later telemetry can use to flag
possible tracker identity errors. Unknown or conflicting evidence breaks the pending streak.
An opposing usable color immediately hides the old team label while the correction is
pending and sets `classification_conflict`; internal hysteresis still prevents one-frame
team switches. Repeated consistent opposing evidence can complete the correction.

For a short missing-color interval, a previous team label may remain with a decaying quality
score. After two seconds without supporting evidence it becomes unknown. Track histories
are removed after two seconds of absence. Camera cuts and gaps over 0.25 seconds clear
track-level votes while retaining the match-level team references. If initialization is
still incomplete, its samples are cleared at a cut to avoid double-counting track fragments.

Scores describe feature separation or role consensus; they are not calibrated probabilities.
All time-based decisions use source presentation timestamps, not processing wall time.

## Officials and goalkeepers

Role evidence comes from the football detector and is smoothed across observations.
At least three valid role observations and 75% weighted agreement are required. Missing
role evidence expires; unknown detections cannot manufacture consensus. A new conflicting
official/goalkeeper candidate immediately blocks team output even before role consensus
changes, preventing a confidently displayed team on a likely official.

Officials and goalkeeper candidates are excluded from kit-cluster initialization. Officials
never receive a playing-team label. A goalkeeper role additionally requires a kit feature
distinct from both outfield team references and a current candidate pitch position within
either penalty area. Without usable geometry or distinct color, the role remains unknown.
This uses Step 3/4's provisional geometry and is not independent evidence that the geometry
is accurate. Goalkeepers outside the box can therefore remain unknown. Goalkeeper team
membership remains unknown: a penalty-area location alone does not establish which team
the keeper belongs to, especially across halves or camera orientations.

## Output changes

Each detection in `tracks.jsonl` now includes `team`, `role`, `team_confidence`,
`role_confidence`, `classification_reason`, and `team_changed`. The original
`role_candidate` is retained for comparison. Non-person objects retain unknown team/role.
The reliability pass adds `classification_conflict`, `continuity_segment`,
`continuity_safe`, `association_reason`, and `measurement_link_eligible`.
The last field is only a preliminary association gate, not permission to calculate speed;
geometry and ground-contact checks remain necessary. See the reliability review for details.
`manifest.json` contains a `classification` section with readiness, parameters, learned
reference features, and initialization support. The preview draws officials in cyan,
goalkeepers and the ball in gold, outfield teams in red/white, and unknown tracks in gray.

This does not change `ground_contact_reliable` or enable metric telemetry. Classifying a
jersey cannot prove that a track lies on the pitch or that its measured displacement is valid.
Known out-of-pitch records are excluded from team learning and output; image tracks with
unavailable pitch geometry can still receive kit labels, but remain unfit for metric analytics.

## Validation and limits

Tests cover automatic two-team learning, uniform shadow exposure, single-frame color errors,
sustained team correction and its change flag, one-kit ambiguity, shot resets, official
exclusion, goalkeeper appearance/geometry requirements, stale evidence, and tiny crops.

In the one-second football smoke sample, the classifier learned two groups supported by ten
outfield tracks each. The final frame contained ten outfield observations per team, three
officials with no team assignment, and one ball observation. No team switches occurred.
The sample has no visible goalkeeper to validate in real footage; keeper behavior is covered
by synthetic tests. The updated preview is under `data/demo-step-05/`, outside Git.

Important limitations: black and white jerseys can share similar normalized color, patterned
or very similar kits may remain unknown, colored lighting can alter ratios, and early
misclassifications can contaminate the frozen references. There is no club-name recognition,
trained jersey re-identification, goalkeeper-to-team association, or verified cross-shot
athlete identity. The short sample and synthetic tests do not establish full-match accuracy.
Step 6 adds quality-gated physical telemetry after review.

## December 1, 2026 — sideline player eligibility

Added `Calibration.field_membership` and integrated it before team classification in new `analyze-video` runs. It uses the current frame's accepted homography to test a foot-anchor uncertainty box against pitch boundaries, separately from strict metric projection. A 1 m boundary margin and 3 px anchor tolerance protect touchline cases. Wrong frame scope, clipped anchors and projective-horizon ambiguity return unknown. This extrapolation is a provisional spatial filter, not a validated segmentation mask or ground-contact measurement.

Clearly outside people cannot learn or retain a team label; old team/bootstrap votes are cleared. Only detector-supported official consensus survives outside; similar clothing alone cannot promote sideline staff to officials. Outside non-officials remain in raw records for audit but are omitted from newly rendered annotated previews. Missing geometry still permits the existing image-only classification: this is a remaining gap, not a solved sideline filter for every frame. Measurement support and speed gates are unchanged.

Saved original-calibration replay: 7,585 inside, 200 outside, 140 boundary and 563 unknown person observations. Every outside observation previously had `outside_calibrated_support`, explaining the bypass. These are observations, not unique people or verified false positives. See `evaluations/field-boundary-dec01.json`. Existing hosted demo assets were not regenerated or published in this change; the new behavior applies to new analyses. Next: visually label the rejected/boundary frames and validate moving-camera boundary accuracy before rebuilding the saved demo.
