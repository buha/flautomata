# Kaval / flute acoustics: execution plan

Status: written 2025-12-15, owner decisions of section 13 folded in. No phase has been started.
Root directory for everything: `/Users/darius.berghe/kaval` (called `ROOT` below). Nothing may be written outside `ROOT`.

## 1. Goal and non-goals

Goal chain (each step is only attempted after the previous gate passes):

1. Predict the passive resonances of a flute from its measured geometry, with zero fitted parameters.
2. Predict the blown pitch of a flute under one fixed, machine-defined embouchure ("canonical embouchure").
3. Apply 1 and 2 to instruments known only from measurements (ancient flutes).
4. Search for new keyless flute designs.

Non-goals (do not work on these, do not propose them as remedies):

- Solving or simulating Navier-Stokes (CFD, LES, DNS) in any form.
- Predicting timbre (harmonic amplitudes). Timbre data is recorded in Phase 3 but no gate depends on it.
- Predicting what a human player will produce. All blown-pitch claims are for the canonical embouchure only.
- Robotic fingers. Holes are opened and closed by hand with tape in every phase.

## 2. Rules for the executor

- R1. Do the tasks in ID order. Do not start a phase before the previous phase's gate is recorded as PASS in `reports/gates.md`.
- R2. A task is done only when every item under "Success" is true and every file under "Deliverables" exists.
- R3. If a success criterion fails, follow the task's "On failure" text exactly. If there is none, stop, write the numbers to the phase report, and ask the owner.
- R4. Never change a threshold, a dataset, or a model definition in this file to make a criterion pass. Propose the change to the owner instead.
- R5. Never add a fitted parameter that this plan does not list. The complete list of fitted parameters per task is given in the task.
- R6. `ROOT/repo/` is the untouched backup clone of the old repository, WAV files included. It is read-only. Never edit, commit, push or delete it.
- R7. Never push to any remote, never create a GitHub release, and never delete measurement files. Steps marked `[OWNER]` are run by the owner only.
- R11. Before buying any part, complete the BOM task of that rig (section 15). If the rig total exceeds its soft cap, stop and ask the owner.
- R8. Tasks marked `[HW]` need a human with the hardware. A model executor prepares software and instructions for them and then stops.
- R9. Code comments are one line maximum.
- R10. Every measured frequency is stored with at least 0.01 Hz resolution and with the air temperature at the time of measurement.

## 3. Definitions used everywhere

- **Units in files:** millimetres, hertz, degrees Celsius, pascals. OpenWInD calls take metres; convert at the call site only.
- **Cents error:** `e = 1200 * log2(f_pred / f_meas)`. Positive means the prediction is sharp.
- **RMS / MAX:** root-mean-square and maximum absolute value of `e` over the stated set of points.
- **Register n:** the n-th playing frequency of a fingering, counted from the lowest, n = 1, 2, 3.
- **Bore radius a0:** bore radius at the blowing end.
- **Model M(instrument, fingering, T, Le, k):** the only prediction model allowed in Phases 1 to 4. Exact definition:
  1. Build `main_bore` from the instrument's bore points, shifted by `+Le` along the axis.
  2. Prepend a cylinder from 0 to `Le` with radius `a0`.
  3. Shift every hole position by `+Le`. Hole rows are `[label, position, radius, chimney]`.
  4. Call `openwind.ImpedanceComputation(F, main_bore, holes, chart, note=fingering, temperature=T)` with all other arguments left at their defaults in openwind 0.12.4.
  5. Return `antiresonance_frequencies(k=k)`.
  6. `F = numpy.arange(100, 1500, 0.5)` in Phase 1 and `numpy.arange(50, 3000, 0.5)` from Phase 2 on.
- **Passive mode:** `Le = 0.6133 * a0`. Used for tapped tubes and for Rig A.
- **Blown mode:** `Le` is supplied by the task (fitted in Phase 1, given by the excitation model in Phase 4).
- **Temperature normalisation:** `f20 = f * sqrt(293.15 / (T + 273.15))`.
- **Fingering chart convention:** `x` closed, `o` open, one column per fingering, as in OpenWInD.

## 4. Facts already established (do not re-derive, do reproduce in T1.2)

Measured on 2025-12-15 with `eval/baseline_eval.py` and `eval/openwind_probe.py`:

| Dataset | Model | Fitted | Result |
|---|---|---|---|
| D3 Turkish kaval A♯, 11 fingerings x 3 registers | legacy `legacy/acoustics/tube.py`, `dle` = 60 mm | none | RMS 35.8 / 32.0 / 41.7 cents in registers 1 / 2 / 3, MAX 79.9 |
| D1 bare tube 14.3 mm, tapped, 6 lengths x 3 registers | M, passive mode | T only | T = 19.7 °C, RMS 4.9, MAX 10.2 |
| D2 bare tube 14.3 mm, blown, 6 lengths x 3 registers | M, blown mode, Le = 25 mm | T only | T = 12.3 °C, RMS 13.0, MAX 27.9 |
| D3 Turkish kaval A♯ | M, blown mode, Le = 30 mm | T only | T = 5.1 °C, RMS 20.7, MAX 55.0 |

