# Copy this prompt into the next coding AI

You are continuing my existing Football Analytics project. Do not start over or replace it with a mock dashboard. First inspect the repository and any attached source/data handoff archives. Explain briefly what you verified before changing code.

## My goal and preferences

I want a usable single-camera football analytics product: automatic video ingestion, player and ball detection, stable tracking, teams/roles, pitch radar, heatmaps, dependable speed/distance/sprints, useful events and highlights. Mac and Windows applications are the final packaging stage, after model/system reliability. I also want to research the accuracy lost when using smartphone recordings instead of expensive cameras or drones; this comparison has not been completed.

I prefer practical progress, reasonable autonomous decisions and clear explanations. Do not repeatedly ask permission for already authorized reversible work. Commit and push tested completed milestones to my existing GitHub repository. Do not promise that all errors or an 86% overall target are solved without suitable evaluation. Do not invent metrics or hide uncertainty to make the app look complete.

The public-facing product must remain simple. I rejected an interface full of model comparisons, evidence libraries and research failure reports. Keep detailed research in repository documentation, not dashboard cards. Concise “Estimated” labels and useful empty states are appropriate. Do not generate a new preview clip unless I ask. Use existing footage for now; I previously declined a new known-distance/GPS recording. The assistant originally obtained the development samples; I did not supply them.

Historical November 23/26 deadlines are past. Do not assume a new deadline.

## Repository, environment and first reads

- GitHub: https://github.com/AkobirNuraliyev11/Football_Analytics
- Main branch: `main`.
- Mac workspace: `/Users/akobir/Documents/ChatGPT/Football Analytics`.
- Last completed engineering commit before the documentation handoff: `7280831` (November 25, 2026).
- Read `docs/PROJECT_GUIDE_2026-11-30.md`, then `CONTINUE_PROJECT.md`, `README.md`, the relevant step docs and source. Newer handoff facts supersede historical UI/status prose. The original request in `docs/ORIGINAL_REQUEST.txt` is historical context, not permission to restart the step-by-step process.
- Run `git status --short` before edits. Preserve `examples/lumiere_offline_demo.py` and `generated_images/`; they are unrelated untracked items.
- Python environment: `.venv/bin/python`. Project requires Python 3.11+. The local environment uses 3.12.
- Cached Node runtime, if needed on this Mac: `data/tooling/node-v22.23.4-darwin-arm64/bin/node`.
- Inspect any applicable AGENTS.md/tool/skill instructions in your own environment. Do not assume the previous AI's tools or credentials still work.

## Two applications: do not confuse them

1. `frontend/` is the React/TypeScript/Vite local dashboard. FastAPI + SQLite + a supervised Python worker accept local video uploads and produce analyses. Launch with `.venv/bin/python scripts/run_dashboard.py`; open `http://127.0.0.1:8000/dashboard/`. The printed temporary token belongs to the local API, not ChatGPT. Model downloads and frontend build are required on a fresh machine.
2. `web/results/` is the separate static saved-results product website. It does not run cloud inference or process uploaded videos. Exporter: `scripts/export_hosted_results.py`. Checkout: `data/published-football-results`. URL: https://football-analytics-results.carefreefudge5.chatgpt.site . Existing Site project ID: `appgprj_6b03c27a2f7c8191883e8d5e3911c81d`. Last verified audience owner-private; preserve it. Do not create a new site for an update. Follow the available Sites workflow and refresh credentials without exposing or storing secrets.

The cleaned hosted navigation is Match review / Players / Heatmaps / Speeds / Moments. The default map shows explicitly labeled camera-frame positions from observed boxes; optional pitch positions are sparse real samples. Manual moments are localStorage bookmarks, not detected events. Last completed Sites source checkout was `7cee63b`; do not confuse its source SHA with GitHub's main SHA.

## Exact interrupted work

We were working on pitch continuity and reliable speeds. The last turn created these unfinished local files/edits:

