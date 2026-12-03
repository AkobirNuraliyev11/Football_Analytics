# Football Analytics: complete project guide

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

Prepared November 30, 2026 from the actual repository, saved experiments and conversation. This guide distinguishes implemented software, observed experimental results and unfinished work. Older reports describe earlier snapshots; use their dates and input hashes before comparing numbers.

## 1. Where we stopped

The application is a working research prototype with a usable interface. It is not yet a validated, general-purpose football analytics product. The next major work is reliable pitch positions and physical speed, followed by dependable ball tracking and real event recognition.

The November 30 follow-up completes the whole-window speed screening and its saved-results exporter integration. The earlier tracking milestone was `7280831`; use Git history for the new release commit. Repository: `https://github.com/AkobirNuraliyev11/Football_Analytics`.

The new method checks every observed position in a continuous half-second window. It rejects 25 of the earlier 58 experimental speed samples and retains 33 conditional estimates. Every exported sample is checked against the displayed player and video time; duplicate or mismatched entries fail export. This improves consistency screening, not independent physical accuracy.

The product exporter now uses these 33 checked estimates. Browser verification passed for player filtering, seeking to 13.32 seconds and video readiness, with no captured JavaScript errors. The update is prepared for publication to the existing private Site; consult the actual deployment response for publication status rather than assuming a prepared build is live.

**272 Python tests passed** on November 30. New coverage includes camera gaps, identity/reference changes and export player/time mismatches. OpenCV/PyAV emitted duplicate macOS AVFoundation class warnings; the suite exited successfully. The separate React frontend was not changed in this release.

## 2. What you originally wanted

The original goal was to turn ordinary single-camera football video into a useful coaching application: upload a video, automatically detect players and the ball, keep player identities, identify teams/roles, show a top-down map and heatmaps, estimate speed/distance/sprints, identify events and create highlights.

Later you added these priorities:

- Automatically discover video size, timing and positions rather than asking you to measure pixels.
- Make the model and system work before packaging Mac and Windows apps.
- Keep the interface focused on match review, not a research presentation full of model diagnostics.
- Save completed work to GitHub.
- Use the existing footage for now. Do not require a new recording or generate another preview clip unless requested.
- Preserve honest missing results instead of invented positions or confident-looking false statistics.
- Investigate how much accuracy a smartphone camera loses compared with expensive cameras or drones, and whether the remaining quality is useful to people.

The research comparison remains an idea, not a completed experiment. We do not yet have a controlled paired smartphone-versus-professional-camera study of the same action with adequate reference measurements. The 86% accuracy target has not been established, and a single percentage cannot describe detection, identity tracking, calibration, speed and event recognition together.

The historical November 23/26 presentation deadlines have passed. No new deadline is assumed in this guide.

## 3. There are two different interfaces

### A. Local analysis application

`frontend/` is the React/TypeScript interface. Python serves its built files and a FastAPI backend. It can accept your own video, create an analysis job, run the local models, show progress and display available results. This needs the Python environment, model files and a running worker on your machine.

### B. Hosted saved-results website

`web/results/` is a separate, lightweight HTML/CSS/JavaScript interface. It displays previously computed match data. Its URL is:

https://football-analytics-results.carefreefudge5.chatgpt.site

It was configured owner-private at the last successful access check. Do not assume another person can open it. It does **not** run Python inference or process arbitrary cloud uploads. Its source is packaged in `data/published-football-results/`, a separate Sites checkout. The exporter is `scripts/export_hosted_results.py`.

The cleaned product navigation is Match review, Players, Heatmaps, Speeds and Moments. Manual moments are browser-local bookmarks that can be saved, renamed, replayed, removed and exported. They are not automatically recognized tackles or sprints.

The default map shows **camera-frame positions**, derived from current observed player boxes. It is useful for following what is visible, but it is not a calibrated bird's-eye pitch. The optional pitch view uses the sparse eligible projected positions. Its “next mapped moment” control does not repair missing geometry; it moves to an actual available sample.

## 4. How the system works

