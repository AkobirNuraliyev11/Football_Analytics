# Continuation prompt for ChatGPT Astra or another coding assistant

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

## December 1, 2026 — sideline player eligibility

Added `Calibration.field_membership` and integrated it before team classification in new `analyze-video` runs. It uses the current frame's accepted homography to test a foot-anchor uncertainty box against pitch boundaries, separately from strict metric projection. A 1 m boundary margin and 3 px anchor tolerance protect touchline cases. Wrong frame scope, clipped anchors and projective-horizon ambiguity return unknown. This extrapolation is a provisional spatial filter, not a validated segmentation mask or ground-contact measurement.

Clearly outside people cannot learn or retain a team label; old team/bootstrap votes are cleared. Only detector-supported official consensus survives outside; similar clothing alone cannot promote sideline staff to officials. Outside non-officials remain in raw records for audit but are omitted from newly rendered annotated previews. Missing geometry still permits the existing image-only classification: this is a remaining gap, not a solved sideline filter for every frame. Measurement support and speed gates are unchanged.

Saved original-calibration replay: 7,585 inside, 200 outside, 140 boundary and 563 unknown person observations. Every outside observation previously had `outside_calibrated_support`, explaining the bypass. These are observations, not unique people or verified false positives. See `evaluations/field-boundary-dec01.json`. Existing hosted demo assets were not regenerated or published in this change; the new behavior applies to new analyses. Next: visually label the rejected/boundary frames and validate moving-camera boundary accuracy before rebuilding the saved demo.

## December 1, 2026 — dashboard visual refresh

The hosted saved-results viewer (`web/results/`) now uses charcoal and pitch-green surfaces, lime accents, navigation icons, a match overview banner, improved video/map cards and visual speed bars. Mobile navigation scrolls within its own row; tables remain horizontally scrollable. The separate React local application is unchanged.

This is a presentation update: saved tracking, pitch positions and the 33 conditional speed estimates are unchanged. Estimated labels and partial-coverage states remain. Desktop and 390-pixel mobile layouts were inspected; the mobile document has no horizontal overflow. Player #3 filtering, seeking to 13.32 seconds and selecting the pitch map passed browser checks. JavaScript syntax was checked. No new model evaluation or video was generated.

## November 30 release follow-up — read first

Whole-window speed review is now implemented with exporter safeguards. Exact
saved-video baseline: 58 old samples → 33 accepted, 25 inconsistent windows withheld.
No independent physical speed accuracy claim. Tests: 272 pass. Browser: player
filtering and 13.32s speed-to-video seek verified, video ready, no JS errors.
See evaluations/motion-window-nov30.json, docs/PROJECT_GUIDE_2026-11-30.md and
AI_HANDOFF_PROMPT_2026-11-30.md. The saved-results website update is prepared for
existing private-Site publication; use the deployment response to confirm status.
No detector/pitch default change, no new clip, no React-upload app change. Next:
consecutive-frame foot/pitch references and ball/player coverage. Source backup
in data/handoff-2026-11-30 is refreshed; selected data archive remains applicable.

## Tracking and pitch follow-up — November 25

Confirmation and lifetime association counts are now separate: reconfirming a
recovered track no longer disables its existing kit mismatch gate. Gap decisions
use a 1 ns roundoff tolerance; exact 0.12-second gaps behave identically at different
timestamp origins. Real gaps above the limit still reset confidence.

Exact pre/post labeled aerial replay has unchanged scores: 331/682 matched,
248 same-ID links, 143 eligible links, one adjacent ID change. Earlier historical
scores differ and must not be attributed to this change. Broadcast replay changes
some IDs/labels (45 person ID observations); selected role score remains 82/96 and
team score 64/64. Rejected measurement links decrease 380→362, which is not proof
of better identity accuracy. Regression tests cover kit changes after recovery,
confirmation warmup and timestamp origins. All 262 tests pass.

Two pitch trials rejected: previous-fit-first seeds give the same 214 geometry /
197 camera-stable frames and 0.40s longest fragment; denser optical-flow features
(500 corners, 6px spacing) reduce this to 212 / 195, same longest fragment. No
pitch default changes or website redeployment. Full provenance/results in
`evaluations/tracking-pitch-followup-nov25.json`; rejected seed experiment diff in
`evaluations/temporal-seed-trial.patch`. Reliable speeds still unresolved.

## Continuity recovery — November 25

Tracking now resets confirmation after an uncertain identity boundary. Replay of
375 frames preserves every ID, box, role and team assignment; 234 observations
(including 162 person observations) must earn confirmation again. This is a
confidence correctness fix, not measured identity-accuracy improvement.