Consequences that shape this plan:

- In the legacy data, `T` and `Le` are degenerate (every 10 mm of `Le` shifts the fitted `T` by about 10 °C). Legacy data cannot separate them.
- Legacy frequencies are integer hertz, which is ±4 cents at 220 Hz. D1 is already at that floor.
- Therefore legacy data can show the model is not worse than 5 cents on bare tubes, and nothing more. New measurements (Phase 2) are required.

## 5. Directory layout (create in Phase 0, use exactly these names)

```
ROOT/
  PLAN.md
  repo/                 backup clone of the old repository, read-only, git-ignored
  legacy/               the old repository's files, moved here by T0.1, never edited afterwards
  eval/                 the two existing probe scripts; only their input paths are changed, by T0.1
  scripts/              helper scripts (fetch_legacy_wav.sh)
  design/               constraints.yaml for Phase 6
  pyproject.toml
  flutelab/             Python package
    metrics.py  instrument.py  model.py  legacy.py  peaks.py
  tests/
  instruments/          one YAML file per instrument
  data/legacy/          converted legacy data (CSV)
  data/rigA/            Rig A measurements
  data/rigB/            Rig B measurements
  rigA/                 Rig A acquisition code and build notes
  rigB/                 Rig B firmware, control code and build notes
  reports/              phaseN.md and gates.md
```

Instrument YAML schema (all keys required, no others allowed):

```yaml
id: ppr14.3-770              # equals the file name without .yaml
source: legacy/analyzer/ppr14.3-770.analyze.conf
bore:                        # [distance from blowing end, inner diameter], at least 2 rows
  - [0.0, 14.3]
  - [770.0, 14.3]
wall: 3.05                   # wall thickness = chimney height of every hole
holes:                       # [label, distance from blowing end to hole centre, diameter]
  - [h1, 660.0, 8.0]
fingerings:                  # label -> list of OPEN hole labels
  p0: []
  p1: [h1]
tolerance: {length: 0.5, diameter: 0.05}   # measurement uncertainty of this file
```

## 6. Phase 0: workspace

### T0.1 Repository and environment

The new work continues the old repository `github.com/buha/kaval` with the WAV files removed from its history. This was tested on 2025-12-15: after stripping `*.wav` from all 53 commits, a fresh clone has a 49 KiB pack and 26 files (before: 13 WAV blobs, 97 MB). The repository has 0 forks.

Steps:

1. Check that `ROOT/repo` is at commit `3125ccb`. Install `git-filter-repo` with `brew install git-filter-repo`.
2. `git clone --no-local ROOT/repo ROOT/.rewrite`, then inside `.rewrite` run `git filter-repo --invert-paths --path-glob '*.wav'`.
3. Verify inside `.rewrite`: `git log --oneline | wc -l` prints 53; `git rev-list --objects --all | grep -ci '\.wav$'` prints 0; `git count-objects -vH` shows `size-pack` below 1 MiB.
4. Inside `.rewrite`: `mkdir legacy`, `git mv` every tracked top-level entry into `legacy/`, commit with message `Move 2020 code and data to legacy/`.
5. Move `.rewrite/.git` to `ROOT/.git` and `.rewrite/legacy` to `ROOT/legacy`, then delete `.rewrite`.
6. Copy the 13 WAV files from `ROOT/repo/measurements/embouchure-correction/` to `ROOT/data/legacy/wav/`. Write their SHA-256 sums to `data/legacy/wav.sha256` (tracked). Zip them to `ROOT/legacy-wav-2020.zip` (not tracked).
7. Write `scripts/fetch_legacy_wav.sh` that downloads `legacy-wav-2020.zip` from the release `legacy-wav-2020` of `buha/kaval`, unzips it into `data/legacy/wav/` and checks `wav.sha256`.
8. In `eval/baseline_eval.py` and `eval/openwind_probe.py` replace the path prefix `repo/` (and the working-directory assumption of `baseline_eval.py`) so that both run from `ROOT` against `legacy/`. Change nothing else in them.
9. Create `.gitignore` containing exactly: `.venv/`, `repo/`, `.pi/`, `*.wav`, `*.zip`, `__pycache__/`.
10. `[OWNER]` Publish, as GitHub user `buha` over https: `git remote add origin https://github.com/buha/kaval.git`, `git push --force origin master`, `gh release create legacy-wav-2020 legacy-wav-2020.zip --notes "2020 recordings removed from git history"`.
11. After step 10, clone `https://github.com/buha/kaval` into `ROOT/.verify`, check that `.verify/.git` is below 5 MB and that `scripts/fetch_legacy_wav.sh` succeeds inside it, then delete `.verify`.

Known limits of the rewrite: every commit hash changes; GitHub may keep the old objects on its servers until its own garbage collection, but fresh clones do not download them.