```mermaid
flowchart TD
    V[Video file] --> T[Read dimensions and timestamps]
    T --> D[Detect people and ball candidates]
    D --> I[Associate local track IDs]
    I --> C[Classify teams and roles]
    T --> P[Find pitch landmarks and markings]
    P --> H[Estimate image-to-pitch mapping]
    H --> G[Check camera motion and foot visibility]
    C --> Q[Check measurement eligibility]
    G --> Q
    Q --> M[Speed, distance and sprint calculations]
    Q --> R[Radar and occupancy heatmaps]
    M --> E[Event candidates and optional clips]
    C --> A[Local API and dashboard]
    R --> A
    E --> A
    A --> S[Export selected saved results to website]
```

An error early in the pipeline can invalidate several later outputs. A missed or wrongly identified player can spoil a trajectory. An incorrect pitch mapping can spoil speed even if the box looks right. A beautiful heatmap is not evidence that its positions are correct.

### Video and timing

PyAV reads frames and presentation timestamps. Video dimensions are automatic. Actual timestamps matter because not every recording has perfectly uniform frame spacing. Camera cuts and large gaps split continuity instead of treating different views as one motion path.

### Detection

Pretrained football models distributed through Roboflow's soccer example are run through Ultralytics. One model supplies people/ball-related detections; another supplies pitch keypoints. Model files are fingerprinted so a changed download cannot silently become a different experiment.

We did not train a new foundational detector from scratch. Much of the work improved inference, association, evidence checks and evaluation around existing models. High-resolution tiling was added because resizing an entire 4K frame made small players hard to detect. Overlapping crops keep more detail, restore boxes to the full image and merge duplicates, at a processing-cost increase.

### Tracking

A detector says “there is a person here.” A tracker tries to decide whether this is the same person seen earlier. Our tracker uses predicted motion, overlap, image appearance, torso color and assignment across competing boxes. Strong detections get first choice of existing IDs; weak detections can recover remaining tracks.

IDs are local bookkeeping, not names, shirt numbers or verified identities across camera cuts. Occlusion, similar kits and crossings can still cause ID changes.

Recent repairs stop invalid predicted boxes, reset motion/appearance at uncertain identity boundaries, require recovered identities to earn confirmation again, preserve the kit mismatch check during that warmup, and make short-gap thresholds insensitive to floating-point timestamp roundoff.

### Team and role classification

Torso colors are grouped into team A/B. These labels are arbitrary persistent groups, not automatically identified club names. The classifier uses multiple observations and can leave uncertain cases unknown. Additional guarded kit evidence helps distinguish officials; goalkeepers are harder because their kit differs from teammates. Similar colors, lighting and cropped bodies remain problems.

### Pitch mapping

A homography is a 3×3 transformation from image pixels to a flat pitch coordinate system. At least four useful non-collinear correspondences are needed mathematically; real reliability requires more evidence, correct landmark interpretation and appropriate spatial coverage.

The project assumes a configurable pitch size, default **105 × 68 metres**. It does not reliably infer the true physical pitch dimensions from arbitrary footage. Automatic video resolution and physical pitch dimensions are different things.

Automatic landmarks initialize mapping. Paint-line checks, center-circle geometry and optical flow attempt to improve it. Moving cameras require updated mappings. The broadcast experimental method is supported mainly around the center circle, not across the entire field. Separate overhead and penalty-area work exists, with its own assumptions and evaluations.

### Feet and ground contact

The usual position anchor is the bottom-center of the person's box. It approximates where feet meet the pitch. A lifted foot, moving leg, clipped box or occlusion makes that approximation unreliable. Pose-guided shoe/ankle experiments were also implemented, but the tested versions reduced usable continuity and were not adopted as the default.

Visible feet do not automatically prove ground contact. A planar pitch mapping is not valid for arbitrary airborne points. This is why dependable athlete speed remains much harder than drawing boxes.

### Speed, distance and sprints

For positions in metres and time in seconds:

`distance = sqrt((x2-x1)^2 + (y2-y1)^2)`

`speed in km/h = distance / elapsed seconds × 3.6`

At 25 fps, two frames are about 0.04 seconds apart. A 0.4-metre apparent jump corresponds to 36 km/h. Small pixel errors can therefore create large speed spikes. The telemetry engine checks identity, timing, mapping, contact/evidence and displacement before using observations. It smooths velocity over time and reports continuous observed fragments, not invented full-match totals.