Optional review flag `--retain-checked-refit` retains a CURRENT paint-checked fit
when camera stabilization rejects it, marking it camera-unstable and resetting
its reference. It can seed the next frame; it never substitutes a stale matrix.
Same-input trial: geometry 214→227/375, camera-stable 197→205, longest accepted
position fragment 0.40→0.48 seconds, still zero mature speed observations.
Default remains off pending independent position checks. Full 259-test suite
passes. Saved live product results unchanged. Exact paired provenance and summaries:
`evaluations/continuity-recovery-nov25.json`.

## Product interface — November 25

User rejected presentation/research-report UI. Main site now only Match review,
Players, Heatmaps, Speeds, Moments. No model comparisons, evidence-library routes,
release diagnostics or implementation cards in product screens. Data/reports remain
preserved separately. Map defaults to explicitly labeled camera-frame positions
from current boxes, not invented pitch coordinates. Optional pitch view retains
current sparse samples with next-mapped-moment navigation. This is a usability
fix, not a solved pitch-calibration model. Estimated speeds retain concise labels.
Manual moments support save, rename, replay, remove and export; local browser
storage only. Product loads product.json without report catalogs. Browser QA
checked camera/pitch maps, synchronized seeking, player following, heatmap loading,
speed-to-video links, saved moment persistence and removal. New deadline Nov26.

## Uncertainty-aware motion and event fixes — November 24

User requests existing footage only. See docs/uncertain-motion-and-events.md.
Default sprint decisions now require pixel-only lower bound when supplied;
proximity uses upper separation bound and splits uncertainty boundaries. Events
label complete bounds versus nominal. Optional experimental displacement policy
retains observed jumps only when assumed endpoint bounds permit physical motion.
Paired replay with separate identity maturity in BOTH arms:0→58 experimental
speed samples, longest0.40→1.44s,5 fragments,37 uncertain intervals retained.
30 sprint crossings ambiguous,5 clear lower bound but no qualifying1s sprint.
All257tests pass. No validated speed/contact or tackle claim; strict production
displacement gate unchanged. Data/every estimate in evaluations/uncertain-motion-nov24.json.
Website measurement section exposes all58 values with conditional pixel ranges.

## November 24 meeting update

See docs/november-24-measurement-review.md and evaluations/pose-resolution-nov24.json.
Audited all 27 displacement breaks; median anchor component0.536m versus mapping0.063m
(vector decomposition, not error attribution). Pose512 trial79frames did not improve
continuity:3 eligible samples vs cached256 rescored on SAME current geometry5;
0.04s max and0 mature speeds both. Current paired box baseline170, not historical159.
Current quality SHA309f089... differs from historical8f886b...; comparisons now
reject mismatched geometry/frame windows. 256 remains default. Added reproducible
displacement audit and strict foot-review comparator;250tests. No new preview.
Speed/contact/events still unresolved; no new classification/tracking accuracy claim.

## Private results website — November 23, 2026

Built web/results with scripts/export_hosted_results.py and a byte-range local
preview server. See docs/hosted-results.md for Site identity, scope and refresh.
The website packages existing footage, corrected tracks, sparse experimental
radar/11 heatmaps, 97 reports and 38 documents. It does not host ML inference.
Real speeds/events remain unavailable; no overall 86% accuracy claim.
Publishing this viewer does not resolve measurement/model limitations.

## Current-frame camera transport and foot comparison — November 23, 2026

See docs/measurement-continuity-transport.md. Added current-paint-checked camera
transport fallback to experimental review (default on; --no-camera-transport gives
baseline). Keeps current optical-flow/paint screens, no player interpolation or
stale matrices. Paired 375-frame result: geometry195→214, camera-stable171→197,
fragment position samples173→193, longest0.40s unchanged, mature speeds0.
Quality includes 30 transport and184 refit frames; net gain19, not30.

Downloaded pinned official YOLO11n-pose and ran79 frames296–374 with no preview.
Box baseline159 samples/max0.40s; shoe5/max0.04s; ankle-proxy9/max0.04s. Both pose
methods rejected for default use. Proxy reused cached pose data (no inference).
New review-feet --no-preview option tested without writer construction.
Telemetry summaries now expose continuity_diagnostics (longest accepted fragment,
velocity/identity windows, short-fragment end reasons). Speed/events STILL unresolved;
new review has27 displacement breaks and18 missing-position/reference breaks.
All private results under data/upload-review/context-* and current-continuity-comparison.json.
No new video. Original jobs preserved. Do not mistake geometry coverage for accuracy.

## Contextual official roles — November 23, 2026