Fallback, used only if the owner declines step 10 or step 11 measures 5 MB or more: delete `ROOT/.git`, run `git init` in `ROOT`, keep `legacy/` as plain files, add the line `Imported from github.com/buha/kaval at 3125ccb` to `legacy/README.md`, and the owner publishes the result as a new repository named `flautomata`. All other tasks are unchanged.

12. Create `pyproject.toml` for package `flutelab`, Python `>=3.11,<3.12`, dependencies pinned: `openwind==0.12.4`, `numpy`, `scipy`, `pyyaml`, `soundfile`, `sounddevice`, `pytest`. Record the resolved versions in `requirements.lock` with `uv pip freeze`.
13. Install into the existing `ROOT/.venv`.

Success: steps 3 and 11 print the stated values (or the fallback was taken and recorded in `reports/gates.md`). `ROOT/.venv/bin/python -c "import openwind, flutelab"` exits 0. `git status` shows `repo/` and `.venv/` as ignored. Both `eval/` scripts run from `ROOT` and print the numbers of section 4.

Steps 10 and 11 do not block T0.2 or Phase 1; they must be done before gate G1.

### T0.2 Core library

Implement:

- `flutelab/metrics.py`: `cents(f_pred, f_meas)`, `rms(list)`, `max_abs(list)`, `f20(f, T)`.
- `flutelab/instrument.py`: `load(path)` validating the schema of section 5 and raising `ValueError` on any missing or extra key.
- `flutelab/model.py`: `predict(instrument, fingering, T, Le, k, F)` implementing M of section 3 exactly.

Success: `pytest tests/` passes with at least these tests:

- `cents(440, 220) == 1200` and `cents(220, 220) == 0`.
- `predict` on a bare 765 mm x 14.3 mm tube, `T = 20`, `Le = 0`, `k = 3`, Phase 1 grid, returns 220.23, 442.39, 664.88 Hz, each within ±0.05 Hz.
- `load` rejects a YAML file with an extra key.

### Gate G0

PASS when T0.1 and T0.2 succeed. Write `G0: PASS <date>` to `reports/gates.md`.

## 7. Phase 1: legacy data through the new model (software only)

### T1.1 Convert legacy data

Write `flutelab/legacy.py` that reads from `legacy/` and writes `data/legacy/points.csv` with columns `dataset,instrument,fingering,register,f_meas_hz`.

| Dataset | Source file | Columns used | Rows required |
|---|---|---|---|
| D1 | `legacy/measurements/embouchure-correction/ppr-d14.3.csv` | `fr1,fr2,fr3` | 18 |
| D2 | same file | `fb1,fb2,fb3` | 18 |
| D3 | `legacy/measurements/scales/turkish-kaval-la#.csv` | `H1,H2,H3` | 33 |
| D4a | `legacy/measurements/harmonics/triple-layer-ppr-d14.3mm.csv` | `H1..H10`, non-empty cells | 127 |
| D4b | `legacy/measurements/harmonics/triple-layer-ppr-d17.6mm.csv` | `H1..H10`, non-empty cells | 114 |

For D1, D2, D4a, D4b the instrument id is `ppr<diameter>-<length>` and the fingering is `p0`. For D4 the `register` column holds the harmonic number.

Also write one instrument YAML per `legacy/analyzer/*.conf` file (8 files) into `instruments/`, with:

- `bore` cylindrical from 0 to `lt` at diameter `dt`, `wall = gt`.
- Holes labelled `h1..hN` in order of decreasing distance from the blowing end.
- Fingerings `p0..pN`, where `pk` opens `h1..hk` and closes the rest. `Position k` in a scale CSV is fingering `pk` (confirmed by the owner).
- `tolerance: {length: 1.0, diameter: 0.5}`.

Success: `points.csv` has exactly 310 data rows with the per-dataset counts above. `instruments/` holds 8 files that all pass `flutelab.instrument.load`.

### T1.2 Reproduce the baseline

Write `flutelab/eval_legacy.py`, runnable as `python -m flutelab.eval_legacy`, that writes `reports/phase1_table.csv`. For each line below it computes M at `T = 20`, then fits `T` in closed form (mean cents offset, converted with `f ∝ sqrt(T_K)`), then reports `T`, RMS, MAX. `T` is the only fitted parameter.

Success (all four lines within the stated tolerance):

| Dataset | Le | T (°C) | RMS | MAX |
|---|---|---|---|---|
| D1 | `0.6133 * 7.15` mm | 19.7 ± 0.2 | 4.9 ± 0.2 | 10.2 ± 0.3 |
| D2 | 25 mm | 12.3 ± 0.2 | 13.0 ± 0.2 | 27.9 ± 0.3 |
| D3 | 30 mm | 5.1 ± 0.2 | 20.7 ± 0.2 | 55.0 ± 0.3 |
| D3 | 50 mm | 25.3 ± 0.2 | 23.8 ± 0.2 | 62.0 ± 0.3 |

On failure: diff against `eval/openwind_probe.py`, which is the reference implementation. Fix `flutelab`, not the probe.

