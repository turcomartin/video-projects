"""Measure a soundtrack (a .wav or the audio of a video) against delivery targets and the cues.

  python3 analyze_audio.py public/music.wav --hits 10 --cues 0.3,5,15,17.5 --png critique/audio.png
  python3 analyze_audio.py out/reel.mp4 --cues ... --json critique/audio.json
  python3 analyze_audio.py public/music.wav --stems sound/stems     # balance of the stems

--hits: strong sync points (an impact on a cut). Checked: an onset within 1 frame, a
         loudness rise of 3 dB or more against the 0.5 s before, and "Hit on phone": through a
         300 Hz high-pass (a phone speaker) the hit is 3 dB or more over the loudest part of the
         build (1.5 s before the breath), a WARN. A hit made of sub and bass passes the first
         check and disappears on a phone.
--cues:  soft marks (a whoosh, a swell, a cut with no hit). Drawn and measured, not failed.
Prints a table with PASS / FAIL / INFO. The PNG (spectrogram, loudness curve, cues, onsets)
is for the sound-designer critic, who cannot listen: it reads the picture and the numbers.
"""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy import signal

BANDS = [("sub", 20, 60), ("bass", 60, 250), ("low-mid", 250, 2000), ("presence", 2000, 6000), ("air", 6000, 20000)]


def load(path):
    if path.lower().endswith((".mp4", ".mov", ".webm", ".mkv", ".m4a", ".mp3", ".aac")):
        d = tempfile.mkdtemp(); w = os.path.join(d, "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "2", "-ar", "48000", w], check=True)
        path = w
    x, sr = sf.read(path, dtype="float64", always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    return x[:, :2], sr


def db(v):
    return 20 * np.log10(max(v, 1e-12))


def short_term(x, sr, win=0.4, hop=0.1):
    """Momentary loudness (LUFS, 400 ms windows) every 100 ms."""
    m = pyln.Meter(sr, block_size=win)
    n, h = int(win * sr), int(hop * sr)
    out = []
    for i in range(0, max(1, len(x) - n), h):
        seg = x[i:i + n]
        try:
            v = m.integrated_loudness(seg)
        except Exception:
            v = -70.0
        out.append(max(v, -70.0) if np.isfinite(v) else -70.0)
    return np.arange(len(out)) * hop + win / 2, np.array(out)


def analyze(x, sr, cues, hits, fps):
    r = {}
    meter = pyln.Meter(sr)
    mono = x.mean(1)
    r["duration_s"] = round(len(x) / sr, 3)
    r["lufs_integrated"] = round(meter.integrated_loudness(x), 2)
    up = signal.resample_poly(x, 4, 1, axis=0)
    r["true_peak_dbtp"] = round(db(np.abs(up).max()), 2)
    r["sample_peak_dbfs"] = round(db(np.abs(x).max()), 2)
    r["clipped_samples"] = int((np.abs(x) >= 0.999).sum())
    r["dc_offset"] = round(float(np.abs(x.mean(0)).max()), 5)

    t_st, st = short_term(x, sr)
    act = st[st > -60]
    r["lufs_momentary_max"] = round(float(st.max()), 2)
    r["loudness_range_lu"] = round(float(np.percentile(act, 95) - np.percentile(act, 10)), 2) if len(act) > 3 else 0.0

    L, R = x[:, 0], x[:, 1]
    r["stereo_correlation"] = round(float(np.corrcoef(L, R)[0, 1]) if L.std() > 0 and R.std() > 0 else 1.0, 3)
    mono2 = np.stack([mono, mono], 1)
    r["mono_loudness_drop_db"] = round(r["lufs_integrated"] - meter.integrated_loudness(mono2), 2)

    f, pxx = signal.welch(mono, sr, nperseg=8192)
    tot = pxx[(f >= 20) & (f <= 20000)].sum() + 1e-20
    r["band_energy_pct"] = {name: float(round(100 * pxx[(f >= lo) & (f < hi)].sum() / tot, 1)) for name, lo, hi in BANDS}

    # Phone speaker: almost nothing under ~250 Hz. Music that lives in the sub disappears.
    sos = signal.butter(4, 250, "highpass", fs=sr, output="sos")
    phone = signal.sosfilt(sos, x, axis=0)
    r["phone_loudness_drop_db"] = round(r["lufs_integrated"] - meter.integrated_loudness(phone), 2)
    # Hit on a phone: 300 Hz high-pass, hit max against the loudest 400 ms of the build
    sos3 = signal.butter(4, 300, "highpass", fs=sr, output="sos")
    t_ph, st_ph = short_term(signal.sosfilt(sos3, x, axis=0), sr)

    # First sound and silences
    rms_t, rms = short_term(x, sr, 0.1, 0.05)
    loud = rms > -50
    r["first_sound_s"] = round(float(rms_t[np.argmax(loud)]) if loud.any() else -1, 2)
    gaps, s0 = [], None
    for tt, l in zip(rms_t, loud):
        if not l and s0 is None:
            s0 = tt
        if l and s0 is not None:
            if tt - s0 >= 0.3:
                gaps.append([round(s0, 2), round(tt, 2)])
            s0 = None
    r["silences_over_0.3s"] = gaps
    r["tail_lufs_last_0.5s"] = round(float(st[t_st > r["duration_s"] - 0.5].mean()) if (t_st > r["duration_s"] - 0.5).any() else -70, 1)

    # Onsets and tempo (librosa is slow to import: only here)
    import librosa
    y = mono.astype(np.float32)
    oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=512)
    on = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=512, units="time", backtrack=False)
    strength = np.interp(on, librosa.times_like(oenv, sr=sr, hop_length=512), oenv) if len(on) else np.array([])
    tempo = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=512)[0]
    r["tempo_bpm"] = round(float(np.atleast_1d(tempo)[0]), 1)
    strong = on[strength >= np.percentile(strength, 75)] if len(on) > 4 else on
    r["strong_onsets_s"] = [round(float(v), 3) for v in strong]

    frame_ms = 1000 / fps
    cue_rows = []
    for c, kind in sorted([(c, "hit") for c in hits] + [(c, "soft") for c in cues]):
        near = on[np.argmin(np.abs(on - c))] if len(on) else None
        off = (near - c) * 1000 if near is not None else None
        # 400 ms windows: "before" ends 50 ms before the cue, "after" starts at the cue
        before = st[(t_st >= c - 0.85) & (t_st <= c - 0.25)]
        after = st[(t_st >= c + 0.2) & (t_st <= c + 0.7)]
        rise = (after.max() - before.mean()) if len(before) and len(after) else 0.0
        build_ph = st_ph[(t_ph >= c - 2.0) & (t_ph <= c - 0.5)]
        hit_ph = st_ph[(t_ph >= c) & (t_ph <= c + 0.7)]
        phone_rise = (hit_ph.max() - build_ph.max()) if len(build_ph) and len(hit_ph) else 0.0
        cue_rows.append(dict(cue_s=c, kind=kind, nearest_onset_s=None if near is None else round(float(near), 3),
                             offset_ms=None if off is None else round(float(off), 1),
                             offset_frames=None if off is None else round(float(off / frame_ms), 2),
                             loudness_rise_db=round(float(rise), 1), phone_rise_db=round(float(phone_rise), 1),
                             hole_s=hole_before(mono, sr, c)))
    r["cues"] = cue_rows
    return r, (t_st, st, on)