Deadline is today. Implemented guarded causal official-kit consensus, enabled by
ClassificationConfig.contextual_roles (default true; false restores baseline).
See docs/contextual-official-roles.md. Inferred role evidence is explicit; no new
network weights or videos. Initial unscreened trial 85/96 was superseded by guarded
82/96 (85.42%) versus baseline 73/96 (76.04%) on the SAME 96 selected crop references.
Not overall/held-out 86%. Only source tracks 21/26 were inferred in integrated replay;
small distant track83 excluded. Team labels 64/64 on reviewed blue players unchanged.
New script replay_tracking --no-preview preserves original job and strips stale
per-observation telemetry. Integrated 375-frame tracking/classification replay saved
under data/upload-review/context-integrated-replay. Role-score and strict events
JSON present. Measurement recomputation under context-integrated-measurements is
complete: 8,487 people observations, zero mature speeds, longest fragment 0.40s,
56 short fragments. Events unavailable. Speed/contact/geometry are STILL unresolved.
244 Python tests pass. Existing dashboard jobs remain historical, not silently
rewritten. Do not overwrite unrelated examples/lumiere_offline_demo.py or generated_images/.

## Consecutive role review — November 21, 2026

Resumed the interrupted brightness trial; it did not fix the reviewed referee.
Rejected both brightness feature and immediate out-of-kit rejection after paired
375-frame replay. Production classifier restored unchanged. Reviewed six crops
across frames 180–195 (96 observations): role 73 correct, 16 wrong, 7 unknown;
64/64 selected blue-player team labels correct, 16 false team assignments to an
official. This is agent-reviewed selected development evidence, not independent
accuracy. Added fingerprinted fixed-crop classification scorer and regression tests.
Read docs/classification-sequence-review.md. Private labels and scores reside in
data/upload-review. Longest accepted experimental measurement fragment is 0.40 s,
below the 0.50 s speed window; ground contact also remains unverified. Do not claim
classification, speed, events, or 86% accuracy solved. No new preview generated.

## Tracking recovery and sprint startup — November 20, 2026

User explicitly prioritized tracking/classification, reliable speed and events.
Tracker identity boundaries now reset velocity and reseed appearance/kit from the
current observation; classifier already resets its votes on continuity changes.
Previously a cross-boundary velocity and old appearance persisted. Regression
covers reacquisition and subsequent safe velocity learning.
Paired 375-frame retained-detection replay versus 9501f13: person starts 67→63,
matched 8316→8316, ambiguous 49→49, reacquired 51→54, weak 2→1, invalid-motion
fallback 3→4. Both versions emit no inverted predicted boxes. These counts are
not identity accuracy; fewer starts could also mask wrong merges. Independent
labels are still required. Private report: data/upload-review/tracker-boundary-comparison.json.
Sprint detection now excludes incomplete startup smoothing windows. A synthetic
one-metre startup jump with a deliberately short 0.1 s minimum sprint previously
exported a 36 km/h sprint candidate; now exports none. This does not validate real
speed. All 235 Python tests pass. Real referee classification, ground contact,
continuous validated geometry, and real event accuracy remain unresolved.

## Saved-job review and dashboard verification — November 20, 2026

All 233 Python tests pass. New scripts/review_saved_job.py creates a fingerprinted
child review in a separate local queue without detector/tracker/classifier reruns
or videos. Original upload is preserved. Real review workspace data/review-backend,
job 474889eb-8b71-4697-b760-c58eb38b9352 completed: 44 positions, 0.518% coverage.
Browser verification passed: radar at 9.56 s, Team A heatmap (0.92 person-seconds),
and unavailable events. Radar experimental badge now also covers position-only
quality and empty current frames. Screenshot: data/upload-review/dashboard-reviewed.jpg.
This enables inspection of the maps through the API/dashboard. Source prediction
errors remain; read saved_observations_review in the child manifest. No 86% claim.

## Ridge paint and reviewed maps — November 19, 2026

Current milestone corrects pale-turf contamination in refine_midfield using the
existing narrow-ridge paint mask; final acceptance checks unchanged. New explicit
experimental position-only tactical mode keeps mature identity/current spatial
checks without requiring a speed window. Worker automatically runs data-only review
for new unvalidated uploads, with cancellation/budget checks; strict speed/event
pipeline unchanged. Existing completed jobs not rewritten. Read
`docs/reviewed-position-maps.md` and private paired outputs under upload-review.
Full same-box 375-frame comparison: old mask 0 geometry/positions; ridge mask 195
geometry frames, 171 camera-checked; position-only maps 44/8488 samples and 1.12
person-seconds. Sparse research result, not 86% accuracy or validated measurements.
Known classifier errors remain; no new clip. Priority tracking/geometry/maps/events
continues, specialist ball sequence trials paused. Research presentation deadline
November 23; independent labels and final rehearsal/presentation still pending.

## 86% acceptance work — November 19, 2026