### T1.3 Re-analyse the legacy recordings

Input: the 13 WAV files in `data/legacy/wav/`. Their content (blown, tapped, or both) is not documented.

Steps for each file:

1. Compute a spectrogram: Hann window of 65536 samples, hop 8192 samples, at the file's own sample rate.
2. In each frame take the highest peak between 150 and 1500 Hz and refine it by parabolic interpolation of the log magnitude.
3. A "stable segment" is a run of at least 4 consecutive frames whose peak frequencies all lie within ±5 cents of the run's median and whose peak is at least 20 dB above the frame's median magnitude.
4. Write one row per stable segment to `data/legacy/wav_segments.csv`: `file,t_start_s,t_end_s,f_median_hz,f_std_cents,peak_db_over_median`.

Success: every one of the 13 files either has at least one row or is listed in `data/legacy/wav_no_pitch.txt`. No interpretation of the segments is required.

Note for the report only: the file names say 425 mm where the CSV says 415 mm. Record the discrepancy; do not correct either.

### T1.4 Phase report

Write `reports/phase1.md` containing: the table from T1.2, the row counts from T1.1, the segment count per file from T1.3, and the legacy-model numbers from section 4. Maximum 60 lines. No model changes or tuning are allowed in this phase.

### Gate G1

PASS when T1.1, T1.2, T1.3 and T1.4 succeed.

## 8. Phase 2: Rig A, passive resonance measurement (no blowing)

Purpose: measure the open-open resonances of a tube to better than 1 cent and test model M in passive mode with zero fitted parameters.

### T2.0 Rig A bill of materials

Follow section 15 for the items of the T2.1 requirement table. Soft cap: 150 EUR.

Success: `reports/bom_rigA.csv` satisfies the BOM rules of section 15 and its total is at or below the cap.

### T2.1 `[HW]` Build Rig A

Requirements (a part meets the requirement or it is not used):

| Item | Requirement |
|---|---|
| Audio interface | 2 inputs, 1 output, 48 kHz, 24 bit, input 1 and output 1 on the same clock |
| Internal microphone | capsule plus the cable length inside the bore has a total volume of at most 100 mm³ |
| Internal microphone position | capsule centre 60 ± 2 mm inside the blowing end, on the bore axis ± 3 mm |
| Loudspeaker | any full-range driver, usable from 100 Hz to 3 kHz, 300 ± 20 mm from the blowing end, on the tube axis |
| Thermometer | accuracy ±0.2 °C or better, logged by the PC, sensor within 100 mm of the tube middle, not touching it |
| Hygrometer | relative humidity, accuracy ±3 % or better, logged |
| Support | tube held horizontally on two supports of at most 10 mm width each, nothing within 150 mm of either end or of any open hole |
| Hole closure | closed holes are covered with one layer of PVC electrical tape on the outside surface |

Interface output 1 is also wired to interface input 2 (electrical loopback reference).

Deliverable: `rigA/BUILD.md` with a photo list, the part names used, and the measured values of every requirement above.

### T2.2 Acquisition and peak software

Write `rigA/measure.py` and `flutelab/peaks.py`.

- Stimulus: exponential sine sweep, 80 Hz to 3200 Hz, 20 s, followed by 2 s of silence, peak level set so the microphone channel peaks between −12 and −3 dBFS.
- Transfer function: `H(f) = FFT(input 1) / FFT(input 2)`, evaluated on the full 22 s record.
- Peak extraction: for each local maximum of `|H|` between 100 and 3000 Hz that is at least 10 dB above the median of `|H|` in ±20 % around it, fit a single complex Lorentzian plus complex linear background to `H` within ±1.5 % of the maximum. Report centre frequency `f` and quality factor `Q`.
- One measurement writes `data/rigA/<instrument>/<fingering>/<ISO timestamp>.json` with keys `instrument, fingering, T, RH, peaks: [{n, f, Q}], f20: [...]` and the raw recording next to it as WAV.
- The tube must rest untouched for 10 minutes before a measurement. `measure.py` refuses to record if `T` changed by more than 0.2 °C in the preceding 60 s.

Success (software only, before hardware exists): `pytest tests/test_peaks.py` passes a test that synthesises `H` as the sum of three Lorentzians at 220.00, 441.50 and 663.70 Hz with Q = 40 plus white noise at −40 dB and recovers each frequency within ±0.02 Hz.

### T2.3 `[HW]` Repeatability

Object: any bare tube of 14.3 mm inner diameter between 600 and 800 mm long.
Procedure: 10 measurements. Between measurements remove the tube and the microphone completely and re-install both.

Success: for each of registers 1, 2, 3 the standard deviation of `f20` over the 10 measurements is at most 1.0 cent.

On failure: the rig is not usable. Fix mechanical seating and temperature logging, then repeat T2.3 in full. Do not proceed.

### T2.4 `[HW]` Reference objects and geometry

