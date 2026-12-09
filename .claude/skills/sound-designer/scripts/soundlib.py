"""Sound design library: score as code -> MIDI -> FluidSynth stems, synthesized SFX,
mix with pedalboard, master to a loudness target.

Import it from a project script:
    import sys; sys.path.insert(0, ".claude/skills/sound-designer/scripts")  # path from the repo root
    from soundlib import *

All times are in seconds. Stems are float32 stereo arrays of shape (N, 2) at SR.
"""
import os, subprocess, tempfile
import numpy as np
import soundfile as sf
import mido
import pyloudnorm as pyln
from scipy import signal
from pedalboard import (Pedalboard, Compressor, Reverb, HighpassFilter, LowpassFilter,
                        LowShelfFilter, HighShelfFilter, PeakFilter, Limiter, Gain)

SR = 48000
SF2 = os.environ.get("SF2", "/usr/share/sounds/sf2/FluidR3_GM.sf2")

# General MIDI programs that sound good in FluidR3_GM (0-based)
GM = dict(piano=0, epiano=4, celesta=8, glock=9, vibes=11, marimba=12, harp=46,
          strings=48, slow_strings=49, synth_strings=50, choir=52, voice=53,
          violin=40, viola=41, cello=42, contrabass=43, pizz=45, timpani=47,
          trumpet=56, trombone=57, french_horn=60, brass=61, flute=73, pan_flute=75,
          warm_pad=89, poly_pad=90, halo_pad=94, sweep_pad=95, fingered_bass=33,
          synth_bass=38, square_lead=80, saw_lead=81)
# General MIDI drum keys (channel 10)
DRUM = dict(kick=36, rim=37, snare=38, clap=39, closed_hat=42, open_hat=46, low_tom=45,
            mid_tom=47, high_tom=50, crash=49, ride=51, china=52, splash=55, crash2=57,
            tambourine=54, shaker=70, cabasa=69, triangle=81)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def note(name):
    """'C4' -> 60, 'F#3' -> 54, 'Bb2' -> 46"""
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    n = names[name[0].upper()]
    rest = name[1:]
    while rest and rest[0] in "#b":
        n += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    return 12 * (int(rest) + 1) + n


def chord(root, kind="min", inv=0):
    """Chord as MIDI numbers. kind: maj, min, sus2, sus4, maj7, min7, add9, min9, power"""
    iv = dict(maj=[0, 4, 7], min=[0, 3, 7], sus2=[0, 2, 7], sus4=[0, 5, 7], maj7=[0, 4, 7, 11],
              min7=[0, 3, 7, 10], add9=[0, 4, 7, 14], min9=[0, 3, 7, 10, 14], power=[0, 7, 12])[kind]
    r = note(root) if isinstance(root, str) else root
    ns = [r + i for i in iv]
    for _ in range(inv):
        ns = ns[1:] + [ns[0] + 12]
    return ns