User accepted separate 86% targets for detection precision/recall, team labels and
IDF1. These are NOT achieved. New benchmarks/player_metrics.py and score_players.py
score exhaustive box/identity annotations, counting misses/unknowns. Four targeted
tests cover ID swaps despite perfect boxes, missed predictions, unknown teams and
invalid annotations. Read docs/accuracy-targets.md. Independent complete labels and
held-out evaluation remain required. Inspection confirms main referee often labeled
outfield Team B; simple color veto was not promoted because kit features overlap.
Do not turn diagnostic counts into accuracy or announce target completion. Keep
tracking/geometry/maps/events priority; ball experiments remain paused.

## Deadline and tracker fix — November 19, 2026

User set November 23 deadline and clarified the required deliverable is a RESEARCH
PRESENTATION WITH MEASURED RESULTS AND LIMITATIONS. Read
`docs/november-23-research-delivery.md`: deck/rehearsal still pending, phone-vs-pro
accuracy loss not measured. Do not promise a production app or validated metrics.
Tracker predict_box now restores observed extents if corner extrapolation inverts
a box; fallback associations are unsafe and break continuity. Paired retained-box
replay: 486 invalid person predictions -> 0; 68 new IDs -> 67 (NOT identity accuracy).
224 tests pass. docs/tracker-motion-box-fix.md; private replay under upload-review.
Keep player tracking, geometry, radar/heatmaps/events priority. Ball trials paused.
No new video generated or existing job results rewritten. Native packaging last.

## Priority and classification fix — November 19, 2026

User explicitly prioritized player tracking, pitch geometry, heatmaps/radar and
events BEFORE further ball-recovery sequence trials. Ball work is paused.
Classifier now resets per-track team/role votes and bootstrap contribution on
continuity_segment change; numeric IDs previously carried old votes across unsafe
associations. Learned prototypes/unrelated tracks remain. Tests cover recovery and
abstention. docs/classification-continuity-reset.md explains behavior. Private
paired replay in data/upload-review/classification-continuity.json; no detector
rerun, existing analysis rewrite or video. This is stale-evidence correction, not
measured tracking accuracy. Geometry seed-search trial rejected (0/5 usable fits),
see local FINDINGS.md. Do not repeat that trial or promote diagnostic scores as
accuracy. Maps and events still blocked by geometry; all remain open.

## Specialist ball checkpoint — November 18, 2026

Downloaded separate Roboflow ball checkpoint into data/models/experimental and
pinned its hash in benchmarks/ball_detector.py. Bounded paired raw inference and
center scorer added; docs/specialist-ball-trial.md explains reproduction. Nine
upload frames tested, five approximately visible-ball-labeled, four uncertain.
Tiled model recovers candidates but introduces errors; no default replacement.
At .15 threshold raw matches 4/5 vs baseline 3/5; at .4 both 3/5 and specialist adds
an off-reference candidate. Private details in data/upload-review/FINDINGS.md.
No new clip, retraining or production integration. Next sequence-level ball trials
around recoveries/false detections plus separate-recording controls; keep player
tracking, geometry, maps and events open. Preserve preexisting interview example.

## Pitch input comparison — November 17, 2026

User reiterated tracking, heatmaps, radar and events remain open. Paired pitch-only
inference tested native vs square-stretched inputs on five uploaded-video frames.
Neither passed paint checks. Six approximate assistant-reviewed line intersections
also did not justify switching preprocessing; confidence coverage regressed.
All private evidence is in `data/upload-review/`, especially FINDINGS.md and
pitch-input-comparison.json. New image-landmark scorer retains missing predictions,
review uncertainty and input hashes; see `docs/pitch-landmark-comparison.md`.
No production model change, retraining, physical validation or new video.
Do not rerun this stretch trial as an untested next idea. Next work is actual
object annotations and more reliable pitch landmarks, not lowering gates or
presenting diagnostic tooling as an accuracy improvement.

## Latest upload diagnosis — November 16, 2026

User reported missing heatmaps/radar/events and weak tracking on their upload.
Completed analysis exists locally; read `data/upload-review/FINDINGS.md` and
`diagnosis.json`. A bounded 150-frame experimental review finished without new
inference or video: no frame passed geometry, so wiring this review into uploads
alone would not fix this segment. Keep strict gates. Reusable diagnostic script
and shot/gap/count regression test added; see `docs/analysis-diagnosis.md`.
Next: annotated visible objects and independent pitch landmarks for comparisons,
not blind threshold changes. No detector improvement claimed. Private upload and
derived review files stay under gitignored data/. Preserve the interview example.

## Latest own-video and runtime work — November 16, 2026

Dashboard reopened and local session connected; own-video upload is available.
Worker now enforces cooperative elapsed-time/free-disk budgets at progress and
post-processing checkpoints (six hours/512 MiB defaults). Launcher and worker CLI
accept `--max-job-seconds` and `--min-free-bytes`. Budget failures withhold partial
results and do not prevent the next queued job. Not a hard watchdog or output/
memory quota. See `docs/step-11-local-reliability.md` for own-video instructions.
Model accuracy, reviewed training data, independent physical validation, confirmed
tackles and native packaging remain unresolved; no retraining or new clip occurred.
All 214 Python tests passed, including runtime budget and queue recovery tests.