Make or reuse these objects. Measure every length with a steel rule or calipers to ±0.2 mm and every diameter with calipers to ±0.05 mm. Write each as an instrument YAML with `tolerance: {length: 0.2, diameter: 0.05}`.

| Id | Object |
|---|---|
| `A-bare-14` | 14.3 mm PPR tube, 3 lengths: 765, 625, 485 mm nominal (3 YAML files) |
| `A-bare-17` | 17.6 mm PPR tube, 3 lengths: 765, 625, 485 mm nominal (3 YAML files) |
| `A-one-hole` | 14.3 mm tube, 700 mm nominal, one 8 mm hole at 600 mm nominal |
| `A-ppr7` | the existing 7-hole PPR flute of `legacy/analyzer/ppr14.3-770.analyze.conf`, re-measured |

The owner has both tube sizes in stock.

Fingerings to measure: bare tubes `p0`; `A-one-hole` `p0, p1`; `A-ppr7` `p0..p7`. Three measurements per fingering.

### T2.5 Model test with zero fitted parameters

For every measured fingering compute M in passive mode at the measured `T`, `k = 3`, and compare with the median of the three measured frequencies. No parameter is fitted.

Success:

| Set | RMS | MAX |
|---|---|---|
| all bare tubes, registers 1 to 3 | ≤ 3.0 cents | ≤ 6.0 cents |
| `A-one-hole` and `A-ppr7`, all fingerings, registers 1 to 3 | ≤ 5.0 cents | ≤ 10.0 cents |

On failure, the following remedies are allowed, in this order, one at a time, each documented in `reports/phase2.md` with before and after numbers:

1. Re-measure the geometry of the worst object.
2. Replace the passive-mode `Le` by a published finite-wall-thickness open-end correction. Cite the paper and equation number. No coefficient may be fitted to the Rig A data.
3. Pass the measured humidity to OpenWInD if the installed version accepts it.

If the criteria still fail after remedy 3, stop and report. Do not add fitted terms.

### Gate G2

PASS when T2.3 and T2.5 succeed. `reports/phase2.md` lists every object, fingering, register, measured `f`, predicted `f`, and cents error.

## 9. Phase 3: Rig B, artificial blower

Purpose: define and realise the canonical embouchure, so that "the pitch of this flute" is a repeatable measured quantity.

### T3.0 Rig B bill of materials and staged purchase

Follow section 15 for the items of the T3.1 requirement table. Soft cap: 450 EUR for both stages together.

Purchases are made in two stages so that the motion hardware is bought only after the cheap part is shown to work:

- Stage 1: air source, plenum, pressure sensor, printed nozzle, microcontroller. The nozzle is held by a hand-adjusted clamp.
- Stage 1 check `[HW]`: on `A-bare-14` 765 mm, obtain one 6 s recording in register 1 with `f0_std_cents ≤ 5.0` (computed as in T3.2). If no clamp position and pressure achieves this, stop and report; do not buy stage 2.
- Stage 2: motion hardware for `d` and `cov`.

Success: `reports/bom_rigB.csv` satisfies the BOM rules of section 15, its total is at or below the cap, and the stage 1 check has passed before any stage 2 row is marked as bought.

### T3.1 `[HW]` Build Rig B

| Item | Requirement |
|---|---|
| Air source | at least 60 L/min at 2500 Pa, oil-free |
| Plenum | at least 2 L between source and nozzle |
| Air-source noise | with the nozzle running at 400 Pa and no tube installed, the level at the microphone from 100 Hz to 8 kHz is at least 20 dB below the level of the register-1 tone of `A-bare-14` 765 mm |
| Plenum pressure | sensor range 0 to 2500 Pa or wider, resolution ≤ 2 Pa, logged at ≥ 100 Hz |
| Pressure control | closed loop on plenum pressure, steady-state error ≤ 2 % of setpoint or 3 Pa, whichever is larger |
| Nozzle | 3D-printed, straight channel 20 mm long, exit slit 10.0 x 1.0 mm, corners unrounded |
| Jet-to-edge distance `d` | motorised (Prusa MK3 Z axis), range 2 to 12 mm, repeatability ±0.1 mm |
| Coverage `cov` | motorised (Prusa MK3 Y axis) flat plate carrying the nozzle, covering 0 to 70 % of the bore opening area, repeatability ±2 % |
| Jet angle `theta` | angle between jet axis and tube axis, manual, indexed at 20, 25, 30, 35, 40, 45 degrees, ±0.5° |
| Microphone | 500 ± 10 mm from the blowing end, 90° off the tube axis, 48 kHz, 24 bit |
| Temperature | as in Rig A, plus a second sensor in the plenum |
| Fingering | PVC tape, as in Rig A |

Deliverable: `rigB/BUILD.md` with the measured value of every requirement.

### T3.2 Control software

`rigB/control.py` exposes exactly: `set_pressure(pa)`, `set_pose(d_mm, cov_pct)`, `record(seconds) -> path`. Each recording is stored as WAV plus JSON in `data/rigB/<instrument>/<fingering>/` with keys `instrument, fingering, theta, d, cov, p_set, p_mean, p_std, T_room, T_plenum, RH, f0, f0_std_cents, hnr_db, harmonics_db`.