class Track:
    """One instrument = one stem. Add notes in seconds; render with FluidSynth."""

    def __init__(self, name, program=0, drums=False):
        self.name, self.program, self.drums = name, program, drums
        self.notes = []  # (start, dur, pitch, vel)
        self.ccs = []    # (time, cc, value)

    def add(self, start, dur, pitch, vel=90):
        for p in (pitch if isinstance(pitch, (list, tuple)) else [pitch]):
            self.notes.append((float(start), float(dur), int(p), int(np.clip(vel, 1, 127))))
        return self

    def hit(self, start, key, vel=100):
        """Drum hit; key is a DRUM name or a MIDI number."""
        return self.add(start, 0.25, DRUM.get(key, key), vel)

    def swell(self, start, end, v0=30, v1=127, cc=11, steps=40):
        """Expression ramp (CC11) for strings, brass, pads: a crescendo or a fade."""
        for i in range(steps + 1):
            self.ccs.append((start + (end - start) * i / steps, cc, int(v0 + (v1 - v0) * i / steps)))
        return self

    def render(self, dur, gain=0.5):
        """Render this track alone through FluidSynth. Returns (N, 2) float32."""
        mid = mido.MidiFile(ticks_per_beat=960)
        tr = mido.MidiTrack(); mid.tracks.append(tr)
        tempo = 500000  # 120 BPM: 1 beat = 0.5 s, so 1 s = 1920 ticks
        tr.append(mido.MetaMessage("set_tempo", tempo=tempo))
        ch = 9 if self.drums else 0
        ev = []
        if not self.drums:
            ev.append((0.0, 0, mido.Message("program_change", program=self.program, channel=ch)))
        ev.append((0.0, 1, mido.Message("control_change", control=11, value=127, channel=ch)))
        for t, c, v in self.ccs:
            ev.append((t, 2, mido.Message("control_change", control=c, value=v, channel=ch)))
        for s, d, p, v in self.notes:
            ev.append((s, 3, mido.Message("note_on", note=p, velocity=v, channel=ch)))
            ev.append((s + d, 1, mido.Message("note_off", note=p, velocity=0, channel=ch)))
        ev.sort(key=lambda e: (e[0], e[1]))
        tick_s = 1920.0
        last = 0
        for t, _, m in ev:
            tk = int(round(t * tick_s))
            tr.append(m.copy(time=max(0, tk - last))); last = max(last, tk)
        with tempfile.TemporaryDirectory() as d:
            mp, wp = os.path.join(d, "a.mid"), os.path.join(d, "a.wav")
            mid.save(mp)
            # -R 0 -C 0: no built-in reverb or chorus. We add them in the mix.
            subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", str(gain),
                            "-r", str(SR), "-F", wp, SF2, mp], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            x, sr = sf.read(wp, dtype="float32", always_2d=True)
        assert sr == SR, sr
        return fit(x, dur)


def fit(x, dur):
    n = int(round(dur * SR))
    x = np.asarray(x, np.float32)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    out = np.zeros((n, 2), np.float32)
    out[: min(n, len(x))] = x[:n]
    return out


# ---------- SFX synthesis (numpy + scipy) ----------
_rng = np.random.default_rng(11)


def _t(n):
    return np.arange(n) / SR


def _sweep_filter(x, f0, f1, kind="bandpass", q=1.5, block=512):
    """Filter with a center frequency that moves from f0 to f1 (log). Block-wise biquads."""
    y = np.zeros_like(x); zi = None
    nb = int(np.ceil(len(x) / block))
    for b in range(nb):
        fc = f0 * (f1 / f0) ** (b / max(1, nb - 1))
        fc = min(fc, SR / 2 * 0.95)
        if kind == "bandpass":
            lo, hi = fc / (1 + 1 / (2 * q)), min(fc * (1 + 1 / (2 * q)), SR / 2 * 0.98)
            sos = signal.butter(2, [lo, hi], "bandpass", fs=SR, output="sos")
        else:
            sos = signal.butter(2, fc, kind, fs=SR, output="sos")
        if zi is None or zi.shape[0] != sos.shape[0]:
            zi = np.zeros((sos.shape[0], 2))
        seg = x[b * block:(b + 1) * block]
        y[b * block:(b + 1) * block], zi = signal.sosfilt(sos, seg, zi=zi)
    return y


def _pan(mono, pan):
    """pan: -1..1, a number or an array (a moving pan)."""
    p = np.broadcast_to(np.asarray(pan, float), mono.shape)
    return np.stack([mono * np.sqrt((1 - p) / 2), mono * np.sqrt((1 + p) / 2)], 1).astype(np.float32)


def impact(length=2.5, weight=1.0, bright=1.0):
    """Cinematic hit: sub thump with a pitch drop, a noise crack, a body tone and a tail."""
    n = int(length * SR); t = _t(n)
    f = 38 + 70 * np.exp(-t * 18)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * weight
    body = np.sin(2 * np.pi * 110 * t) * np.exp(-t * 9) * 0.5
    nz = _rng.standard_normal(n)
    # band-limited crack: full-band noise near 24 kHz makes intersample (true) peaks
    crack = signal.sosfilt(signal.butter(2, [1500 * bright, 9000], "bandpass", fs=SR, output="sos"), nz) * np.exp(-t * 35) * 0.6
    rumble = signal.sosfilt(signal.butter(2, 180, "lowpass", fs=SR, output="sos"), nz) * np.exp(-t * 1.6) * 0.5
    x = np.tanh(1.4 * (sub + body + crack + rumble))
    st = _pan(x, 0.0)
    st[:, 1] = np.roll(st[:, 1], int(0.0007 * SR))  # a little width
    return st