Default settings include a 0.5-second smoothing window, 2-second minimum track duration, 18 km/h sprint threshold, 1-second minimum sprint duration and 36 km/h displacement screening limit. These are configurable analysis choices, not universal facts about athletes.

There are deliberately separate strict and experimental paths. Strict telemetry requires validated evidence and withholds unverified physical measurements. Experimental review allows conditional estimates with explicit assumptions. Missing speed means unavailable; it is not the same as a measured zero.

The whole-window method fits constant velocity to all observed positions in a window. Every point must remain within its assumed localization disk. Bounds combine constraints from all sample pairs. They assume steady motion and specified pixel uncertainty; they exclude camera, calibration, scale, identity and contact errors. The method does not create missing positions, establish ground truth, output new sprint counts or prove that a player maintained constant velocity.

### Radar, heatmaps and events

Radar projects eligible current observations onto the pitch. Missing frames remain empty. Heatmaps accumulate observed occupancy with time weighting and spatial smoothing. They are not possession percentages or pitch-control models, and fragmented track IDs are not automatically merged into one athlete.

Sprint and proximity-duel candidate logic, shot-bounded highlight planning and optional silent clip extraction exist. Proximity does not prove a tackle. Confirmed tackles, reliable possession and counterattack recognition are not implemented as validated product features.

## 5. What was built in each step

| Step | Delivered engineering | Remaining qualification |
|---|---|---|
| 1 Foundation | Configuration, units, observation contracts, CLI, tests | Release maintenance |
| 2 Video ingestion | Metadata, timestamps, decoding, cut/gap handling | Broader codec/device coverage |
| 3 Calibration | Homography, landmark initialization, geometry checks and camera updates | Reliable partial-view/camera-motion mapping and scale |
| 4 Detection/tracking | Model integration, tiling, association, local IDs and previews | Detection coverage, match-ball selection, ID continuity |
| 5 Classification | Team colors, role evidence, temporal classification and unknown states | Similar kits, officials, lighting and generalization |
| 6 Telemetry | Speed/distance/sprint engines, quality gates and synthetic tests | Validated real-player positions/contact/speeds |
| 7 Tactics | Radar, occupancy heatmaps, exports and synchronization | Continuous, accurate real-video positions |
| 8 Events/highlights | Candidate rules, clip windows, optional extraction/viewer | Actual event recognition accuracy; tackles/possession |
| 9 Backend | Uploads, SQLite jobs, worker, API, progress, cancel/retry, queries and media | Safe multi-user cloud operation and storage lifecycle |
| 10 Dashboard | Local React app and separate hosted saved-results interface | More usability coverage and dependable underlying results |
| 11 Deployment/validation | Local supervision, resource checks, evaluation tools and hosted viewer | Complete validation, cloud architecture and installers |

We are not simply “still on Step 7.” Steps 8–10 were implemented while Steps 6–7 measurement reliability remained open. Step 11 is partial. Mac/Windows desktop installers have not been delivered.

## 6. Important results and what they mean

| Evidence | Result | Correct interpretation |
|---|---|---|
| Current 15-second broadcast sample | 375 frames, 1280×720, 25 fps | Development sample, not a full match benchmark |
| Selected role review | 82/96 correct, 85.42% | Selected development crops; not overall accuracy |
| Selected team review | 64/64 correct | Four reviewed blue-player sequences; not universal team accuracy |
| Latest exact aerial tracker comparison | 331/682 matched reference observations; one adjacent ID change | Narrow 31-frame development diagnostic; missing detections remain important |
| Same tracking diagnostic | 143 eligible same-ID links; longest about 1.80 s | No two-second eligible player sequence in that diagnostic |
| Baseline broadcast geometry | 214/375 frames with geometry; 197 camera-stable | Coverage of checks, not measured position accuracy |
| Retained-refit trial | 227 geometry; 205 camera-stable | More coverage, but not automatically better speeds |
| Strict-window nominal continuity | Longest 0.40 s baseline, 0.48 s retained-refit | Still below the 0.50-second window; no mature speeds |
| Optional uncertainty-compatible displacement | 58 conditional speeds; longest fragment 1.44 s | Allows jumps compatible with assumed pixel bounds, not validated motion |
| Whole-window check | 33 accepted / 25 rejected out of those 58 | Better consistency screening; real speed still unverified |
| Same check with retained-refit geometry | 22 accepted / 29 rejected out of 51 | Shows why more pitch frames were not promoted as a speed improvement |
| Saved tactical output | 55 radar samples, 11 heatmaps, about 0.65% person-observation coverage | Sparse observed positions; no full-field coverage claim |