- `f0`: median of the frame-wise fundamental over the last 4 s of a 6 s recording, frames as in T1.3 step 1 and 2 but with the peak search restricted to ±30 % around the Rig A register frequency.
- `f0_std_cents`: standard deviation of the same frames.
- `hnr_db`: power in harmonics 1 to 8 (each ±2 % wide) divided by the remaining power from 100 Hz to 8 kHz, in dB.
- `harmonics_db`: level of harmonics 1 to 8 relative to harmonic 1.
- A recording is **valid** when `f0_std_cents ≤ 2.0` and `hnr_db ≥ 15`.

### T3.3 `[HW]` Map and canonical embouchure

Object: `A-bare-14`, 765 mm.
Procedure: full grid, `theta` in {20, 30, 40}°, `d` in {3, 5, 7, 9} mm, `cov` in {0, 20, 40, 60} %, `p_set` in {100, 150, 200, 300, 400, 600, 800, 1200} Pa. That is 384 recordings.

The **canonical embouchure** is the single `(theta, d, cov)` triple that has the largest number of valid recordings across the 8 pressures; ties are broken by the higher mean `hnr_db`. The **canonical pressure for register n** is the pressure with the highest `hnr_db` among valid recordings whose `f0` is within ±50 cents of the Rig A frequency of register n, at the canonical triple.

Success: the canonical triple has valid recordings in register 1 and in register 2.

On failure: repeat the grid with the nozzle slit changed to 10.0 x 0.7 mm. If that also fails, stop and report.

### T3.4 `[HW]` Repeatability

Procedure: at the canonical embouchure and canonical register-1 pressure, make 10 recordings. Between recordings drive `d` and `cov` to their range limits and back, and set the pressure to 0 and back.

Success: standard deviation of `f20(f0)` over the 10 recordings ≤ 3.0 cents.

### T3.5 `[HW]` Blown dataset

Record every object and fingering of T2.4 at the canonical embouchure, at the canonical pressures of registers 1 and 2, three recordings each. The canonical pressure is rescaled per fingering as `p = p_canonical * (f_rigA / f_rigA_reference)^2`, where the reference is the same register of `A-bare-14` 765 mm.

Success: at least 90 % of the (object, fingering, register) combinations have 3 valid recordings. The rest are listed in `reports/phase3.md`.

### Gate G3

PASS when T3.3, T3.4 and T3.5 succeed.

## 10. Phase 4: excitation model

Purpose: predict the blown pitch at the canonical embouchure from geometry alone.

### T4.1 Fit

Model: M in blown mode with `Le = a0 * (c0 + c1 * ka)`, where `ka = 2 * pi * f * a0 / c` evaluated at the passive-mode prediction of the same register, and `c` is the speed of sound at the measured `T`. The fitted parameters are `c0` and `c1` only, shared by all instruments.

Training set: all bare tubes and `A-one-hole` from T3.5. Fit by least squares on cents error.

### T4.2 Held-out test

Test set: `A-ppr7`, all 8 fingerings, registers 1 and 2, from T3.5. It must not be used in T4.1 in any way.

Success: RMS ≤ 5.0 cents and MAX ≤ 12.0 cents on the test set.

On failure, exactly one extension is allowed: add a term `c2 * (p / 1000 Pa)` to the bracket, refit on the training set, re-test once. If it still fails, stop and report the residuals per fingering.

### Gate G4

PASS when T4.2 succeeds. `reports/phase4.md` states `c0`, `c1` (and `c2` if used) with their standard errors and the residual table.

## 11. Phase 5: instruments known only from measurements

### T5.1 Prediction pipeline

Write `python -m flutelab.predict <instrument.yaml>` that outputs, for every fingering and registers 1 and 2:

- predicted blown `f20` at the canonical embouchure (M in blown mode with the Phase 4 coefficients, `T = 20`);
- the interval in cents above fingering `p0`, register 1;
- a 95 % interval for both, from 500 Monte-Carlo draws in which every length and diameter is perturbed by a normal distribution whose standard deviation is the YAML `tolerance`, and `c0`, `c1` by their standard errors.

### T5.2 `[HW]` Blind test

Procedure:

1. A person measures the cherry kaval 2001C with calipers and rule only, including the bore diameter at both ends and at every joint, and writes `instruments/blind-2001C.yaml`. No sound is made with the instrument during this step.
2. Run T5.1 and commit the output file before step 3.
3. Record the instrument on Rig B as in T3.5.

Success: over all fingerings and registers 1 and 2, the predicted intervals above `p0` have RMS ≤ 6.0 cents against the measured intervals, and at least 90 % of measured values fall inside the predicted 95 % intervals.

### Gate G5

PASS when T5.2 succeeds. After G5 the pipeline may be applied to museum or published measurements; each such result must be reported with its 95 % intervals and the sentence "pitch for the canonical machine embouchure, not for a historical player".