def hole_before(mono, sr, c, win=0.02, depth_db=18.0):
    """Longest run (s) in the 0.5 s before a cue that sits depth_db or more under the level of the
    1 s before that. A short dip is a breath; a long hole (0.3 s at -30 dB) can sound abrupt."""
    def lvl(t0, t1):
        a = mono[max(0, int(t0 * sr)):max(0, int(t1 * sr))]
        n = int(win * sr)
        if len(a) < n: return np.array([])
        a = a[:len(a) // n * n].reshape(-1, n)
        return 20 * np.log10(np.sqrt((a ** 2).mean(1)) + 1e-9)
    ref = lvl(c - 1.5, c - 0.5)
    pre = lvl(c - 0.5, c)
    if not len(ref) or not len(pre): return 0.0
    low = pre < (10 * np.log10(np.mean(10 ** (ref / 10))) - depth_db)
    best = run = 0
    for v in low:
        run = run + 1 if v else 0; best = max(best, run)
    return round(best * win, 2)


def verdicts(r, target, tp_max):
    v = []
    def add(name, ok, val, want, info=False, warn=False):
        v.append((name, "INFO" if info else ("PASS" if ok else ("WARN" if warn else "FAIL")), val, want))
    add("Integrated loudness", abs(r["lufs_integrated"] - target) <= 1.0, f'{r["lufs_integrated"]} LUFS', f"{target} +/-1")
    add("True peak", r["true_peak_dbtp"] <= tp_max, f'{r["true_peak_dbtp"]} dBTP', f"<= {tp_max}")
    add("Clipped samples", r["clipped_samples"] == 0, r["clipped_samples"], "0")
    add("DC offset", r["dc_offset"] < 0.005, r["dc_offset"], "< 0.005")
    add("Loudness range", 3 <= r["loudness_range_lu"] <= 15, f'{r["loudness_range_lu"]} LU', "3-15 (has dynamics, not a wall)")
    add("Stereo correlation", r["stereo_correlation"] > 0.2, r["stereo_correlation"], "> 0.2 (mono safe)")
    add("Mono loudness drop", r["mono_loudness_drop_db"] < 3, f'{r["mono_loudness_drop_db"]} dB', "< 3")
    add("Phone loudness drop", r["phone_loudness_drop_db"] < 6, f'{r["phone_loudness_drop_db"]} dB', "< 6 (audible on a phone)")
    be = r["band_energy_pct"]
    add("Low end share (sub+bass)", be["sub"] + be["bass"] <= 70, f'{round(be["sub"] + be["bass"], 1)} %', "<= 70 %")
    add("Presence + air share", be["presence"] + be["air"] >= 2, f'{round(be["presence"] + be["air"], 1)} %', ">= 2 % (not muffled)")
    add("First sound", 0 <= r["first_sound_s"] <= 0.5, f'{r["first_sound_s"]} s', "<= 0.5 s (feeds are scrolled)")
    add("Silences > 0.3 s", True, r["silences_over_0.3s"] or "none", "only where planned", info=True)
    add("Tempo", True, r["tempo_bpm"], "matches BPM in the score", info=True)
    for c in r["cues"]:
        val = f'onset {c["offset_ms"]} ms ({c["offset_frames"]} fr), rise {c["loudness_rise_db"]} dB'
        if c["kind"] == "hit":
            ok = c["offset_frames"] is not None and abs(c["offset_frames"]) <= 1.0 and c["loudness_rise_db"] >= 3
            add(f'Hit {c["cue_s"]} s', ok, val, "onset <= 1 frame, rise >= 3 dB")
            add(f'Hit on phone {c["cue_s"]} s', c["phone_rise_db"] >= 3,
                f'{c["phone_rise_db"]} dB over the build (300 Hz high-pass)', ">= 3 dB (bigger than the build on a phone: listen if WARN)", warn=True)
            add(f'Hole before {c["cue_s"]} s', c["hole_s"] < 0.15, f'{c["hole_s"]} s at -18 dB or lower',
                "< 0.15 s (a dip, not a hole: listen if WARN)", warn=True)
        else:
            add(f'Cue {c["cue_s"]} s', True, val, "soft mark: listen in context", info=True)
    return v


def plot(x, sr, extra, cues, hits, path, title):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t_st, st, on = extra
    mono = x.mean(1)
    fig, ax = plt.subplots(3, 1, figsize=(14, 9), sharex=True, gridspec_kw=dict(height_ratios=[3, 1.4, 1]))
    f, tt, S = signal.spectrogram(mono, sr, nperseg=2048, noverlap=1536)
    S = 10 * np.log10(S + 1e-12)
    ax[0].pcolormesh(tt, f, S, shading="auto", cmap="magma", vmin=S.max() - 90, vmax=S.max())
    ax[0].set_yscale("symlog", linthresh=200); ax[0].set_ylim(20, sr / 2); ax[0].set_ylabel("Hz")
    ax[0].set_title(title)
    ax[1].plot(t_st, st, lw=1.2, color="k"); ax[1].set_ylabel("LUFS (400 ms)"); ax[1].set_ylim(-50, 0)
    ax[1].axhline(-14, color="g", ls=":", lw=1)
    ax[2].plot(np.arange(len(mono)) / sr, mono, lw=0.3, color="steelblue"); ax[2].set_ylim(-1, 1); ax[2].set_ylabel("wave")
    for a in ax:
        for c in hits:
            a.axvline(c, color="red", lw=1.6, alpha=0.9)
        for c in cues:
            a.axvline(c, color="deepskyblue", lw=1.2, ls="--", alpha=0.9)
    for o in on:
        ax[2].axvline(o, color="orange", lw=0.5, alpha=0.6)
    ax[2].set_xlabel("seconds (red = hits, blue dashed = soft cues, orange = detected onsets)")
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--hits", default="", help="comma list of strong sync points in seconds")
    ap.add_argument("--cues", default="", help="comma list of soft marks (cuts, whooshes) in seconds")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.0)
    ap.add_argument("--png")
    ap.add_argument("--json")
    ap.add_argument("--stems", help="folder of stem wavs: prints the level of each")
    a = ap.parse_args()
    cues = [float(c) for c in a.cues.split(",") if c.strip()]
    hits = [float(c) for c in a.hits.split(",") if c.strip()]
    x, sr = load(a.audio)
    r, extra = analyze(x, sr, cues, hits, a.fps)
    v = verdicts(r, a.lufs, a.tp)
    w = max(len(n) for n, *_ in v)
    print(f"# {a.audio}  ({r['duration_s']} s, {sr} Hz)")
    for name, res, val, want in v:
        print(f"{name:<{w}}  {res:<4}  {val}   [target {want}]")
    print("Band energy %:", r["band_energy_pct"])
    if a.stems:
        meter = pyln.Meter(sr)
        print("Stems: RMS over the whole length (compare the balance), loudest 400 ms, peak:")
        for fn in sorted(os.listdir(a.stems)):
            if fn.endswith(".wav"):
                s, ssr = sf.read(os.path.join(a.stems, fn), dtype="float64", always_2d=True)
                rms = db(np.sqrt((s ** 2).mean()))
                mx = short_term(s, ssr)[1].max()
                print(f"  {fn:<20} {rms:7.1f} dBFS RMS  {mx:6.1f} LUFS max  {db(np.abs(s).max()):6.1f} dBFS peak")
    fails = sum(1 for _, res, *_ in v if res == "FAIL")
    r["fails"] = fails
    if a.png:
        plot(x, sr, extra, cues, hits, a.png, os.path.basename(a.audio))
        print("png:", a.png)
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(dict(metrics=r, checks=[dict(check=n, result=s, value=str(val), target=t) for n, s, val, t in v]), fh, indent=1)
    print(f"{fails} FAIL")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