The 33 accepted whole-window estimates have a median pixel-only range width of roughly **8.34 km/h** in this trial. That is still broad, and it omits other sources of error. It is not reasonable to call these precise validated speeds.

Earlier tracking scores such as 332/682 and zero adjacent changes belong to other code snapshots. Earlier corrected detection comparisons reported 26/198 original versus 138/198 tiled observations. Historical tables sometimes contain superseded numbers. Follow `docs/reference-methodology-correction.md`, `docs/step07-closure.md` and the exact evaluation hashes rather than choosing the most flattering number.

Independent sensor work also found that raw GNSS/video disagreement was being interpreted too strongly. The methodology was corrected. Annotation centers, shoe positions and wearable coordinates are different references. A small discrepancy under shared geometry is not independent proof of real-world speed accuracy.

## 7. What we tried and did not adopt

- Larger 512-pixel pose crops: fewer eligible samples than 256 in the paired test; no speed improvement.
- Previous checked pitch fit as first seed: same 214/197 geometry/camera coverage and same 0.40-second longest nominal fragment.
- More camera features: coverage fell to 212/195 with no continuity benefit.
- Retaining a current checked refit after failed camera stabilization: kept optional; more geometry, but poorer accepted whole-window speed output in the later comparison.
- Wider ball-motion association and some field-context filters: produced incorrect selections in the tested sample; not enabled as production defaults.
- Specialist ball model: evaluated separately, not established as a general replacement.

Rejected trials are useful records. Repeating them without a changed hypothesis or new evidence wastes time and money.

## 8. Technologies and repository map

Python 3.11+ is the declared runtime. The current Mac environment uses Python 3.12. NumPy/SciPy handle numerical work and assignment; OpenCV handles image/geometry operations; PyAV handles media; Ultralytics runs pretrained models. FastAPI/Uvicorn provide the local API, and SQLite stores jobs/results indexes. React 19, TypeScript and Vite provide the local interface. The hosted viewer uses plain HTML/CSS/JavaScript. Git records source and evaluation history.

| Location | Purpose |
|---|---|
| `football_intelligence/video.py`, `ingestion.py`, `shots.py` | Timing, decoding, manifests, boundaries |
| `detection.py`, `model_assets.py`, `ball_selection.py` | Detectors, weights and ball candidates |
| `tracking.py`, `classification.py`, `contextual_roles.py` | IDs, teams and roles |
| `calibration.py`, `measurement_quality.py`, `real_measurements.py` | Mapping and experimental position checks |
| `overhead_calibration.py`, `penalty_geometry.py` | Other view-specific geometry approaches |
| `feet.py`, `foot_review.py`, `position_sensitivity.py` | Pose trials and localization uncertainty |
| `telemetry.py`, `telemetry_io.py` | Strict/experimental measurement engines |
| `motion_window.py`, `motion_review.py` | Whole-window speed screening |
| `tactical.py`, `tactical_io.py`, `tactical_render.py` | Radar/occupancy/heatmaps |
| `events.py`, `highlights.py`, `highlight_viewer.py` | Candidates and optional clips |
| `api.py`, `jobs.py`, `result_queries.py` | Local service, queue, worker, indexed access |
| `frontend/` | Local React application |
| `web/results/` | Hosted saved-results UI source |
| `scripts/` | Launchers, replays, evaluation, export and recovery tools |
| `tests/` | Software regression tests |
| `evaluations/` | Checked-in small evaluation results |
| `docs/` | Original request, step reports, limitations and design |
| `data/` | Ignored local models, videos, jobs, experiment outputs and Sites checkout |

## 9. How to run it yourself

### Existing Mac workspace

Open `/Users/akobir/Documents/ChatGPT/Football Analytics` in VS Code. From its terminal:

```sh
.venv/bin/python scripts/run_dashboard.py
```