## 12. Phase 6: inverse design

The target is chromatic: 12 notes per octave (owner decision).

### T6.1 Optimiser

Design variables: tube length 250 to 800 mm; one cylindrical bore diameter 10 to 20 mm; wall 2 to 5 mm; N holes, 6 ≤ N ≤ 8; each hole diameter 4.0 to 10.0 mm; each hole position free.
Hard constraints, stored in `design/constraints.yaml` and taken from the owner's Turkish kaval as the reference for an average hand:

- Lower hand: at most 4 front holes. Upper hand: at most 3 front holes plus at most 1 thumb hole on the back. So 6 ≤ N ≤ 8 means 3 or 4 lower, 3 upper, 0 or 1 thumb.
- Centre distance between adjacent front holes of the same hand: 20.0 to 36.0 mm (the kaval has 30.0 to 34.5 mm).
- Centre distance between the outermost front holes of one hand: at most 100.0 mm for 4 holes and 68.0 mm for 3 holes (the kaval has 97.5 and 64.0 mm).
- Centre distance between the two hands' nearest front holes: at least 25.0 mm.
- Thumb hole: 20.0 to 60.0 mm closer to the blowing end than the upper hand's top front hole (the kaval has 44.5 mm).
- Centre distance between any two holes: at least the larger diameter plus 4.0 mm.
- No permanently open vent holes.
Fingerings: any open/closed pattern is allowed for any note (cross-fingerings included); each target note uses the pattern with the smallest error.
Target notes: the 12 equal-tempered semitones of one octave starting at the note of fingering "all closed", in register 1, and the same 12 in register 2 using the same fingering patterns.
Objective to minimise: the maximum absolute cents deviation over the 24 targets, predicted by `flutelab.predict` at `T = 20`.
Method: differential evolution (`scipy.optimize.differential_evolution`), population 40, 300 generations, 10 independent seeds per value of N.

Deliverable: `reports/phase6_designs.md` listing the best design per N with its fingering chart and the 24 deviations.

Success: at least one design with objective ≤ 10.0 cents.

If no design reaches 10.0 cents, the deliverable is still written and Phase 6 ends with the result "no solution in this design space". That is a valid outcome; do not widen the design space without the owner.

### T6.2 `[HW]` Build and verify

Build the best design from T6.1 in PPR or by 3D printing, re-measure its geometry as in T2.4, measure on Rig A and Rig B.

Success: Rig A within the T2.5 thresholds for holed tubes, and every one of the 24 target notes within ±15.0 cents of equal temperament on Rig B at the canonical embouchure and 20 °C normalisation.

## 13. Owner decisions (2025-12-15), all folded into the tasks above

| Topic | Decision | Where it is used |
|---|---|---|
| Scale of the new design | chromatic, 12 notes per octave | T6.1 targets |
| Meaning of `Position k` in scale CSVs | fingering `pk`: holes `h1..hk` open, holes numbered from the foot as in the `.conf` files | T1.1 |
| Tube stock | 14.3 mm and 17.6 mm PPR both available | T2.4 |
| Hand size | average hand; the Turkish kaval's own hole spacing is the ergonomic reference; one thumb hole allowed (the plan's reading of "average hand", the kaval has one) | T6.1 constraints |
| Budget | no fixed ceiling, but cost is controlled by the BOM tasks and soft caps | section 15, R11 |
| Repository | continue `buha/kaval` with WAVs stripped from history; new repository `flautomata` only as the fallback | T0.1 |

There are no open questions.

## 14. Order of work and who can do it

| Phase | Needs hardware | Can a model do it alone |
|---|---|---|
| 0, 1 | no | yes, except T0.1 step 10 (owner) |
| 2 | Rig A | software and T2.0 yes; T2.1, T2.3, T2.4 need a person |
| 3 | Rig B | software and T3.0 BOM yes; stage 1 check, T3.1, T3.3 to T3.5 need a person |
| 4 | no (uses Phase 3 data) | yes |
| 5 | Rig B for T5.2 | T5.1 yes |
| 6 | Rig A and B for T6.2 | T6.1 yes |

## 15. Procurement: cost control, strategies and search terms

No part has been selected or priced. The part names below are search starting points only; none has been checked against the requirement tables. A part is acceptable only if its datasheet meets the requirement row.

### Calibration instead of expensive accuracy

Buy sensors whose error is stable and calibrate them against a physical reference; do not pay for a high absolute accuracy that is not needed.

