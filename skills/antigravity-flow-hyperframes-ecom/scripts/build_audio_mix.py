import argparse
import json
import math
import subprocess
import tempfile
import wave
from pathlib import Path
import numpy as np

SR = 48000


def read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        if sr != SR or sw != 2:
            raise ValueError(f"Expected 48kHz 16-bit PCM WAV, got sr={sr}, sw={sw} at {path}")
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if ch == 1:
            return np.stack([raw, raw], axis=1)
        return raw.reshape(-1, ch)[:, :2]


def write_wav_stereo(path: Path, data: np.ndarray):
    clean = np.clip(np.nan_to_num(data, nan=0.0, posinf=0.0, neginf=0.0), -0.98, 0.98)
    pcm = (clean * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def lowpass_fft(sig: np.ndarray, cutoff_hz: float) -> np.ndarray:
    n = len(sig)
    if n < 8:
        return sig
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    resp = 1.0 / np.sqrt(1.0 + (freqs / cutoff_hz) ** 4)
    out = np.zeros_like(sig)
    for c in range(sig.shape[1]):
        out[:, c] = np.fft.irfft(np.fft.rfft(sig[:, c]) * resp, n=n)
    return out


def apply_fades(buf: np.ndarray, fade_in_s: float = 0.30, fade_out_s: float = 1.20) -> np.ndarray:
    n = len(buf)
    fi = min(int(fade_in_s * SR), n)
    fo = min(int(fade_out_s * SR), n)
    if fi > 0:
        buf[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 0:
        buf[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return buf


def load_external_bgm(bgm_file: Path, total_sec: float, target_n: int) -> np.ndarray:
    with tempfile.TemporaryDirectory() as td:
        tmp_wav = Path(td) / "bgm_decoded.wav"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-stream_loop", "-1", "-i", str(bgm_file),
                "-t", f"{total_sec + 0.2:.3f}",
                "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
                str(tmp_wav),
            ],
            check=True,
        )
        bgm = read_wav_stereo(tmp_wav)
    if len(bgm) < target_n:
        pad = np.zeros((target_n - len(bgm), 2), dtype=np.float32)
        bgm = np.concatenate([bgm, pad], axis=0)
    else:
        bgm = bgm[:target_n]
    peak = float(np.max(np.abs(bgm)))
    if peak > 1e-4:
        bgm = bgm * (0.75 / peak)
    return apply_fades(bgm)


def synth_bgm(total_sec: float, preset: str = "luxury_tech") -> np.ndarray:
    n = int(math.ceil(total_sec * SR))
    bgm = np.zeros((n, 2), dtype=np.float32)
    if preset == "none":
        return bgm

    presets = {
        "luxury_tech": {
            "bpm": 112.0,
            "chords": [
                [246.94, 293.66, 369.99, 440.00, 554.37],  # Bm9
                [196.00, 293.66, 369.99, 440.00, 493.88],  # Gmaj9
                [293.66, 369.99, 440.00, 554.37, 659.25],  # Dmaj9
                [220.00, 329.63, 440.00, 493.88, 554.37],  # Aadd9
            ],
            "roots": [123.47, 98.00, 146.83, 110.00],
            "kick_beats": (0, 2),
            "hat_beats": (1, 3),
            "kick_amp": 0.24,
            "pluck_decay": 7.5,
            "lp_hz": 2800.0,
        },
        "warm_lifestyle": {
            "bpm": 98.0,
            "chords": [
                [261.63, 329.63, 392.00, 493.88, 587.33],  # Cmaj9
                [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
                [174.61, 261.63, 329.63, 392.00, 440.00],  # Fmaj9
                [196.00, 246.94, 293.66, 329.63, 440.00],  # G6/9
            ],
            "roots": [130.81, 110.00, 87.31, 98.00],
            "kick_beats": (0,),
            "hat_beats": (1, 2, 3),
            "kick_amp": 0.16,
            "pluck_decay": 5.5,
            "lp_hz": 2350.0,
        },
        "energetic_promo": {
            "bpm": 124.0,
            "chords": [
                [329.63, 392.00, 493.88, 587.33, 659.25],  # Em7
                [261.63, 329.63, 392.00, 493.88, 659.25],  # Cmaj7
                [196.00, 293.66, 392.00, 493.88, 587.33],  # G
                [293.66, 392.00, 440.00, 587.33, 659.25],  # Dsus4
            ],
            "roots": [82.41, 130.81, 98.00, 146.83],
            "kick_beats": (0, 1, 2, 3),
            "hat_beats": (0.5, 1.5, 2.5, 3.5),
            "kick_amp": 0.28,
            "pluck_decay": 10.0,
            "lp_hz": 3600.0,
        },
    }
    if preset not in presets:
        raise ValueError(f"Unknown bgm preset '{preset}'. Choose from {list(presets.keys()) + ['none']}")

    cfg = presets[preset]
    beat_s = 60.0 / cfg["bpm"]
    bar_s = beat_s * 4.0
    chords = cfg["chords"]
    roots = cfg["roots"]
    n_bars = int(math.ceil(total_sec / bar_s)) + 1
    rng = np.random.default_rng(42)

    for bar in range(n_bars):
        ci = bar % len(chords)
        t0 = bar * bar_s
        i0 = int(t0 * SR)
        if i0 >= n:
            break
        dur = min(bar_s, total_sec - t0)
        seg_n = min(int(dur * SR), n - i0)
        lt = np.arange(seg_n, dtype=np.float32) / SR

        env_pad = np.clip(np.minimum(lt / 0.18, 1.0) * np.minimum((dur - lt) / 0.25, 1.0), 0.0, 1.0)
        pad_l = np.zeros(seg_n, dtype=np.float32)
        pad_r = np.zeros(seg_n, dtype=np.float32)
        for idx, f in enumerate(chords[ci]):
            det = 1.0 + (idx - 2) * 0.0012
            pad_l += np.sin(2 * np.pi * f * lt) * 0.14 + np.sin(2 * np.pi * f * 2 * lt) * 0.025
            pad_r += np.sin(2 * np.pi * f * det * lt + 0.4) * 0.14 + np.sin(2 * np.pi * f * 2 * det * lt + 0.3) * 0.025
        bass = np.sin(2 * np.pi * roots[ci] * lt) * 0.20 * env_pad
        bgm[i0:i0 + seg_n, 0] += pad_l * env_pad * 0.55 + bass
        bgm[i0:i0 + seg_n, 1] += pad_r * env_pad * 0.55 + bass

        arp_order = [0, 2, 4, 2, 1, 3, 4, 3]
        eighth = beat_s / 2.0
        for step in range(8):
            st = t0 + step * eighth
            si = int(st * SR)
            if si >= n:
                break
            pn = min(int(0.42 * SR), n - si)
            pt = np.arange(pn, dtype=np.float32) / SR
            pf = chords[ci][arp_order[step] % len(chords[ci])] * (2.0 if step in (2, 6) else 1.0)
            p_env = np.minimum(pt / 0.008, 1.0) * np.exp(-pt * cfg["pluck_decay"])
            tone = (np.sin(2 * np.pi * pf * pt) + 0.22 * np.sin(2 * np.pi * pf * 2 * pt) * np.exp(-pt * 14.0)) * p_env
            pan = 0.38 if step % 2 == 0 else 0.62
            bgm[si:si + pn, 0] += tone * (1.0 - pan) * 0.26
            bgm[si:si + pn, 1] += tone * pan * 0.26

        for b_idx in cfg["kick_beats"]:
            ki = int((t0 + b_idx * beat_s) * SR)
            if ki >= n:
                break
            kn = min(int(0.18 * SR), n - ki)
            klt = np.arange(kn, dtype=np.float32) / SR
            f_sw = 46.0 + 42.0 * np.exp(-klt * 28.0)
            phase = 2 * np.pi * np.cumsum(f_sw) / SR
            kick = np.sin(phase) * np.minimum(klt / 0.004, 1.0) * np.exp(-klt * 16.0) * cfg["kick_amp"]
            bgm[ki:ki + kn, 0] += kick
            bgm[ki:ki + kn, 1] += kick

        for b_idx in cfg["hat_beats"]:
            hi = int((t0 + b_idx * beat_s) * SR)
            if hi >= n:
                break
            hn = min(int(0.055 * SR), n - hi)
            hlt = np.arange(hn, dtype=np.float32) / SR
            noise = rng.standard_normal(hn).astype(np.float32)
            hp = np.diff(noise, prepend=0.0)
            h_env = np.exp(-hlt * 65.0) * 0.032
            bgm[hi:hi + hn, 0] += hp * h_env * 0.9
            bgm[hi:hi + hn, 1] += hp * h_env * 1.1

    bgm = lowpass_fft(bgm, cfg["lp_hz"])
    return apply_fades(bgm)


def add_whoosh(buf: np.ndarray, t: float, dur: float = 0.26, amp: float = 0.22, pan_dir: float = -1.0, **_):
    rng = np.random.default_rng(int(t * 1000) + 7)
    n = int(dur * SR)
    i0 = max(0, int((t - dur * 0.55) * SR))
    i1 = min(len(buf), i0 + n)
    m = i1 - i0
    if m <= 10:
        return
    lt = np.linspace(0.0, 1.0, m, dtype=np.float32)
    noise = rng.standard_normal(m).astype(np.float32)
    freqs = np.fft.rfftfreq(m, d=1.0 / SR)
    bp = np.exp(-0.5 * ((freqs - 950.0) / 520.0) ** 2)
    shaped = np.fft.irfft(np.fft.rfft(noise) * bp, n=m).astype(np.float32)
    shaped /= (np.max(np.abs(shaped)) + 1e-6)
    env = np.maximum(0.0, np.sin(np.pi * lt)) ** 1.8
    pan = np.clip(0.5 + pan_dir * 0.25 * (lt - 0.5), 0.1, 0.9)
    buf[i0:i1, 0] += shaped * env * amp * (1.0 - pan) * 1.4
    buf[i0:i1, 1] += shaped * env * amp * pan * 1.4


def add_pulse(buf: np.ndarray, t: float, ping_hz: float = 1320.0, amp: float = 0.26, **_):
    for offset, scale_amp, base_hz in ((0.0, 1.0, 56.0), (0.145, 0.62, 49.0)):
        i0 = max(0, int((t + offset) * SR))
        i1 = min(len(buf), i0 + int(0.24 * SR))
        m = i1 - i0
        if m <= 10:
            continue
        lt = np.arange(m, dtype=np.float32) / SR
        f_sw = base_hz * (0.72 + 0.78 * np.exp(-lt * 26.0))
        ph = 2 * np.pi * np.cumsum(f_sw) / SR
        thump = np.sin(ph) * np.minimum(lt / 0.006, 1.0) * np.exp(-lt * 15.0) * (amp * scale_amp)
        buf[i0:i1, 0] += thump
        buf[i0:i1, 1] += thump
    p0 = max(0, int(t * SR))
    p1 = min(len(buf), p0 + int(0.28 * SR))
    pm = p1 - p0
    if pm > 10:
        plt = np.arange(pm, dtype=np.float32) / SR
        ping = (
            np.sin(2 * np.pi * ping_hz * plt) * 0.65 +
            np.sin(2 * np.pi * ping_hz * 1.5 * plt) * 0.20
        ) * np.minimum(plt / 0.004, 1.0) * np.exp(-plt * 16.0) * (amp * 0.30)
        buf[p0:p1, 0] += ping * 0.96
        buf[p0:p1, 1] += ping * 1.04


def add_shimmer(buf: np.ndarray, t: float, dur: float = 0.85, amp: float = 0.18, **_):
    i0 = max(0, int(t * SR))
    i1 = min(len(buf), i0 + int(dur * SR))
    m = i1 - i0
    if m <= 10:
        return
    lt = np.arange(m, dtype=np.float32) / SR
    env = np.minimum(lt / 0.14, 1.0) * np.exp(-np.maximum(0.0, lt - 0.14) * 4.2)
    notes = [587.33, 880.00, 1174.66, 1479.98]
    sig_l = np.zeros(m, dtype=np.float32)
    sig_r = np.zeros(m, dtype=np.float32)
    for k, f in enumerate(notes):
        sig_l += np.sin(2 * np.pi * f * lt) * (0.35 / (k + 1))
        sig_r += np.sin(2 * np.pi * (f * 1.0025) * lt + 0.5) * (0.35 / (k + 1))
    buf[i0:i1, 0] += sig_l * env * amp
    buf[i0:i1, 1] += sig_r * env * amp


def add_hit(buf: np.ndarray, t: float, sub_hz: float = 60.0, chime_hz: float = 1174.66, amp: float = 0.30, **_):
    i0 = max(0, int(t * SR))
    i1 = min(len(buf), i0 + int(0.45 * SR))
    m = i1 - i0
    if m <= 10:
        return
    lt = np.arange(m, dtype=np.float32) / SR
    f_sw = sub_hz * (0.62 + 0.85 * np.exp(-lt * 22.0))
    ph = 2 * np.pi * np.cumsum(f_sw) / SR
    sub = np.sin(ph) * np.minimum(lt / 0.005, 1.0) * np.exp(-lt * 9.5) * amp
    chime = (
        np.sin(2 * np.pi * chime_hz * lt) * 0.55 +
        np.sin(2 * np.pi * chime_hz * 1.5 * lt) * 0.20
    ) * np.minimum(lt / 0.003, 1.0) * np.exp(-lt * 11.0) * (amp * 0.42)
    buf[i0:i1, 0] += sub + chime * 0.95
    buf[i0:i1, 1] += sub + chime * 1.05


def add_tick(buf: np.ndarray, t: float, hz: float = 987.77, amp: float = 0.20, **_):
    i0 = max(0, int(t * SR))
    i1 = min(len(buf), i0 + int(0.14 * SR))
    m = i1 - i0
    if m <= 10:
        return
    lt = np.arange(m, dtype=np.float32) / SR
    sig = (
        np.sin(2 * np.pi * hz * lt) + 0.35 * np.sin(2 * np.pi * hz * 2.0 * lt)
    ) * np.minimum(lt / 0.002, 1.0) * np.exp(-lt * 34.0) * amp
    buf[i0:i1, 0] += sig
    buf[i0:i1, 1] += sig


def add_swell(buf: np.ndarray, t: float, dur: float = 0.95, amp: float = 0.20, **_):
    i0 = max(0, int(t * SR))
    i1 = min(len(buf), i0 + int(dur * SR))
    m = i1 - i0
    if m <= 10:
        return
    lt = np.arange(m, dtype=np.float32) / SR
    env = np.minimum(lt / 0.16, 1.0) * np.exp(-np.maximum(0.0, lt - 0.16) * 3.8)
    chord = (
        np.sin(2 * np.pi * 293.66 * lt) * 0.40 +
        np.sin(2 * np.pi * 440.00 * lt) * 0.32 +
        np.sin(2 * np.pi * 554.37 * lt) * 0.24 +
        np.sin(2 * np.pi * 739.99 * lt) * 0.16
    ) * env * amp
    buf[i0:i1, 0] += chord
    buf[i0:i1, 1] += chord


SFX_HANDLERS = {
    "whoosh": add_whoosh,
    "pulse": add_pulse,
    "shimmer": add_shimmer,
    "hit": add_hit,
    "tick": add_tick,
    "swell": add_swell,
}


def build_audio_mix(
    vo_path: Path,
    out_path: Path,
    bgm_preset: str = "luxury_tech",
    bgm_file: Path | None = None,
    events_path: Path | None = None,
    vo_gain: float = 1.05,
    bgm_pause_gain: float = 0.24,
    bgm_speech_gain: float = 0.095,
    lufs: float = -14.0,
):
    vo = read_wav_stereo(vo_path)
    n = len(vo)
    total_sec = n / SR

    if bgm_file is not None:
        bgm = load_external_bgm(bgm_file, total_sec, n)
        bgm_source = f"file:{bgm_file.name}"
    else:
        bgm = synth_bgm(total_sec, preset=bgm_preset)[:n]
        bgm_source = f"preset:{bgm_preset}"

    mono_vo = np.mean(np.abs(vo), axis=1)
    win = max(1, int(0.08 * SR))
    env = np.convolve(mono_vo, np.ones(win, dtype=np.float32) / win, mode="same")
    speech_active = np.clip((env - 0.012) / 0.035, 0.0, 1.0)
    smooth_win = max(1, int(0.24 * SR))
    speech_smooth = np.convolve(speech_active, np.ones(smooth_win, dtype=np.float32) / smooth_win, mode="same")
    speech_smooth = np.clip(speech_smooth * 1.25, 0.0, 1.0)
    duck_gain = bgm_pause_gain * (1.0 - speech_smooth) + bgm_speech_gain * speech_smooth
    bgm_ducked = bgm * duck_gain[:, None]

    sfx = np.zeros((n, 2), dtype=np.float32)
    applied_events = 0
    if events_path is not None:
        events = json.loads(events_path.read_text(encoding="utf-8"))
        for ev in events:
            ev_type = str(ev.get("type", "")).lower()
            fn = SFX_HANDLERS.get(ev_type)
            if fn is None:
                raise ValueError(f"Unknown SFX event type '{ev_type}'. Supported: {sorted(SFX_HANDLERS.keys())}")
            params = {k: v for k, v in ev.items() if k != "type"}
            fn(sfx, **params)
            applied_events += 1

    raw_mix = np.nan_to_num(vo * vo_gain + bgm_ducked + sfx, nan=0.0, posinf=0.0, neginf=0.0)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        raw_wav = Path(td) / "raw_mix.wav"
        write_wav_stereo(raw_wav, raw_mix)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
                "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=9",
                "-ar", str(SR), "-ac", "2", str(out_path),
            ],
            check=True,
        )

    print(
        f"MASTER_AUDIO_READY: {out_path} ({out_path.stat().st_size} bytes, "
        f"{total_sec:.3f}s, bgm={bgm_source}, sfx={applied_events}, lufs={lufs})"
    )