## Latest training-data audit and overview — November 13, 2026

User requested continuing model work plus a full illustrated explanation. Read
`docs/project-status-report.md` for consolidated status and remaining work;
`docs/design/project-evidence.png` plots the saved aerial diagnostic counts.
New `scripts/audit_training_data.py` verifies pinned annotation hashes and reports
16,938/19,800 player boxes exactly 39x39 px (85.55%). This is a tight-box review
flag, not proof of invalid labels. Officials/nonparticipants are not exhaustively
labeled; one match cannot supply an independent split. New training_data checks
match/source split leakage and reviewed-complete-box metadata. No training,
new weights or accuracy gain. 211 Python tests pass. Official SoccerTrack v2 file
access currently requires account agreement; protected SoccerNet footage has an
access/NDA process. Neither was accepted; no footage downloaded. Next: annotation
review/acquisition and recording-level splits, then detector comparisons. Desktop
packaging stays last.

## Latest broader model evaluation — November 13, 2026

Read `docs/aerial-ball-player-audit.md` first. Publisher BALL labels were found in
the existing aerial CSV, enabling a 31-frame independent-annotation diagnostic
(still a development recording). Default temporal ball selection resolves 0/31,
although raw detections contain a reference-near ball on 29/31. Padded pitch context
and wider ball motion were tested and rejected: 1 and 2 wrong selections respectively,
no correct selections. Neither is enabled by production code. Matched player
coverage under identical symmetric scoring is 358/682 raw and 332/682 tracked;
most misses arise before tracking. 208 tests pass. No inference or video generation.
Next: representative detector training/evaluation data with recording-level split,
and match-ball versus spare-ball/camera-motion evidence; do not claim previous
broadcast improvements generalize to aerial views. Final desktop packaging remains
Mac and Windows, after model/system reliability.

## Latest model work and packaging preference — November 13, 2026

User wants actual model/system repairs and visible results; Mac and Windows apps
must come at the end. Temporal ball selection is now integrated (post-processing,
not retraining). Read `docs/ball-selection-review.md`: of three reviewed competing
ball frames, two select the true ball and one abstains; no reviewed turf false
candidate is selected. All six other-recording ball controls are retained. Both
recordings informed development, not held-out evidence. 205 Python tests pass.
Raw alternatives remain in JSON; future requested previews omit only resolved
alternatives and label all balls as candidates. Cached dashboard footage is unchanged.
A before/after still exists at `docs/design/ball-selection-comparison.png`; no video
was generated. Next: representative annotated missed-player/isolated-false-ball
sequences and detector comparison, preserving strict measurement gates.

## Latest authorization and Step 11 work — November 13, 2026

User explicitly authorized dealing with accuracy problems while proceeding with
next steps. Step 11 local reliability foundation is implemented; read
`docs/step-11-local-reliability.md`. API now has authenticated `/system`, upload
admission/disk/pixel/atomic queue limits, and a supervised launcher. New analyses
export per-frame ball ambiguity and aggregate prediction diagnostics; dashboard
shows them and worker/storage warnings. Cached demo was prepared from unchanged
historical video/data. No inference or new clip was generated. 199 Python tests,
three frontend tests, production build and isolated launcher/browser smoke checks
passed. These changes do NOT improve model precision; detector/physical accuracy
remain open. Continue representative annotated sequence work and Step 11 storage,
runtime limits/packaging; do not call this a public production deployment.

## Latest accuracy work — November 12, 2026

User authorized accuracy improvements. Confidence-priority tracking now prevents
weak boxes from stealing IDs before stronger observations are matched. See
`docs/tracking-confidence-priority.md` and its paired reports: tiled matches
330→332/682, eligible links 206→208/660, adjacent switches 1→0; a later original
cache segment retains its previous match/link scores but remains very sparse.
This is a small same-match result, not resolved tracking accuracy. Three reviewed
broadcast frames expose a white turf object falsely detected as a ball; a blanket
threshold increase loses true ball observations and was rejected. Reviewed candidate
labels and a hash-checked scorer are committed. Next: broader independent annotated
ball/player sequences; no new clips or expensive tiling sweeps. 193 tests passed
across the full existing suite and newly added review test. Running workers need
restart for new tracker code. Cached reviews still show historical predictions.

## Latest user feedback — November 12, 2026

User approves the visual design but reports inaccessible Players/Heatmaps and poor
ball/player detections. See `docs/dashboard-detection-review.md` for navigation
repairs, a full-frame duplicate-person fix, saved-output diagnostics and remaining
accuracy work. 191 Python tests + three frontend tests pass. Existing cached video
is unchanged. Do not represent the duplicate fix as solving ball/player accuracy.