- **Pressure:** MPXV7002DP analog sensor (0-2 kPa, about 12 EUR, error up to 2.5 % FS). Calibrate 10 points against a water U-tube manometer made from clear PPR tube and a 500 mm ruler with a caliper reading the menisci (1 Pa = 0.102 mm of water; 2500 Pa = 255 mm). Store the fitted correction in `rigB/calibration/pressure.json`. Check with a second calibration a month later; if the two differ by more than 2 % FS, replace the sensor. Do not buy the 55 EUR Sensirion or TE parts unless the cheap sensor fails calibration.
- **Temperature:** SHT45 (about 12 EUR, +-0.1 C, +-1 %RH) instead of calibrated thermometers. One sensor can be checked at 0.0 C in an ice-water slurry.
- **Frequency:** the audio interface's own crystal (typically 50 ppm, 0.09 cents) is far below the 1 cent target; no calibration needed. Microphone and speaker response do not affect resonance frequencies, only the peak shape, so cheap electret capsules are acceptable; only levels (hnr_db) care about the microphone, and those are compared between recordings of the same microphone.
- **Nozzle and geometry:** the Prusa MK3 dimensions (0.05 mm steps) and printed gauge blocks set `d`; verify `d` once with a caliper and record the offset per carrier.

### BOM rules (apply to T2.0 and T3.0)

- File `reports/bom_rigA.csv` or `reports/bom_rigB.csv` with columns `item,requirement,candidate,source_url,price_eur,datasheet_value,meets_requirement,already_owned,stage,chosen,bought`.
- `item` and `requirement` are copied from the rig's requirement table; every table row appears.
- First ask the owner which items he already owns (audio interface, microphones, microcontroller boards, power supplies, 3D printer, CNC). An owned part that meets the requirement is chosen at price 0.
- For every item not owned, list at least 3 candidates from at least 2 different sellers, found with `ketch search`.
- `chosen = yes` for exactly one candidate per item: the cheapest with `meets_requirement = yes`, shipping included.
- The total is the sum of `price_eur` over chosen rows. If it exceeds the rig's soft cap, stop and send the owner the BOM with the three most expensive rows highlighted.

### Strategies, in the order to try them

1. **Use the owner's Prusa MK3 as the motion platform (primary, 0 EUR).** Print a nozzle carrier that mounts on the toolhead in place of the fan shroud and a tube cradle that clamps to the bed. G-code moves the nozzle along Z for `d` (2 to 12 mm) and the tube along Y for `cov`; the nozzle is never heated and the extruder is not used. Drive it with `prusa_connect`/serial G-code. Accept it only if the measured repeatability meets the T3.1 rows. Fallback: a used 3018-class CNC (about 120 EUR) or another retired printer, same principle.
2. **Set pressure by blower speed, not by a valve.** A brushless centrifugal blower of the kind used in CPAP machines is driven by PWM; the control loop acts on speed using the plenum sensor. This removes the regulator and the proportional valve from the BOM.
3. **Alternative air source:** a linear diaphragm pump (pond or aquarium aeration) with a manual bleed valve and the same sensor loop on a small servo-driven bleed. Use only if strategy 2 cannot reach the noise row.
4. **Do not buy** a mass flow controller, a workshop compressor, or laboratory translation stages. If the requirements seem to need one of these, stop and ask the owner.
5. **Noise:** put the air source in a closed box at least 3 m of hose away from the nozzle; the plenum is the muffler. Add a second plenum before buying a quieter source.
6. **Controller:** use a microcontroller board the owner already has. Buy none.
7. **Printed parts:** nozzle, clamps, coverage plate and tube supports are 3D-printed. Buy none.
8. **Used market first** for the audio interface, the motion platform and the air pump; new only for sensors and microphone capsules.

### Search terms (use verbatim, then add the country or shop name)

| Item | Search terms |
|---|---|
| Air source, strategy 2 | `WS7040 24V brushless blower`; `CPAP blower brushless centrifugal 24V kPa`; `high pressure radial blower brushless 12V PWM kPa` |
| Air source, strategy 3 | `linear diaphragm air pump 60 L/min`; `pond air pump 60 l/min 0.03 MPa`; `Secoh JDK-60`; `Hailea ACO-318` |
| Plenum pressure sensor | `differential pressure sensor 2.5 kPa I2C`; `10 inH2O pressure sensor I2C breakout`; `MS4525DO 1 psi differential`; `Honeywell ABP differential 10 inH2O`; `All Sensors DLHR 10 inH2O` |
| Motion platform | `CNC 3018 used`; `3018 pro GRBL`; `Ender 3 used defect hotend`; `NEMA 11 linear stage 50 mm lead screw` |
| Audio interface | `USB audio interface 2 in 2 out 24 bit used`; `Behringer UMC202HD`; `Focusrite Scarlett 2i2 used` |
| Internal microphone | `electret capsule 4 mm omnidirectional`; `lavalier microphone 3 mm capsule`; `Knowles FG-23329`; `analog MEMS microphone flex PCB` |
| Electret supply | `XLR to 3.5 mm plug-in power adapter phantom` |
| Thermometer and hygrometer | `SHT45 breakout`; `SHT85`; `TMP117 breakout` |
| Loudspeaker | `full range speaker 3 inch 4 ohm`; `2 x 3 W class D amplifier board` |

Seller types to query for each term: a local used marketplace (OLX), a general marketplace (eBay, AliExpress), and one electronics distributor (TME, Mouser or DigiKey).