def main():
    ap = argparse.ArgumentParser(
        description="Universal commercial VO + auto-ducked BGM + JSON SFX + -14 LUFS mastering engine."
    )
    ap.add_argument("--vo", required=True, help="48kHz 16-bit PCM WAV voiceover track")
    ap.add_argument("--out", required=True, help="Output mastered WAV path")
    ap.add_argument(
        "--bgm-preset",
        default="luxury_tech",
        choices=["luxury_tech", "warm_lifestyle", "energetic_promo", "none"],
        help="Built-in synthesized BGM mood preset (ignored if --bgm-file is supplied)",
    )
    ap.add_argument("--bgm-file", default=None, help="Optional external BGM audio file (.mp3/.wav/.m4a)")
    ap.add_argument(
        "--events",
        default=None,
        help="Optional JSON array of SFX events: [{type: whoosh|hit|tick|pulse|shimmer|swell, t: sec, ...}]",
    )
    ap.add_argument("--vo-gain", type=float, default=1.05, help="Voiceover mix gain")
    ap.add_argument("--bgm-pause-gain", type=float, default=0.24, help="BGM gain in speech pauses")
    ap.add_argument("--bgm-speech-gain", type=float, default=0.095, help="BGM ducked gain under speech")
    ap.add_argument("--lufs", type=float, default=-14.0, help="Target integrated loudness (LUFS)")
    args = ap.parse_args()

    build_audio_mix(
        vo_path=Path(args.vo),
        out_path=Path(args.out),
        bgm_preset=args.bgm_preset,
        bgm_file=Path(args.bgm_file) if args.bgm_file else None,
        events_path=Path(args.events) if args.events else None,
        vo_gain=args.vo_gain,
        bgm_pause_gain=args.bgm_pause_gain,
        bgm_speech_gain=args.bgm_speech_gain,
        lufs=args.lufs,
    )


if __name__ == "__main__":
    main()
