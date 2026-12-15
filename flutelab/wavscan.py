import csv
from pathlib import Path
import numpy as np
import soundfile as sf

WIN = 65536
HOP = 8192
FMIN, FMAX = 150.0, 1500.0
TOL_CENTS = 5.0
MIN_FRAMES = 4
MIN_DB = 20.0


def frame_peaks(x, sr):
    n = (len(x) - WIN) // HOP + 1
    if n < 1:
        return np.array([]), np.array([]), np.array([])
    win = np.hanning(WIN)
    freqs = np.fft.rfftfreq(WIN, 1.0 / sr)
    band = (freqs >= FMIN) & (freqs <= FMAX)
    idx = np.nonzero(band)[0]
    peak_f, t, ratio = [], [], []
    for i in range(n):
        seg = x[i * HOP:i * HOP + WIN] * win
        mag = np.abs(np.fft.rfft(seg))
        med = np.median(mag[idx])
        k = idx[np.argmax(mag[idx])]
        if k <= 0 or k >= len(mag) - 1:
            continue
        a, b, c = np.log(mag[k - 1] + 1e-30), np.log(mag[k] + 1e-30), np.log(mag[k + 1] + 1e-30)
        p = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
        peak_f.append((k + p) * sr / WIN)
        t.append((i * HOP + WIN / 2) / sr)
        ratio.append(20 * np.log10(mag[k] / (med + 1e-30)))
    return np.array(peak_f), np.array(t), np.array(ratio)


def segments(path):
    x, sr = sf.read(path, always_2d=True)
    x = x.mean(axis=1)
    f, t, db = frame_peaks(x, sr)
    out = []
    run = []

    def flush():
        if len(run) >= MIN_FRAMES:
            med = float(np.median([f[i] for i in run]))
            cs = [1200 * np.log2(f[i] / med) for i in run]
            if max(abs(v) for v in cs) <= TOL_CENTS and all(db[i] >= MIN_DB for i in run):
                out.append((t[run[0]], t[run[-1]], med, float(np.std(cs)), float(np.mean([db[i] for i in run]))))

    for i in range(len(f)):
        if run and (db[i] < MIN_DB or abs(1200 * np.log2(f[i] / np.median([f[j] for j in run]))) > TOL_CENTS):
            flush()
            run = []
        if db[i] >= MIN_DB:
            run.append(i)
    flush()
    return out


def main():
    wavs = sorted(Path("data/legacy/wav").glob("*.wav"))
    rows, none = [], []
    for w in wavs:
        segs = segments(w)
        if not segs:
            none.append(w.name)
        for s in segs:
            rows.append([w.name, round(s[0], 3), round(s[1], 3), round(s[2], 3), round(s[3], 3), round(s[4], 2)])
    with open("data/legacy/wav_segments.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["file", "t_start_s", "t_end_s", "f_median_hz", "f_std_cents", "peak_db_over_median"])
        wr.writerows(rows)
    Path("data/legacy/wav_no_pitch.txt").write_text("\n".join(none) + ("\n" if none else ""))
    print(len(rows), "segments;", len(none), "files without pitch")


if __name__ == "__main__":
    main()