## Current authorization and next task — November 12, 2026

The user approved professional coaching Concept 01 and authorized implementing it.
Step 10 now has a React/TypeScript dashboard connected to the local FastAPI service.
Read `docs/step-10-dashboard.md` for setup, contracts, validation and remaining scope.
Build: `cd frontend && npm ci && npm run build`. Run from the root with
`.venv/bin/python scripts/run_dashboard.py` (API + worker, Ctrl-C stops both).
The prepared six-second cached review uses existing public-sample artifacts only.
`prepare_dashboard_demo.py` copies them without inference. No new real match
preview was generated. Static build/demo assets are ignored; source is committed.
Browser sessions use an HttpOnly same-site cookie; tokens are not put into media
URLs or browser storage. The API remains local-only and supports bearer clients.

Validation: 190 Python tests and three frontend tests passed; TypeScript/Vite build
passed. Browser QA covered sample playback, heatmap/team selectors, mobile layout,
synthetic upload, cancellation/retry and completed live results with a fake detector.
The next step is user review/refinement of the working dashboard, then the scoped
accuracy study/deployment requirements. Do not claim verified speed, sprint or
confirmed tackle results. No user review clip is needed for frontend changes.

Step 9's indexed result queries, cancellation/retry, heatmap/media endpoints and
strict measurement gates remain intact. `docs/current-results.md` and the local
`data/project-results-bundle/index.html` are earlier snapshots of saved results,
not the dashboard. Preserve the preexisting untracked Lumiere interview example.

## Step 8 background — November 10, 2026

The user authorized Step 8 engineering while Step 7 measurement validation stays
open. This supersedes older instructions below to pause Step 8. Strict events
remain unavailable on unvalidated measurements. `plan-highlights` now recomputes
strict events and writes shot-bounded, merged clip windows as JSON; explicit
`extract-highlights` verifies the source/timestamps and atomically writes silent
MP4 clips. Both commands use the analysis configuration and retain provenance.
No real-video clip has been generated. See `docs/step-08-events.md`.
Candidate overlays and viewer playlist/index support are now implemented and
tested with synthetic fixtures. `extract-highlights --overlays` labels candidate
intervals/context padding and draws only current observed participant boxes.
Extraction always includes offline `index.html` and `playlist.json`, with safe
relative filenames, source/clip timing, event membership and hashes. Empty states
remain explicit. No real-video clip was generated. Browser playback/layout was verified with synthetic footage on November 11. Step 8 core engineering is implemented; validated
real-event accuracy is still open. Do not generate a user review clip without a new request. Keep Step 7's
accuracy research separate and never present software tests as physical validation.

You are continuing my Football Analytics project. Inspect the actual repository,
diagnose the outstanding measurement problem, implement improvements, test them,
and push completed milestones to GitHub. Do not merely propose work you can perform.

Repository: https://github.com/AkobirNuraliyev11/Football_Analytics

Original Step 7 implementation:
`8af5f5943d1a5028e39b76e3dbb14baeadc0c1f9` — gated tactical radar and occupancy heatmaps.
Current work adds penalty-area junction recovery and the Step 8 data-only event foundation.
Check for newer commits and preserve existing changes. The original local project
was deleted and restored from GitHub on November 2, 2026. The exact original videos
and pinned player/pitch models were subsequently restored from their public sources.
Use `scripts/restore_samples.py` to recover videos in a new clone. Read `START_HERE.md`
and check `data/continuity-review/` for regenerated analysis and newer comparisons.

## Latest completed comparison

Both original sources were recovered and verified. On identical saved positions,
separating identity maturity from the measurement window increased experimental
coverage from 83 to 367 samples on the 30-second clip and from zero to 87 on the
six-second clip. The 83 shared speed and distance readings agreed exactly.
See `evaluations/identity-maturity-real.json` for denominators and rejection counts.
The penalty-area junction experiment now has a small separate-clip landmark check.
Read `docs/penalty-area-trial.md` for the annotation audit, coverage, and limitations.
Temporal camera stability and athlete ground contact remain unvalidated in that region. Keep future investigations
data-only unless the user asks for a clip.

## Objective and implemented scope

Build an automatic single-camera football analytics platform: upload a video, detect
and track athletes/officials/ball, classify teams and roles, calibrate pitch geometry,
estimate physical movement, show radar and occupancy heatmaps, then eventually provide
events, highlights, an API, and a dashboard. The user should not have to supply video
resolution or pixel coordinates. Pitch dimensions currently use an explicit configurable
105 × 68 m assumption, not a measurement inferred from footage.