def whoosh(length=0.8, f0=300, f1=4000, pan=(-0.7, 0.7), peak=0.55):
    """Air pass-by: band-passed noise with a moving center, a bell envelope and a moving pan."""
    n = int(length * SR); t = np.linspace(0, 1, n)
    x = _sweep_filter(_rng.standard_normal(n), f0, f1, q=1.2)
    env = np.where(t < peak, (t / peak) ** 2, ((1 - t) / (1 - peak)) ** 1.5)
    return _pan(x * env / (np.abs(x).max() + 1e-9), np.linspace(pan[0], pan[1], n))


def riser(length=3.0, f0=200, f1=6000, tone=True):
    """Tension build that ends exactly at its end time: place it with end_at()."""
    n = int(length * SR); t = np.linspace(0, 1, n)
    nz = _sweep_filter(_rng.standard_normal(n), f0, f1, q=0.9)
    nz /= np.abs(nz).max() + 1e-9
    x = nz * t ** 2.2
    if tone:
        f = 110 * (8 ** t)
        x += 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * t ** 3
    x[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return _pan(x, np.sin(t * 9) * 0.4 * t)


def sub_drop(length=2.0, f0=90, f1=28):
    n = int(length * SR); t = _t(n)
    f = f1 + (f0 - f1) * np.exp(-t * 2.5)
    return _pan(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.4), 0.0)


def reverse_swell(length=1.5):
    """Reverse-cymbal type swell into a cut."""
    n = int(length * SR); t = np.linspace(0, 1, n)
    nz = signal.sosfilt(signal.butter(2, 3000, "highpass", fs=SR, output="sos"), _rng.standard_normal(n))
    x = nz * t ** 3
    x[-int(0.005 * SR):] = 0
    return _pan(x / (np.abs(x).max() + 1e-9), 0.0)


def click(freq=2400, length=0.06):
    """UI tick, a cap click, a switch."""
    n = int(length * SR); t = _t(n)
    x = np.sin(2 * np.pi * freq * t) * np.exp(-t * 120) + 0.3 * _rng.standard_normal(n) * np.exp(-t * 400)
    return _pan(x, 0.0)


def shimmer(length=3.0, root=84, notes=(0, 7, 12, 16, 19)):
    """Sparkle: high sine partials with slow random attacks."""
    n = int(length * SR); t = _t(n); x = np.zeros(n)
    for i, k in enumerate(notes):
        d = _rng.uniform(0, 0.4)
        e = np.clip((t - d) / 0.05, 0, 1) * np.exp(-np.clip(t - d, 0, None) * 1.3)
        x += np.sin(2 * np.pi * hz(root + k) * t) * e / len(notes)
    return _pan(x, np.sin(t * 3) * 0.5)


def place(bus, x, start, gain_db=0.0):
    """Add stereo clip x into bus at start (seconds)."""
    i = int(round(start * SR))
    if i >= len(bus):
        return bus
    x = x.copy(); nf = min(len(x), int(0.002 * SR))
    x[:nf] *= np.linspace(0, 1, nf)[:, None]  # 2 ms fade-in: a hard edge makes a true-peak spike
    j = min(len(bus), i + len(x)); a = max(0, -i)
    bus[max(i, 0):j] += x[a: j - i] * 10 ** (gain_db / 20)
    return bus


def end_at(bus, x, t_end, gain_db=0.0):
    """Place x so that it ENDS at t_end (risers, reverse swells into a hit)."""
    return place(bus, x, t_end - len(x) / SR, gain_db)


def suck_out(bus, t_hit, length=0.15, depth_db=30.0, fade=0.02):
    """Pull the level down just before a hit, so the hit is loud by contrast (the classic
    'breath before the punch'). Without it a riser masks the hit: the meter shows no rise."""
    n = len(bus); i0, i1 = int((t_hit - length) * SR), int(t_hit * SR)
    nf = max(1, int(fade * SR)); g = np.ones(n, np.float32); low = 10 ** (-depth_db / 20)
    g[i0:i1] = low
    g[max(0, i0 - nf):i0] = np.linspace(1, low, min(nf, i0))
    nr = int(0.004 * SR)  # 4 ms release: never snap back in 0 ms (true-peak spike)
    g[i1:i1 + nr] = np.linspace(low, 1, len(g[i1:i1 + nr]))
    bus *= g[:, None]
    return bus