- New `football_intelligence/motion_window.py`: constant-velocity least-squares fit to all observed positions in a window. Rejects when any sample falls outside its supplied localization disk. Conservative velocity-component bounds use all pairwise constraints, enclosing disks by axis-aligned squares.
- New `football_intelligence/motion_review.py`: provenance-checked replay over experimental TelemetryEngine fragments; requires a complete continuous measurement window and mature identity; clears window history across missing/invalid fragments.
- New `scripts/compare_motion_windows.py`: command-line wrapper.
- New `tests/test_motion_window.py`: known motion, timestamp origin, endpoint jitter, interior jump rejection, bounds, zero speed, invalid/short inputs, camera-gap recovery and provenance mismatch tests.
- Modified `scripts/export_hosted_results.py`: calls the new motion review on the exact saved website tracks/geometry and exports only accepted estimates, rather than all 58 previous samples.
- Modified `web/results/app.js`: concise text says ranges assume steady movement and cover pixel uncertainty only.

These changes were uncommitted when the handoff was requested. They are included in the local source handoff ZIP, but may not exist in a GitHub-only clone. The latest full Python suite on November 30 passed **270 tests**; duplicate macOS OpenCV/PyAV AVFoundation class warnings were emitted without test failure. Frontend/export/browser checks and publication for this change remain unfinished. No successful publication of the 33-sample update occurred. Do not claim it is already live.

The source helper had been launched to open the Sites repository, but did not complete the content/package/deploy workflow. A stale session or credential may be gone/expired; inspect state and resume properly. Do not continue an old helper blindly.

### Latest measured outcomes

- Existing broadcast baseline: 375 frames, 15 seconds, 1280×720, 25 fps.
- Baseline geometry: 214/375 frames with geometry, 197 camera-stable. Nominal longest accepted position fragment 0.40 seconds, no mature physical speeds.
- Optional retained-current-refit trial: 227 geometry, 205 camera-stable, nominal longest 0.48 seconds; still no mature physical speeds.
- Optional pixel-bound-compatible displacement + separate identity maturity: baseline 58 conditional speed samples, longest fragment 1.44 seconds. Those are not independently validated speeds.
- New whole-window check on baseline: 33 conditional estimates accepted, 25 withheld for inconsistent motion. Median accepted pixel-only range width approximately 8.34 km/h. This is still broad and excludes calibration/camera/scale/contact errors.
- Same check on retained-refit geometry: 22 accepted, 29 rejected out of 51 candidate samples; longest optional-uncertainty fragment 1.08 seconds. Therefore do not promote retained-refit merely because its geometry coverage increased.
- No new validated sprint count or distance total follows from the window fitter. Its steady-motion assumption can reject acceleration/turning; acceptance is not proof of true constant velocity.

## What is implemented versus unresolved

Steps 1–8 core engineering exist; Steps 9–10 local workflow/UI exist; Step 11 local reliability/validation is partial. Steps 6–7 real measurement reliability remain unresolved, but the project is not waiting to implement Step 8 from scratch.

- Automatic video dimensions/timestamps: implemented. Default physical pitch size 105×68 m is an assumption, not automatically measured truth.
- Models: pretrained football player and pitch keypoint checkpoints via Roboflow/Ultralytics, hash-pinned in `model_assets.py`. No new detector was trained in recent work. Optional YOLO11n pose and specialist-ball experiments exist; do not silently enable them.
- Tracking: local IDs, motion/appearance assignment, confidence-priority matching, uncertainty boundaries, invalid-box prevention, reconfirmation and kit gating. No verified cross-shot athlete identity.
- Classification: torso-color A/B groups and guarded role consensus. Selected development review: 82/96 roles correct; 64/64 selected blue-player team observations correct. Not overall or held-out accuracy.
- Exact latest aerial tracker diagnostic: 31 frames, 331/682 matched observations, 248 same-ID adjacent links, 143 eligible links, one adjacent ID change, longest 1.8018 s. Before/after latest fixes are unchanged on this sample. Older 332/682 and zero-change results are different snapshots.
- Ball: match-ball ambiguity remains. In one aerial diagnostic a reference-near candidate existed on 29/31 frames, but selector resolved none. Do not call raw candidate recall successful ball tracking.
- Geometry/feet: center-circle paint/flow and foot visibility checks are experimental. Visible feet do not prove ground contact. Missing/off-camera points remain missing.
- Telemetry: strict validated path remains separate from experimental review. Do not lower gates or label estimates validated just to populate charts.
- Radar/heatmaps: implemented, but saved position coverage sparse (55 radar samples, 11 heatmaps, about 0.65% person observations). Heatmaps are occupancy, not possession/pitch control.
- Events: sprint and proximity-duel candidate logic and optional clip extraction exist. Confirmed tackles, dependable possession and counterattacks are not implemented.
- Backend: upload/jobs/progress/cancel/retry/indexed results/media implemented locally. Hard isolation, storage retention, multi-user cloud design and native desktop installers remain unfinished.

