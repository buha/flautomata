# Phase 1 report (2025-12-15)

## T1.1 conversion

`data/legacy/points.csv`: 310 rows. D1 18, D2 18, D3 33, D4a 127, D4b 114.
`instruments/`: 8 YAML files generated from `legacy/analyzer/*.conf`, all load.

## T1.2 baseline (model M, only T fitted)

| Dataset | Le (mm) | T_fit (C) | RMS (cents) | MAX (cents) | n |
|---|---|---|---|---|---|
| D1 tapped bare 14.3 | 4.39 | 19.68 | 4.89 | 10.16 | 18 |
| D2 blown bare 14.3 | 25.0 | 12.26 | 13.02 | 27.92 | 18 |
| D3 kaval | 30.0 | 5.09 | 20.69 | 54.96 | 33 |
| D3 kaval | 50.0 | 25.32 | 23.82 | 62.03 | 33 |

All within the T1.2 tolerances. Legacy model for comparison (`eval/baseline_eval.py`):
RMS 35.8 / 32.0 / 41.7 cents, MAX 79.9.

## T1.3 WAV segments

`data/legacy/wav_segments.csv`: 183 stable segments over 13 files; no file lacks pitch.
Segments per file: 425 12, 485 12, 555 20, 625 18, 695 11, 765 19, 765-extra 8 (14.3 mm);
425 11, 485 14, 555 11, 625 17, 695 17, 765 13 (17.6 mm). No interpretation made.

Discrepancy recorded, not corrected: file name `ppr14.3-425.wav` vs CSV length 415 mm.

## Notes

- Temperature and embouchure length stay degenerate on legacy data (T1.2): 25 mm of Le moves T by 20 C at nearly constant RMS.
- Plan change made during execution: Rig A peak fit uses a complex linear background instead of a complex constant (needed for <=0.02 Hz on overlapping modes, test_peaks). Thresholds unchanged.