# ---------- Mix and master ----------

def process(x, board):
    return board(x.T.copy(), SR).T.astype(np.float32)


def room(x, size=0.6, wet=0.25, damp=0.5, width=1.0):
    return process(x, Pedalboard([Reverb(room_size=size, wet_level=wet, dry_level=1 - wet * 0.5,
                                         damping=damp, width=width)]))


def duck(music, key, depth_db=6.0, attack=0.005, release=0.35):
    """Sidechain: lower `music` when `key` (the SFX bus) is loud."""
    k = np.abs(key).max(1)
    a, r = np.exp(-1 / (attack * SR)), np.exp(-1 / (release * SR))
    s = 0.0
    # vectorized enough for short ads: coarse 64-sample steps, then interpolate
    step = 64; ks = k[: len(k) // step * step].reshape(-1, step).max(1)
    es = np.zeros_like(ks); aa, rr = a ** step, r ** step
    for i, v in enumerate(ks):
        s = aa * s + (1 - aa) * v if v > s else rr * s + (1 - rr) * v
        es[i] = s
    env = np.interp(np.arange(len(k)), np.arange(len(es)) * step, es)
    env = env / (env.max() + 1e-9)
    g = 10 ** (-depth_db * env / 20)
    return (music * g[:, None]).astype(np.float32)


def soft_clip(x, drive_db=6.0):
    """Saturate peaks (tanh). Use it on the SFX bus: an impact keeps its loudness but loses the
    sharp peak that would make the master limiter pull the whole hit down."""
    g = 10 ** (drive_db / 20)
    pk = np.abs(x).max() + 1e-9
    return (np.tanh(x / pk * g) / np.tanh(g) * pk).astype(np.float32)


def true_peak_db(x):
    up = signal.resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(np.abs(up).max() + 1e-12)


def limit_tp(x, ceiling_db, lookahead_ms=1.5, release_ms=60):
    """Look-ahead peak limiter at 4x the sample rate (catches intersample peaks).
    It only lowers the gain, never raises it. (pedalboard's Limiter adds makeup gain and
    changes the loudness, so the master does not use it.)"""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    up = signal.resample_poly(x, 4, 1, axis=0)
    c = 10 ** (ceiling_db / 20)
    g = np.minimum(1.0, c / (np.abs(up).max(1) + 1e-12))
    la = max(1, int(lookahead_ms * 1e-3 * SR * 4))
    rl = max(1, int(release_ms * 1e-3 * SR * 4))
    g = minimum_filter1d(g, size=2 * la + rl, origin=-(rl // 2))  # hold over the look-ahead and release
    g = uniform_filter1d(g, size=la)                               # smooth the attack
    g = np.minimum(g, minimum_filter1d(np.minimum(1.0, c / (np.abs(up).max(1) + 1e-12)), size=la))
    y = signal.resample_poly(up * g[:, None], 1, 4, axis=0)
    return y.astype(np.float32)


def master(x, lufs=-14.0, tp=-1.0):
    """Gentle glue, limiter, loudness to target, then a true-peak check."""
    x = process(x, Pedalboard([HighpassFilter(25), Compressor(threshold_db=-18, ratio=2.0, attack_ms=20, release_ms=200)]))
    meter = pyln.Meter(SR)
    for _ in range(5):
        x = x * 10 ** ((lufs - meter.integrated_loudness(x)) / 20)
        x = limit_tp(x, tp - 0.2)
        if true_peak_db(x) <= tp and abs(meter.integrated_loudness(x) - lufs) < 0.5:
            break
    if true_peak_db(x) > tp:
        x = x * 10 ** ((tp - true_peak_db(x) - 0.05) / 20)
    return x.astype(np.float32)


def write(path, x):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    sf.write(path, x, SR, subtype="PCM_24")