## Key files and inputs

Core modules: `tracking.py`, `classification.py`, `contextual_roles.py`, `measurement_quality.py`, `real_measurements.py`, `telemetry.py`, `tactical.py`, `events.py`, `api.py`, `jobs.py` under `football_intelligence/`.

Current broadcast source:
`data/backend/jobs/413e40e1-2318-4b13-90b2-331d2aab81fd/source.video`
SHA-256: `386ddffcb89b0f1d64d0210268b77da92ecb98758962a1ce08575c07bed01609`.
Original manifest/calibrations/tracks are in that job's **analysis/** subfolder.

Saved website tracks: `data/upload-review/context-integrated-replay/tracks.jsonl`
SHA-256: `13a8f1c381a077211d1f7a34b47e142318f0adf5a30aa6a81a02da5637903f1a`.
Website geometry: `data/upload-review/context-transport-measurements/`.
Its quality JSONL SHA: `309f0894563b4116e2be3ece61567b8993d6bbe5d719008b6241846e111cf1d3`.
Maps: `data/upload-review/published-position-maps/`.

Latest tracker replay: `data/upload-review/separate-confirmation-replay/`.
Its tracks SHA: `39be93d41da69119d18536b4cfa0f3ab097cf8f7401aae130d26d6a388940da6`.
Latest paired geometry: `data/upload-review/current-tracks-baseline/` and `current-tracks-refit/`.
Final bounded-window reports: `data/upload-review/window-motion-bounded-baseline.json` and `window-motion-bounded-refit.json`. Earlier similarly named unbounded reports are intermediate trials, not the final bounds formula.

Selected labels: `data/upload-review/kit-sequence-references.json`.
Aerial source/reference/cache: `data/soccertrack-reference/`; pinned metadata in `evaluations/soccertrack-sample.json`.

Useful checked-in evaluations: `continuity-recovery-nov25.json`, `tracking-pitch-followup-nov25.json`, `uncertain-motion-nov24.json`, `pose-resolution-nov24.json`.

`data/`, models, virtual environments and build outputs are Git-ignored. A GitHub connection alone cannot access these local artifacts. If only source is available, first report which experiments cannot be reproduced; use attached private data archives or documented recovery scripts. Do not fabricate absent results or ask for files already present in accessible tools. Original public sample recovery is documented in `THIRD_PARTY.md` and `scripts/restore_samples.py`.

## Avoid repeating failed approaches

Read the evaluation history before trying previous-fit-first pitch seeds, denser camera features, higher-resolution pose crops, widened ball motion or pitch-context ball filtering. These were tested without a convincing improvement. Do not interpret GNSS/video disagreement as pure detector error: `docs/reference-methodology-correction.md` supersedes early sensor claims. Use the same source, frames, tracks, calibration and quality hashes in paired comparisons.

## Immediate next actions

1. Inspect local Git/source/archive state and confirm the unfinished files above. Rerun targeted checks if code differs.
2. Review the motion fitter mathematically and test no gap/identity/reference crossing. Its uncertainty assumptions must remain visible in data and concise UI labels.
3. Finish exporter checks against the saved website inputs, verify every published speed row maps to the correct frame/player and accepted window, then verify player filtering and video seeking in the browser. Keep the existing product design.
4. Commit/push a completed tested milestone. If publishing, use the existing private Site, exact pushed source/archive and current tool workflow. Report pending publication honestly; do not claim success before it is returned.
5. Continue pitch/foot continuity work with bounded hypotheses and measured comparisons. Keep strict physical speeds withheld until evidence supports them. Explain specific remaining blockers instead of promising “all solved.”

## Commands

```sh
.venv/bin/python -m unittest discover -s tests -q
.venv/bin/python scripts/run_dashboard.py
.venv/bin/python scripts/compare_motion_windows.py data/upload-review/separate-confirmation-replay/tracks.jsonl data/upload-review/current-tracks-baseline data/upload-review/new-window-comparison.json
```

The comparison refuses an existing output file. Use a fresh name. For a fresh installation, follow README/step-10 instructions and install dependencies/model weights; do not assume the original Mac's environment transfers.

First respond with your verified understanding of the current state and the next concrete action. Continue the existing work rather than generating another plan-only answer.