Open `http://127.0.0.1:8000/dashboard/`. If Connection asks for a token, use the temporary local API token printed by this launcher. It is not a ChatGPT token and does not require buying API credits. Keep the terminal running. Ctrl-C stops the app and worker. An already occupied port can be avoided with `--port 8001`.

Choose New analysis and your video. Start with a short frame limit such as 150 to check cost and compatibility. Resolution and timing are read automatically. A frame limit is not a fixed duration across every frame rate. Video preview generation is optional and normally off; data-only runs do not produce a playable annotated clip.

### Fresh machine

```sh
git clone https://github.com/AkobirNuraliyev11/Football_Analytics.git
cd Football_Analytics
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[backend,detection]'
python -m football_intelligence download-models
cd frontend
npm ci
npm run build
cd ..
python scripts/run_dashboard.py
```

Use an appropriate installed Node version (the project documents Node 22.12+). On Windows use your installed Python launcher to create the environment and `.venv\Scripts\Activate.ps1` to activate it; `source` is a macOS/Linux shell command. Windows-specific end-to-end packaging has not been verified. Initial dependencies and model downloads require internet; the processing runs locally afterward.

A fresh clone does not contain videos, weights, cached analyses or your existing virtual environment. `prepare_dashboard_demo.py` needs existing local data; it is not a universal way to recreate missing samples. Source recovery instructions are in `THIRD_PARTY.md` and `scripts/restore_samples.py`. The assistant obtained the development videos; you did not originally supply them.

### Useful checks

```sh
.venv/bin/python -m unittest discover -s tests -q
.venv/bin/python -m football_intelligence --help
# From frontend/, with Node installed:
npm test
npm run build
```

The November 30 handoff reran Python tests only; it did not rerun the frontend build or deploy the website.

## 10. Local operations and product limits

The backend has authenticated requests, durable jobs, progress, cancellation, explicit retry, indexed queries and optional media streaming. It checks upload size, resolution, disk reserve and queue capacity. Current documented defaults include 2 GiB inputs, 8,294,400 pixels, ten active/queued jobs, a 512 MiB disk reserve and a six-hour cooperative job budget.

These are not a completed cloud security/operations design. A blocked decoder or model call can overrun cooperative limits. Multi-user authorization, hard isolation, storage retention and production hosting need further work. Native Mac/Windows installers remain a later phase. Review dependency/model/media terms before commercial distribution; the repository's source license does not settle third-party rights.

## 11. What must be preserved before changing tools or computers

GitHub contains committed code and reports. It does not contain everything needed to reproduce the saved website. `.gitignore` excludes `data/`, `.venv/`, weights, build outputs and `node_modules/`.

Preserve the workspace if possible, especially `data/models/`, `data/backend/jobs/`, `data/upload-review/`, `data/soccertrack-reference/` and `data/published-football-results/`. Do not publish API tokens, `.env`, database files or source-hosting credentials. A source-only archive is convenient, but it does not replace the saved-data backup.

The handoff package accompanying this guide includes a source snapshot with the current speed code and a separate selected-data archive for the current broadcast experiments. The data archive is private/local material, not a request to add video to GitHub. It is not a full backup of every historical experiment, model or database.

## 12. Recommended next work

1. Confirm the deployment result for the completed 33-sample speed-table update. Next evaluate the steady-motion assumption and uncertainty against independent position references; do not silently turn estimates into validated speeds.
2. Keep pitch recovery optional: its increased coverage did not improve the consistent speed-window count. Investigate foot-anchor and geometry error separately on consecutive frames.
3. Add independent, carefully reviewed position/identity references for difficult sequences. The existing footage can support annotation work, but cannot by itself establish unknown true physical speed.
4. Improve detector coverage and match-ball selection using fixed evaluation sets. Keep training/development frames separate from final evaluation. Avoid claiming progress from threshold tuning on the same few frames.
5. When new data become possible, use known-distance/timing footage or appropriately aligned independent references to quantify speed error. For the smartphone research, capture paired recordings of the same action under controlled conditions.
6. Implement possession and actual event recognition after player/ball evidence is dependable. Then address cloud operation, installers and broader product release.

The project has real reusable software: a complete data path, interfaces, quality checks, evaluation tooling and revision history. Its main unfinished component is measurement quality, not merely dashboard design. Further progress should be judged by fixed, reproducible comparisons and practical user-visible reliability.