Steps 1–7 are implemented: foundation, timestamp-aware ingestion, calibration, detection
and tracking, classification, gated telemetry, and tactical visualization. Step 8 now includes strict data-only sprint and duel candidate records. Read
`docs/step-08-events.md`. Highlight extraction and the first local backend milestone are implemented; the dashboard is not. The user has requested progression toward Step 8 after addressing Step 7 problems.
Keep event engineering isolated from unvalidated real-video geometry. Implementation does not mean real-video physical
measurement accuracy has been demonstrated.

## Immediate task: automatic calibration/tracking validation

AUTHORITATIVE CURRENT STATUS: `docs/step07-closure.md`. Automatic overhead geometry
now recovers 38/38 sampled frames with native paint-line refinement. Camera
consistency checks are available on 23/30 adjacent pairs (maximum pairwise p90
0.087 m). Six broadcast negative frames abstain. A dense paired tracker comparison
improves observation coverage from 31/682 to 330/682 and eligible links from 6/660
to 206/660, but no player has two seconds of eligible continuity. Smaller tiles
were worse and were rejected. A forced-assignment bug in the detection scorer was
fixed; corrected nine-frame counts are 26/198 original and 138/198 tiled. Use
`*-corrected.json` reports. Physical speed/contact and generalization remain
unvalidated; Step 7 is NOT closed and Step 8 expansion has not resumed. Stop
repeating calibration-offset/tiling sweeps; representative detector data and an
independent measurement reference are now needed. Earlier notes below are history.

Latest November 8 milestone: `docs/paint-and-tracking-audit.md`. Experimental
`analyze-video --check-pitch-paint --no-preview` rejects all three bad automatic
fits, but static reference controls also fail; keep this opt-in until false
rejections/reference alignment are resolved. Dense original-cache tracker replay
matches 65/1,738 observations and yields 15/1,716 eligible links; two predicted
IDs associate with multiple reference players. No new player inference was run.
155 tests pass. Next recover image-supported overhead geometry and distinguish
static-reference alignment from paint extraction errors, then evaluate a short
dense tiled detection run. Strict physical telemetry remains withheld.

November 8 update: read `docs/automatic-calibration-audit.md` first. Three automatic
aerial pitch fits pass internal RMSE checks but disagree strongly with publisher
landmarks, including after orientation symmetries. Pair-distance discrepancies
remain 10–20 m. Correct image-supported calibration validation is now the first
blocker; avoid expensive dense player inference until geometry is useful. No
reference coordinates were supplied to prediction. These are same-match diagnostics,
not held-out validation. Tracking continuity and physical speed/contact remain open.
`analyze-video --no-preview` now supports JSON-only full-pipeline runs.

Read `docs/reference-methodology-correction.md` first. The prior instruction to
eliminate GNSS/video mismatch was based on the wrong reference assumption. The
paper itself treats drone annotations as reference and reports substantial GNSS
position error. Do not keep fitting offsets to force raw GNSS into agreement.

A same-frame video-reference scorer is implemented. The tiled run matches 121/198
observations and scores 24/66 reference intervals. Median center discrepancy is
0.230 m and mean center-based interval-speed discrepancy is 0.488 km/h. These are
component-level results using reference geometry and reference-associated identities.
They do not certify automatic calibration, tracker identity, physical speed or contact.
All 147 tests passed. Next evaluate the automatic calibration/tracking path against
video annotations on a separate sequence, without feeding reference positions into
predictions. Step 8 expansion remains paused. No previews. Reuse caches and bound runs.

## Prior measurement-sensitivity work

Read `docs/measurement-sensitivity.md` first. Pixel-speed sensitivity is implemented
and tested. SoccerTrack version 6 reference files are under
`data/soccertrack-reference/`, with a committed acquisition manifest. Resolve its
duplicate timestamps and GNSS/video alignment before reporting any speed errors.
Do not silently turn sensor conflicts into ground truth. No generated clips.

## Real-video measurement continuity background

Too few consecutive observations pass geometry, tracking, visible-feet, camera-motion,
displacement, and maturity checks. Diagnose the actual bottlenecks and improve useful
continuous measurement coverage while evaluating accuracy. Do not populate the radar
with stale, invented, or silently unverified positions to make coverage appear better.

Existing work:

1. Tracking/classification reliability pass: ambiguous associations carry continuity
   warnings; conflicting kit classifications can remain unknown; kit thresholds adapt.
2. Experimental measurements: visible midfield paint refinement, held-out paint-region
   checks, camera-motion checks, foot screening, and body-height discontinuity checks.
   Estimates are restricted to the checked center-circle region. Ground contact remains
   unverified; results are labeled `experimental_estimate`.
3. Optional pose-foot trials: pinned YOLO11n-pose on crops, confident leg joints,
   shoe-component extraction, a heuristic vertical-motion veto, and an optional current
   ankle plus recently observed shoe-offset proxy. Visible-shoe localization improved
   on a tiny paired sample, but continuous coverage got worse. Neither variant produced
   mature metric fragments in the two six-second trials. Neither became the default.

Recorded baseline:

- First clip: 30 seconds, 1920×1080, 25 fps. 83 eligible experimental person samples
  out of 17,460 (about 0.475%), four mature movement fragments, and 3.16 post-warmup
  person-seconds in Step 7 occupancy. Strict validated mode produces none.
- Second match: six seconds / 150 frames analyzed in the latest comparison; no mature
  experimental fragments or usable heatmap occupancy.
- Both clips informed development. They are not independent held-out benchmarks.
- No independently measured real-video meter trajectories were available. The scorer
  exists, but its accuracy tests use analytic fixtures. Do not claim real speed accuracy.
- At the implementation milestone, 109 tests passed. Re-run tests in your environment
  and report any skips instead of assuming all optional dependencies are available.

## Files to read first

`README.md`, `THIRD_PARTY.md`, and:

- `docs/step-06-telemetry.md`
- `docs/tracking-reliability-review.md`
- `docs/real-video-measurements.md`
- `docs/foot-position-review.md`
- `docs/step-07-tactical-visualization.md`
- `evaluations/foot-review-results.json`
- `evaluations/foot-reference.json`
- `evaluations/step07-results.json`

Key modules: `tracking.py`, `classification.py`, `measurement_quality.py`,
`real_measurements.py`, `feet.py`, `foot_review.py`, `telemetry.py`, `tactical.py`,
`tactical_io.py`, and `tactical_render.py` under `football_intelligence/`.

Evaluation tools: `scripts/evaluate_feet.py`, `scripts/evaluate_trajectories.py`,
and `scripts/validate_step07.py`.

## Data needed to reproduce the old experiments

These paths describe the ORIGINAL workspace and may be absent after deletion:

- `data/demo-step-04/source.mp4`
- `data/demo-step-05/full-30s/`
- `data/tracking-review/revised-final/tracks.jsonl`
- `data/real-measurement-review/run-004/`
- `data/tracking-review/second-source.mp4`
- `data/foot-review/second-analysis/`
- `data/foot-review/second-geometry/`
- `data/foot-review/first-trial/` and `second-trial/`
- `data/foot-review/first-proxy-trial/` and `second-proxy-trial/`
- `data/step-07/known-motion/`, `first-experimental/`, `second-experimental/`, `first-strict/`

Original source SHA-256 values:

- First: `43d342c78fbb40e522f48ab378fbee83b5b880d35c056836e0d493ec2b15ee51`
- Second: `7788719b32b944e42d8f1024fb4802f681bc2053d6301218a5bff6705b549f96`

GitHub contains code, documentation, and evaluation summaries, not these large files.
If sources cannot be recovered, ask once for the minimum source videos required and
continue useful source-code work meanwhile. New footage needs a new baseline and must
not be compared as if it were the identical old test. Models can be downloaded again.

## Investigation and validation

1. Reproduce the baseline if data are available.
2. Quantify failures by gate over time: geometry, camera motion, foot localization,
   occlusion, association ambiguity, classification changes, displacement, maturation.
3. Inspect sequences rather than isolated frames and target the dominant failure.
4. Keep alternate methods testable separately until improvement is demonstrated.
5. Compare baseline/candidate on identical footage and timestamps. Measure available
   samples, continuous durations, fragment lengths, identity switches, and outliers.
6. Evaluate position/speed accuracy against independent reference measurements when
   available. Missing predictions must stay in the coverage denominator.
7. Use a held-out clip or segment when possible. Threshold changes may be experiments,
   but increased coverage alone is not evidence of increased accuracy.
8. Report remaining limits honestly. Do not silently equate shoe/ankle confidence with
   ground contact, or project airborne feet as validated ground positions.

## Step 7 contracts to preserve

- Radar shows current mature eligible samples; gaps stay empty.
- No stale-dot persistence or unsupported interpolation through gaps.
- Occupancy weights timestamps, not frame counts, and never bridges measurement
  fragments, shots, or coordinate-reference changes.
- Gaussian smoothing conserves person-seconds, including pitch edges.
- Team maps exclude officials and unknown teams. Individual IDs are local tracks.
- Cross-shot physical-end identity and attacking direction remain unresolved.
- Occupancy is not possession or pitch control.
- Observed, inferred, experimental, and validated-input evidence remain distinguishable.

## Working preferences

Use normal judgment and proceed autonomously. Commit and push completed milestones.
Keep updates brief. Do not show intermediate generated videos; any final review preview
should be 12–15 seconds. Do not generate clips without a new request. If your environment cannot run/edit/push,
say so clearly instead of implying those operations occurred.

Begin by checking the restored repository and data availability, then investigate the
continuity problem. Use `python3 -m unittest discover -s tests -v` and inspect CLI help
for `analyze-video`, `review-measurements`, `review-feet`, and `build-tactics`.
