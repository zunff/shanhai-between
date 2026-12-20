#!/usr/bin/env python3
"""make_audio.py - procedurally synthesised audio for "Shanhai" (the driving / boat game).

Pure Python + numpy (no scipy, no audio libraries).  Deterministic: every random
stream comes from a fixed numpy Generator seed, so the WAVs are byte-for-byte
reproducible.

Run from anywhere:
    python tools/audio/make_audio.py

Output: 16-bit PCM, mono, 32000 Hz WAV files in <repo>/assets/audio/:
    engine_loop.wav    SW_Engine   4.0 s  seamless  heavy truck diesel idle/cruise bed
    road_loop.wav      SW_Road     4.0 s  seamless  tyre/road rumble + soft wind hiss
    horn.wav           SW_Horn     1.4 s  one-shot  twin-tone truck air horn
    canal_ambience.wav SW_Canal    6.0 s  seamless  Jiangnan canal water-town ambience
    oar_loop.wav       SW_Oar      3.2 s  seamless  two gentle wooden-oar strokes
    chime.wav          SW_Chime    1.8 s  one-shot  C-pentatonic soft arrival chime
    ui_click.wav       SW_Click    0.12 s one-shot  very soft wooden UI tick

How the loops are made seamless
-------------------------------
Every looping sound is *exactly periodic* over its file length, so the last
sample is followed naturally by the first one and no cross-fade is required:

* oscillators use frequencies that complete a whole number of cycles per loop
  (e.g. the engine firing fundamental is 37.5 Hz = 150 cycles in 4.0 s);
* all slow wobble / breathing modulators are integer-cycle sines or noise that
  was shaped in the frequency domain (circular convolution via rFFT);
* event-based material (oar strokes, drips, bird calls) is written with
  wrap-around addition at the loop boundary;
* no fade is applied to a loop (only DC removal and peak normalisation).

The self-check at the end reads every WAV back from disk and reports duration,
peak dBFS and RMS dBFS, plus DC offset, clipping count and (for loops) the
boundary-step continuity; it also verifies a few tonal / balance properties.
It exits non-zero if anything fails.
"""

from __future__ import annotations

import math
import sys
import time
import wave
from pathlib import Path

import numpy as np

SR = 32000
ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "assets" / "audio"

# (wav file, UE SoundWave asset name, looping, duration s, target peak dBFS, purpose)
TRACKS = [
    ("engine_loop.wav", "SW_Engine", True, 4.0, -6.0,
     "Heavy 6x4 tractor diesel idle/cruise bed; runtime pitch +20..60%."),
    ("road_loop.wav", "SW_Road", True, 4.0, -9.0,
     "Tyre/road rumble with soft wind hiss; speed-scaled truck bed."),
    ("horn.wav", "SW_Horn", False, 1.4, -4.0,
     "Twin-tone truck air horn one-shot (~392 Hz G4 + ~494 Hz B4)."),
    ("canal_ambience.wav", "SW_Canal", True, 6.0, -10.0,
     "Calm Jiangnan canal water-town bed: lapping water, breeze, faint drips/birds."),
    ("oar_loop.wav", "SW_Oar", True, 3.2, -9.0,
     "Gentle wooden-oar loop: two soft swishes 1.6 s apart with droplet accents."),
    ("chime.wav", "SW_Chime", False, 1.8, -8.0,
     "Warm soft arrival/settlement chime: C5 E5 G5 A5 bell arpeggio."),
    ("ui_click.wav", "SW_Click", False, 0.12, -12.0,
     "Very soft wooden tick for UI buttons."),
]


# ============================================================================
# Small DSP toolkit (numpy only)
# ============================================================================

def _db(v):
    """Linear magnitude -> dBFS (clamped against log(0))."""
    return 20.0 * math.log10(max(float(v), 1e-15))


def _db_to_lin(db):
    return 10.0 ** (float(db) / 20.0)


def _time(n):
    return np.arange(n, dtype=np.float64) / float(SR)


def _freqs(n):
    return np.fft.rfftfreq(n, 1.0 / float(SR))


def _lp_gain(f, fc, order=2):
    """Butterworth-like low-pass magnitude (unity at DC, -3 dB at fc)."""
    return 1.0 / np.sqrt(1.0 + (f / fc) ** (2.0 * order))


def _hp_gain(f, fc, order=2):
    """Butterworth-like high-pass magnitude (zero at DC, -3 dB at fc)."""
    r = np.maximum(f, 1e-9) / fc
    return (r ** order) / np.sqrt(1.0 + r ** (2.0 * order))


def _bp_gain(f, lo, hi, order=2, tilt=0.0):
    """Band-pass magnitude with an optional pink-ish tilt (dB/oct inside the band)."""
    f = np.maximum(f, 1e-9)
    g = _hp_gain(f, lo, order) * _lp_gain(f, hi, order)
    if tilt:
        ref = math.sqrt(lo * hi)
        g = g * (np.maximum(f, lo) / ref) ** (-tilt)
    g[0] = 0.0
    return g


def _res_gain(f, f0, q):
    """Normalised second-order resonance magnitude (peak q at f0)."""
    r = f / f0
    return 1.0 / np.sqrt((1.0 - r * r) ** 2 + (r / q) ** 2)


def _shaped_noise(n, rng, gain):
    """Unit-RMS noise with a prescribed magnitude response, *exactly periodic* over n.

    The random signal is shaped in the rFFT domain and brought back with irFFT, which
    is a circular convolution: the result is a length-n periodic signal (x[n] == x[0]).
    """
    f = _freqs(n)
    g = gain(f) if callable(gain) else np.asarray(gain, dtype=np.float64)
    if g.shape != f.shape:
        raise ValueError("gain shape %r does not match rFFT grid %r" % (g.shape, f.shape))
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * g, n)
    x -= float(x.mean())
    rms = float(np.sqrt(np.mean(x * x)))
    if rms < 1e-12:
        raise ValueError("noise shaping produced silence")
    return x / rms


def _circ_filter(x, gain):
    """Zero-phase circular FFT filter: keeps a periodic signal periodic and in phase."""
    f = _freqs(x.size)
    g = gain(f) if callable(gain) else np.asarray(gain, dtype=np.float64)
    return np.fft.irfft(np.fft.rfft(x) * g, x.size)


def _slow_noise(n, rng, lo, hi, order=2):
    """Unit-RMS periodic low-frequency noise band (used to drive slow modulators)."""
    return _shaped_noise(n, rng, lambda f: _bp_gain(f, lo, hi, order))


def _periodic_env(n, sec, rng, lo, hi, depth, sines=()):
    """Positive slow amplitude envelope, periodic over the loop, mean 1.

    Irregular breathing comes from circular low-frequency noise (depth * unit RMS);
    optional integer-cycle sines add deterministic pulse; exp() keeps it positive.
    """
    t = _time(n)
    e = depth * _slow_noise(n, rng, lo, hi, order=2)
    for cycles, amp, phase in sines:
        e = e + amp * np.sin(2.0 * np.pi * cycles * t / sec + phase)
    e = np.exp(e)
    return e / float(e.mean())


def _soft_ceiling(x, crest=3.0):
    """Mild tanh limiter for noise beds: tames rare Gaussian peaks without flattening."""
    rms = float(np.sqrt(np.mean(x * x)))
    c = rms * crest
    return np.tanh(x / c) * c


def _smooth_step(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def _smooth_fade(x, fade_in_s=0.0, fade_out_s=0.0):
    """In-place raised-cosine fades (start/end at zero with zero slope)."""
    n = x.size
    a = min(n, int(round(fade_in_s * SR)))
    b = min(n, int(round(fade_out_s * SR)))
    if a > 1:
        x[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a, dtype=np.float64) / a)
    if b > 1:
        x[n - b:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(b, dtype=np.float64) / b)
    return x


def _soft_swell(dur_s, peak_frac=0.38):
    """Asymmetric smooth swell: sin^2 rise to peak_frac, cos^2 fall, zero at both ends."""
    n = int(round(dur_s * SR))
    u = np.linspace(0.0, 1.0, n)
    pk = float(peak_frac)
    up = np.sin(0.5 * np.pi * np.clip(u / pk, 0.0, 1.0)) ** 2
    dn = np.cos(0.5 * np.pi * np.clip((u - pk) / (1.0 - pk), 0.0, 1.0)) ** 2
    return np.where(u < pk, up, dn)


def _add_wrapped(buf, sig, start_s):
    """Add a short event at start_s seconds, wrapping around the loop boundary."""
    n = buf.size
    i0 = int(round(start_s * SR)) % n
    idx = (i0 + np.arange(sig.size)) % n
    if sig.size <= n:
        buf[idx] += sig
    else:
        np.add.at(buf, idx, sig)


def _water_plip(f_lo, f_hi, dur=0.085, tau=0.026):
    """Tiny rising-pitch water bubble / drip, peak-normalised to 1.0."""
    n = int(round(dur * SR))
    tt = _time(n)
    freq = f_lo + (f_hi - f_lo) * (1.0 - np.exp(-tt / 0.016))
    ph = 2.0 * np.pi * np.cumsum(freq) / SR
    env = (1.0 - np.exp(-tt / 0.0025)) * np.exp(-tt / tau)
    rel = max(2, min(n, int(round(0.02 * SR))))
    env[n - rel:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(rel, dtype=np.float64) / rel)
    s = env * (np.sin(ph) + 0.22 * np.sin(2.0 * ph + 0.5) + 0.08 * np.sin(3.0 * ph))
    return s / float(np.max(np.abs(s)))


def _fft_convolve(x, ir, n_out=None):
    """Linear convolution via FFT, optionally truncated to n_out samples."""
    total = x.size + ir.size - 1
    nfft = 1 << (total - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)
    y = y[:total]
    return y if n_out is None else y[:n_out]


def _finalize(x, peak_db, loop, fade_in=0.0, fade_out=0.0):
    """DC removal, one-shot fades, exact peak normalisation.  Returns float64 samples."""
    x = np.array(x, dtype=np.float64, copy=True)
    x -= float(x.mean())                      # remove DC offset
    if loop:
        if fade_in or fade_out:
            raise ValueError("periodic loops must not be faded")
    else:
        _smooth_fade(x, fade_in, fade_out)    # click-free start/end for one-shots
        x[0] = 0.0
        x[-1] = 0.0
    peak = float(np.max(np.abs(x)))
    if peak < 1e-9:
        raise ValueError("silent signal")
    return x * (_db_to_lin(peak_db) / peak)


# ============================================================================
# 1. engine_loop.wav - heavy truck diesel bed, 4.0 s seamless, peak -6 dBFS
# ============================================================================

def synth_engine():
    sec = 4.0
    n = int(round(sec * SR))
    t = _time(n)
    rng = np.random.default_rng(1001)
    f0 = 37.5                # firing fundamental: 150 whole cycles per 4 s loop

    # Slow speed wobble: phase modulation built only from integer cycles per loop.
    wobble = (0.55 * np.sin(2 * np.pi * 1 * t / sec + 0.60)
              + 0.24 * np.sin(2 * np.pi * 2 * t / sec + 2.10)
              + 0.12 * np.sin(2 * np.pi * 3 * t / sec + 4.30))

    # Gentle slow amplitude breathing + uneven-cylinder crank ripple (12.5 Hz = 50 cycles).
    lope = (1.0 + 0.105 * np.sin(2 * np.pi * 1 * t / sec + 1.30)
            + 0.065 * np.sin(2 * np.pi * 2 * t / sec + 0.20)
            + 0.050 * np.sin(2 * np.pi * 3 * t / sec + 2.70)
            + 0.030 * np.sin(2 * np.pi * 5 * t / sec + 5.10))
    crank = 1.0 + 0.080 * np.sin(2 * np.pi * 50 * t / sec + 0.80)

    # Firing harmonics 1..6 plus half-order "lumpiness" (sub 18.75 Hz, 1.5x, 2.5x, 3.5x).
    partials = [
        (0.5, 0.180, 0.30), (1.0, 1.000, 0.00), (1.5, 0.210, 1.90),
        (2.0, 0.620, 0.70), (2.5, 0.110, 4.20), (3.0, 0.410, 2.20),
        (3.5, 0.070, 5.00), (4.0, 0.250, 3.50), (5.0, 0.140, 5.40),
        (6.0, 0.085, 1.10),
    ]
    harm = np.zeros(n)
    for order, amp, phase in partials:
        # tiny extra phase shimmer, integer cycles, so identical loops never sound static
        cycles = 1 + (int(round(order * 2.0)) % 3)
        drift = 0.16 * np.sin(2 * np.pi * cycles * t / sec + order * 1.7)
        harm += amp * np.sin(2 * np.pi * order * f0 * t + phase + order * wobble + drift)
    harm *= lope * crank

    # Mild valve/combustion saturation adds warm odd-order growl; low-pass keeps it soft.
    rms0 = float(np.sqrt(np.mean(harm * harm)))
    harm = np.tanh(harm / (1.55 * rms0))
    harm *= rms0 / float(np.sqrt(np.mean(harm * harm)))
    harm = _circ_filter(harm, lambda f: _lp_gain(f, 560.0, 2))

    # Sub rumble (16-55 Hz noise) with slow breathing.
    sub = _slow_noise(n, rng, 16.0, 55.0, order=2)
    sub *= 0.30 * (1.0 + 0.18 * np.sin(2 * np.pi * t / sec + 2.40))

    # Soft mechanical band (block, mounts, accessories).
    mech = _shaped_noise(n, rng, lambda f: _bp_gain(f, 70.0, 520.0, 2, tilt=0.8))
    mech *= 0.135 * (1.0 + 0.18 * np.sin(2 * np.pi * 2 * t / sec + 0.90)
                     + 0.08 * np.sin(2 * np.pi * 5 * t / sec + 3.00))

    # Low diesel clatter: soft band noise pulsing at the firing rate, well under the hum.
    clat = _shaped_noise(
        n, rng,
        lambda f: _bp_gain(f, 260.0, 1700.0, 2) * (0.4 + _res_gain(f, 680.0, 1.3)),
    )
    pulse = (0.5 + 0.5 * np.cos(2 * np.pi * f0 * t + 0.35)) ** 7
    clat *= 0.115 * pulse * (1.0 + 0.22 * np.sin(2 * np.pi * t / sec + 0.50))

    mix = 0.93 * harm + sub + mech + clat
    # Final circular low-pass: keep the weight and growl, remove anything gritty.
    mix = _circ_filter(mix, lambda f: _lp_gain(f, 1150.0, 2))
    return _finalize(mix, -6.0, loop=True)


# ============================================================================
# 2. road_loop.wav - tyre/road rumble + soft wind hiss, 4.0 s seamless, peak -9 dBFS
# ============================================================================

def synth_road():
    sec = 4.0
    n = int(round(sec * SR))
    rng = np.random.default_rng(2002)

    def layer(gain, weight, lo, hi, depth, sines=()):
        noise = _shaped_noise(n, rng, gain)
        env = _periodic_env(n, sec, rng, lo, hi, depth, sines)
        return noise * env * weight

    # Low tyre / road rumble: dominant 24-115 Hz with a slight 55 Hz resonance.
    rumble = layer(
        lambda f: _bp_gain(f, 24.0, 115.0, 2, tilt=0.35) * (0.72 + 0.42 * _res_gain(f, 55.0, 1.0)),
        1.00, 0.25, 1.3, 0.36, [(1, 0.10, 0.20), (2, 0.07, 1.70), (5, 0.035, 4.00)],
    )
    # Low-mid tyre roar / coarse asphalt.
    lowmid = layer(
        lambda f: _bp_gain(f, 85.0, 380.0, 2, tilt=0.75) * (0.60 + 0.55 * _res_gain(f, 150.0, 1.0)),
        0.50, 0.30, 1.8, 0.32, [(2, 0.09, 2.30), (3, 0.05, 0.40)],
    )
    # Fine tread texture.
    tread = layer(
        lambda f: _bp_gain(f, 330.0, 1500.0, 2, tilt=0.6),
        0.16, 0.50, 2.6, 0.36, [(3, 0.07, 1.10), (5, 0.05, 3.90)],
    )
    # Soft wind buffeting around the cab.
    wind = layer(
        lambda f: _bp_gain(f, 420.0, 2600.0, 2, tilt=0.95),
        0.30, 0.25, 1.3, 0.34, [(1, 0.12, 2.10), (2, 0.06, 5.20)],
    )
    # Faint upper hiss, gently rolled off so it stays soft.
    hiss = layer(
        lambda f: _bp_gain(f, 1400.0, 3600.0, 2, tilt=0.85),
        0.06, 0.40, 2.2, 0.40, [(2, 0.12, 0.30)],
    )

    mix = rumble + lowmid + tread + wind + hiss
    mix = _soft_ceiling(mix, crest=3.0)       # tames rare noise peaks, keeps the bed full
    return _finalize(mix, -9.0, loop=True)


# ============================================================================
# 3. horn.wav - twin-tone truck air horn, 1.4 s one-shot, peak -4 dBFS
# ============================================================================

def synth_horn():
    sec = 1.4
    n = int(round(sec * SR))
    t = _time(n)
    rng = np.random.default_rng(3001)

    # G4 + B4 (a bright major third): the classic two-trumpet truck air-horn chord.
    bases = [392.0, 493.883]
    # Air pressure takes a few tens of ms to build: start slightly flat and scoop up to pitch.
    scoop = 1.0 - 0.012 * np.exp(-t / 0.035)
    vib_env = 1.0 - np.exp(-t / 0.22)

    def formant(f):
        # presence boost around 1.15 kHz, steep roll-off above ~4.5 kHz
        return ((1.0 + 1.15 * np.exp(-0.5 * (np.log2(np.maximum(f, 1.0) / 1150.0) / 0.95) ** 2))
                * _lp_gain(np.maximum(f, 1.0), 4600.0, 2))

    horns = np.zeros(n)
    for bi, f0 in enumerate(bases):
        for vi, det_cents in enumerate((-5.5, 5.5)):
            fv = f0 * (2.0 ** (det_cents / 1200.0))
            vib_phase = 0.7 + bi * 1.1 + vi * 0.6
            inst_freq = fv * scoop * (1.0 + 0.0024 * vib_env * np.sin(2 * np.pi * 5.1 * t + vib_phase))
            base_phase = 2.0 * np.pi * np.cumsum(inst_freq) / SR
            voice = np.zeros(n)
            # rich reed/brass harmonics: 1/k^0.85 saw-like series, shaped by the formant
            kmax = int(7600.0 / f0)
            for k in range(1, kmax + 1):
                fk = k * f0
                a = (1.0 / (k ** 0.85)) * formant(fk)
                if a < 1e-4:
                    continue
                voice += a * np.sin(k * base_phase + rng.uniform(0.0, 2.0 * np.pi))
            # quiet octave-below partial for body
            voice += 0.30 * formant(0.5 * f0) * 1.6 * np.sin(0.5 * base_phase + rng.uniform(0.0, 2.0 * np.pi))
            voice /= max(1e-9, float(np.sqrt(np.mean(voice * voice))))
            horns += voice

    horns /= float(np.sqrt(np.mean(horns * horns)))       # unit RMS before colouring

    # Brass "blat": mild saturation for intermodulation richness, then tame the fizz.
    horns = np.tanh(1.15 * horns)
    horns /= float(np.sqrt(np.mean(horns * horns)))
    horns = np.tanh(0.95 * horns)
    horns /= float(np.sqrt(np.mean(horns * horns)))
    horns = _circ_filter(horns, lambda f: _lp_gain(f, 5600.0, 2))

    # Subtle air / breath layers that follow the blast: onset chuff plus steady hiss.
    att_fast = 1.0 - np.exp(-t / 0.008)
    chuff_env = att_fast * np.exp(-t / 0.045)
    chuff = _shaped_noise(n, rng, lambda f: _bp_gain(f, 150.0, 1100.0, 2, tilt=0.5))
    chuff *= chuff_env / max(1e-9, float(np.sqrt(np.mean(chuff_env * chuff_env))))
    hiss_env = (1.0 - np.exp(-t / 0.035)) * (1.0 + 0.25 * np.sin(2 * np.pi * 27.0 * t + 0.5))
    hiss = _shaped_noise(n, rng, lambda f: _bp_gain(f, 900.0, 4800.0, 2, tilt=0.6))
    hiss *= hiss_env / max(1e-9, float(np.sqrt(np.mean(hiss_env * hiss_env))))

    mix = horns * 0.24 + chuff * 0.050 + hiss * 0.017

    # Envelope: 20 ms raised-cosine attack, gently sagging sustain, 200 ms release, zero at the ends.
    env = np.ones(n)
    att = int(round(0.020 * SR))
    env[:att] = 0.5 - 0.5 * np.cos(np.pi * np.arange(att, dtype=np.float64) / att)
    env *= 1.0 - 0.26 * _smooth_step((t - 0.50) / 0.80)
    mix *= env
    return _finalize(mix, -4.0, loop=False, fade_in=0.0, fade_out=0.20)


# ============================================================================
# 4. canal_ambience.wav - calm Jiangnan canal water-town bed, 6.0 s seamless, peak -10 dBFS
# ============================================================================

def _bird_chirp(dur, f_start, f_peak, f_end, trill_hz=0.0, trill_depth=0.0):
    """A soft single bird whistle: curved pitch contour, gentle harmonics, zero-ended."""
    n = int(round(dur * SR))
    tt = _time(n)
    u = np.clip(tt / dur, 0.0, 1.0)
    pk = 0.42
    up = np.sin(0.5 * np.pi * np.clip(u / pk, 0.0, 1.0)) ** 2
    dn = np.cos(0.5 * np.pi * np.clip((u - pk) / (1.0 - pk), 0.0, 1.0)) ** 2
    contour = np.where(u < pk, f_start + (f_peak - f_start) * up, f_end + (f_peak - f_end) * dn)
    if trill_hz > 0.0 and trill_depth > 0.0:
        contour = contour * (1.0 + trill_depth * np.sin(2 * np.pi * trill_hz * tt))
    ph = 2.0 * np.pi * np.cumsum(contour) / SR
    env = np.sin(np.pi * u) ** 1.2
    return env * (np.sin(ph) + 0.22 * np.sin(2.0 * ph + 0.4) + 0.05 * np.sin(3.0 * ph))


def synth_canal():
    sec = 6.0
    n = int(round(sec * SR))
    rng = np.random.default_rng(3003)

    def layer(band_lo, band_hi, tilt, res, weight, lo, hi, depth, sines=()):
        base = lambda f: _bp_gain(f, band_lo, band_hi, 2, tilt=tilt)
        if res is not None:
            rf, rq, rm = res
            gain = lambda f: base(f) * (1.0 - rm + rm * _res_gain(f, rf, rq))
        else:
            gain = base
        noise = _shaped_noise(n, rng, gain)
        env = _periodic_env(n, sec, rng, lo, hi, depth, sines)
        return noise * env * weight

    # Constant canal body + three water-lapping bands (each with its own slow swell pattern).
    bed = np.zeros(n)
    bed += layer(170.0, 950.0, 1.00, None, 0.46, 0.25, 1.0, 0.24, [(1, 0.06, 1.20)])
    bed += layer(130.0, 540.0, 0.70, (320.0, 1.0, 0.35), 0.78, 0.28, 1.25, 0.62, [(1, 0.14, 0.40), (2, 0.06, 2.00)])
    bed += layer(350.0, 1100.0, 0.70, None, 0.50, 0.42, 1.60, 0.62, [(1, 0.10, 2.60), (2, 0.08, 4.10)])
    bed += layer(700.0, 1850.0, 0.80, None, 0.21, 0.50, 1.90, 0.56, [(2, 0.10, 1.00), (3, 0.07, 3.30)])
    # Soft breeze and a whisper of air; everything is rolled off before it can sound hissy.
    bed += layer(320.0, 1900.0, 1.10, None, 0.34, 0.25, 1.0, 0.30, [(1, 0.10, 3.00), (2, 0.05, 1.20)])
    bed += layer(1700.0, 3600.0, 0.90, None, 0.04, 0.30, 1.30, 0.32, [])
    bed_rms = float(np.sqrt(np.mean(bed * bed)))

    detail = np.zeros(n)

    # Water drips ("plip" ... tiny surface reflection ... fainter second echo).
    drip_specs = [
        (0.92, 620.0, 990.0, 0.085, 0.026, 1.00),
        (2.18, 540.0, 860.0, 0.080, 0.028, 0.82),
        (3.48, 700.0, 1130.0, 0.075, 0.022, 0.90),
        (4.62, 580.0, 900.0, 0.088, 0.028, 0.72),
        (5.52, 660.0, 1030.0, 0.075, 0.023, 0.86),
    ]
    for when, flo, fhi, dur, tau, lvl in drip_specs:
        s = _water_plip(flo, fhi, dur, tau) * (lvl * 0.92 * bed_rms)
        _add_wrapped(detail, s, when)
        _add_wrapped(detail, s * 0.24, when + 0.085)
        _add_wrapped(detail, s * 0.08, when + 0.170)

    # Very faint distant birds: two short soft phrases, low-passed and echoed like far bank reverb.
    def bird_phrase(notes, buf_sec):
        buf = np.zeros(int(round(buf_sec * SR)))
        for start, dur, fa, fb, fc, lvl, thz, tdep in notes:
            s = _bird_chirp(dur, fa, fb, fc, thz, tdep)
            i0 = int(round(start * SR))
            buf[i0:i0 + s.size] += s * lvl
        buf = _circ_filter(buf, lambda f: _lp_gain(f, 3400.0, 2))
        out = buf.copy()
        for delay, g in ((0.16, 0.30), (0.31, 0.11), (0.47, 0.04)):
            d = int(round(delay * SR))
            out[d:] += buf[:out.size - d] * g
        return out

    ph_a = bird_phrase([
        (0.000, 0.115, 2550.0, 3050.0, 2620.0, 1.00, 38.0, 0.018),
        (0.155, 0.085, 2850.0, 3250.0, 2780.0, 0.80, 42.0, 0.015),
        (0.275, 0.135, 2600.0, 2950.0, 2380.0, 0.88, 34.0, 0.020),
    ], 1.00)
    ph_b = bird_phrase([
        (0.000, 0.120, 2320.0, 2740.0, 2420.0, 0.85, 30.0, 0.012),
        (0.170, 0.100, 2660.0, 3020.0, 2600.0, 0.90, 36.0, 0.015),
    ], 0.90)
    for phr, when in ((ph_a, 1.22), (ph_b, 4.30)):
        phr = phr / float(np.max(np.abs(phr))) * (0.50 * bed_rms)   # ~-24 dBFS: distant
        _add_wrapped(detail, phr, when)

    mix = bed + detail
    mix = _soft_ceiling(mix, crest=3.0)
    return _finalize(mix, -10.0, loop=True)


# ============================================================================
# 5. oar_loop.wav - two gentle wooden-oar strokes per 3.2 s loop, peak -9 dBFS
# ============================================================================

def synth_oar():
    sec = 3.2
    n = int(round(sec * SR))
    rng = np.random.default_rng(4004)

    # Quiet, slow-breathing water bed that ties the two strokes together (periodic).
    bed = _shaped_noise(n, rng, lambda f: _bp_gain(f, 240.0, 1500.0, 2, tilt=0.8))
    bed *= _periodic_env(n, sec, rng, 0.30, 1.60, 0.30, [(1, 0.08, 1.50), (2, 0.05, 0.20)])
    bed *= 0.085

    strokes = np.zeros(n)
    accents = np.zeros(n)

    for si, t0 in enumerate((0.42, 2.02)):            # exactly 1.6 s apart
        rs = np.random.default_rng(4100 + si * 31)
        D = 0.36                                       # each swish lasts ~0.36 s
        L = int(round(D * SR))

        # Swish = warm low whoosh + mid body + a little airy spray, peaking early and trailing off.
        lo = _shaped_noise(L, rs, lambda f: _bp_gain(f, 150.0, 700.0, 2, tilt=0.55)
                                          * (0.55 + 0.45 * _res_gain(f, 320.0, 1.0)))
        mid = _shaped_noise(L, rs, lambda f: _bp_gain(f, 380.0, 1350.0, 2, tilt=0.65))
        hi = _shaped_noise(L, rs, lambda f: _bp_gain(f, 950.0, 2900.0, 2, tilt=0.50))
        stroke = (1.00 * lo * _soft_swell(D, 0.42)
                  + 0.52 * mid * _soft_swell(D, 0.36)
                  + 0.23 * hi * _soft_swell(D, 0.28))
        stroke /= float(np.max(np.abs(stroke)))
        gain = 1.0 if si == 0 else 0.92
        _add_wrapped(strokes, stroke * gain, t0)

        # Trailing wash draining off the blade.
        Lt = int(round(0.70 * SR))
        tw = _time(Lt)
        tenv = _smooth_step(tw / 0.07) * np.exp(-tw / 0.17)
        tenv *= 0.5 + 0.5 * np.cos(np.pi * np.clip((tw - 0.54) / 0.16, 0.0, 1.0))
        trail = _shaped_noise(Lt, rs, lambda f: _bp_gain(f, 200.0, 950.0, 2, tilt=0.75)) * tenv
        trail *= 0.085 / float(np.max(np.abs(trail)))
        _add_wrapped(strokes, trail, t0 + 0.30)

        # Soft wooden knock of the oar in the thole just before the blade bites the water.
        Lw = int(round(0.16 * SR))
        tw2 = _time(Lw)
        wood = (1.00 * np.sin(2 * np.pi * 212.0 * tw2) * np.exp(-tw2 / 0.030)
                + 0.55 * np.sin(2 * np.pi * 430.0 * tw2 + 0.70) * np.exp(-tw2 / 0.020)
                + 0.28 * np.sin(2 * np.pi * 760.0 * tw2 + 1.30) * np.exp(-tw2 / 0.012))
        wood *= (1.0 - np.exp(-tw2 / 0.0035))
        wood *= 0.5 + 0.5 * np.cos(np.pi * np.clip((tw2 - 0.09) / 0.06, 0.0, 1.0))
        wood *= 0.10 / float(np.max(np.abs(wood)))
        _add_wrapped(accents, wood, t0 - 0.06)

        # Small droplet / bubble accent just after the peak of each stroke.
        pitch = 1.0 if si == 0 else 1.05
        timing = 1.0 if si == 0 else 0.97
        for dt, flo, fhi, dur, tau, lvl in (
            (0.200, 640.0, 1020.0, 0.070, 0.026, 0.26),
            (0.285, 900.0, 1420.0, 0.050, 0.018, 0.14),
            (0.360, 520.0, 820.0, 0.075, 0.028, 0.09),
        ):
            b = _water_plip(flo * pitch, fhi * pitch, dur, tau) * (lvl * gain)
            _add_wrapped(accents, b, t0 + dt * timing)

    mix = bed + strokes + accents
    return _finalize(mix, -9.0, loop=True)


# ============================================================================
# 6. chime.wav - warm soft C-pentatonic arrival chime, 1.8 s one-shot, peak -8 dBFS
# ============================================================================

def synth_chime():
    sec = 1.8
    n = int(round(sec * SR))
    rng = np.random.default_rng(5005)
    dry = np.zeros(n)

    # C major pentatonic: C5, E5, G5, A5 ascending, with a quiet octave-below body on each note.
    notes = [(0.00, 523.251, 1.00), (0.17, 659.255, 0.90), (0.34, 783.991, 0.86), (0.54, 880.000, 0.80)]
    # (partial ratio, amplitude, decay-time scale); upper partials are gently inharmonic and die faster.
    partials = [(1.00, 1.000, 1.00), (2.00, 0.300, 0.52), (3.01, 0.110, 0.30),
                (4.12, 0.065, 0.20), (5.43, 0.030, 0.12)]
    tau0 = 0.56
    for start, freq, amp in notes:
        i0 = int(round(start * SR))
        length = n - i0
        tt = _time(length)
        note = np.zeros(length)
        for ratio, pa, ts in partials:
            f = freq * ratio
            tau_p = tau0 * ts
            for det_cents, vg in ((-1.4, 0.55), (1.4, 0.45)):      # slow warm beating
                fv = f * (2.0 ** (det_cents / 1200.0))
                ph = rng.uniform(0.0, 2.0 * np.pi)
                note += (pa * vg * np.sin(2.0 * np.pi * fv * tt + ph)
                         * np.exp(-tt / tau_p) * (1.0 - np.exp(-tt / 0.0045)))
        note += (0.20 * np.sin(2.0 * np.pi * (freq * 0.5) * tt + 0.4)
                 * np.exp(-tt / (tau0 * 1.05)) * (1.0 - np.exp(-tt / 0.008)))
        dry[i0:i0 + length] += amp * note

    # Small warm "hall" tail: decaying band-limited noise IR plus a few early reflections.
    ir_rng = np.random.default_rng(5006)
    ir_len = int(round(1.15 * SR))
    ti = _time(ir_len)
    late = _shaped_noise(ir_len, ir_rng, lambda f: _bp_gain(f, 260.0, 3400.0, 2, tilt=1.0))
    late *= (1.0 - np.exp(-ti / 0.014)) * np.exp(-ti / 0.26) * np.clip((1.15 - ti) / 0.18, 0.0, 1.0)
    ir = late.copy()
    for ms, g in ((23.0, 0.13), (41.0, -0.09), (67.0, 0.07), (95.0, -0.05), (131.0, 0.035)):
        ir[int(round(ms * 0.001 * SR))] += g * float(np.sqrt(np.mean(late * late))) * 1.5
    ir /= float(np.sqrt(np.sum(ir * ir)))      # unit energy -> wet level is predictable
    wet = _fft_convolve(dry, ir, n)
    mix = dry + 0.22 * wet

    return _finalize(mix, -8.0, loop=False, fade_in=0.002, fade_out=0.30)


# ============================================================================
# 7. ui_click.wav - very soft wooden tick, 0.12 s one-shot, peak -12 dBFS
# ============================================================================

def synth_click():
    sec = 0.12
    n = int(round(sec * SR))
    tt = _time(n)
    rng = np.random.default_rng(6006)

    # Damped wooden resonances: low "thock", mid wood body, small bright tick.
    modes = [(250.0, 0.28, 0.028), (720.0, 1.00, 0.014),
             (1280.0, 0.50, 0.009), (2150.0, 0.22, 0.0055), (3300.0, 0.09, 0.0035)]
    tone = np.zeros(n)
    for f, a, tau in modes:
        tone += a * np.sin(2.0 * np.pi * f * tt + 0.35 * a) * np.exp(-tt / tau)
    tone *= (1.0 - np.exp(-tt / 0.0011))
    tone /= float(np.max(np.abs(tone)))

    # Tiny band-limited contact noise for the "tick".
    burst = _shaped_noise(n, rng, lambda f: _bp_gain(f, 650.0, 3600.0, 2, tilt=0.6))
    burst *= (1.0 - np.exp(-tt / 0.0008)) * np.exp(-tt / 0.0035)
    burst /= float(np.max(np.abs(burst)))

    mix = tone + 0.32 * burst
    return _finalize(mix, -12.0, loop=False, fade_in=0.001, fade_out=0.03)


# ============================================================================
# WAV writing, read-back self-check, CLI
# ============================================================================

BUILDERS = {
    "engine_loop.wav": synth_engine,
    "road_loop.wav": synth_road,
    "horn.wav": synth_horn,
    "canal_ambience.wav": synth_canal,
    "oar_loop.wav": synth_oar,
    "chime.wav": synth_chime,
    "ui_click.wav": synth_click,
}


def write_wav16(path, samples):
    """Write float samples in [-1, 1] as 16-bit little-endian PCM mono WAV."""
    pcm = np.rint(np.clip(samples, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return pcm


def _band_fraction(x, lo, hi=None):
    """Fraction of AC energy in [lo, hi) Hz."""
    power = np.abs(np.fft.rfft(x)) ** 2
    f = _freqs(x.size)
    mask = f >= lo
    if hi is not None:
        mask &= f < hi
    total = float(power[1:].sum())
    return float(power[mask].sum() / total) if total > 0 else 0.0


def check_wav(path, track):
    """Read one WAV back from disk, validate it, and return (ok, report_line, problems)."""
    fname, asset, loop, sec, peak_target, _purpose = track
    problems = []

    with wave.open(str(path), "rb") as w:
        comp = w.getcomptype()
        channels = w.getnchannels()
        width = w.getsampwidth()
        rate = w.getframerate()
        nframes = w.getnframes()
        raw = w.readframes(nframes)

    if comp != "NONE":
        problems.append("compression type %r (expected PCM)" % (comp,))
    if channels != 1:
        problems.append("channels=%d (expected 1)" % channels)
    if width != 2:
        problems.append("sample width=%d bytes (expected 2)" % width)
    if rate != SR:
        problems.append("rate=%d (expected %d)" % (rate, SR))
    expected_frames = int(round(sec * SR))
    if nframes != expected_frames:
        problems.append("frames=%d (expected %d)" % (nframes, expected_frames))
    if len(raw) != nframes * 2:
        problems.append("payload size %d != frames*2" % len(raw))

    pcm = np.frombuffer(raw, dtype="<i2")
    x = pcm.astype(np.float64) / 32768.0
    peak = float(np.max(np.abs(x)))
    rms = float(np.sqrt(np.mean(x * x)))
    dc = float(x.mean())
    peak_db, rms_db, dc_db = _db(peak), _db(rms), _db(abs(dc))
    clip = int(np.count_nonzero(np.abs(pcm.astype(np.int32)) >= 32767))

    if abs(peak_db - peak_target) > 0.25:
        problems.append("peak %.2f dBFS misses target %.1f dBFS by > 0.25 dB" % (peak_db, peak_target))
    if dc_db > -60.0:
        problems.append("DC offset %.1f dBFS is above -60 dBFS" % dc_db)
    if clip:
        problems.append("%d clipped samples" % clip)

    if loop:
        d = np.diff(x)
        step_rms = float(np.sqrt(np.mean(d * d)))
        step_max = float(np.max(np.abs(d)))
        seam = float(abs(x[0] - x[-1]))
        seam_ratio = seam / max(step_rms, 1e-12)
        extra = "seam=%.2fx-step-rms(jump %.5f, max-step %.5f)" % (seam_ratio, seam, step_max)
        if seam > step_max:
            problems.append("loop boundary step %.6f exceeds the largest in-loop step %.6f" % (seam, step_max))
        if seam_ratio > 2.0:
            problems.append("loop boundary step is %.2fx the RMS sample step" % seam_ratio)
    else:
        extra = "ends=(%.1e,%.1e) tail10ms=%.1fdBFS" % (x[0], x[-1], _db(float(np.sqrt(np.mean(x[-int(0.01 * SR):] ** 2)))))
        if abs(float(x[0])) > 1e-6 or abs(float(x[-1])) > 1e-6:
            problems.append("one-shot does not start/end at zero")
        tail_rms_db = _db(float(np.sqrt(np.mean(x[-int(0.01 * SR):] ** 2))))
        if tail_rms_db > -50.0:
            problems.append("last 10 ms tail is %.1f dBFS (expected fade to silence)" % tail_rms_db)

    # A few character checks that keep the intended tone / balance from silently drifting.
    if fname == "engine_loop.wav":
        lf = _band_fraction(x, 10.0, 300.0)
        hf = _band_fraction(x, 2000.0)
        extra += " LF<300Hz=%.0f%% >2kHz=%.3f%%" % (100.0 * lf, 100.0 * hf)
        if lf < 0.70:
            problems.append("engine low-end share %.0f%% < 70%%" % (100.0 * lf))
        if hf > 0.02:
            problems.append("engine energy above 2 kHz is %.2f%% (harsh)" % (100.0 * hf))
    elif fname == "road_loop.wav":
        lf = _band_fraction(x, 20.0, 500.0)
        hf = _band_fraction(x, 4000.0)
        extra += " LF<500Hz=%.0f%% >4kHz=%.3f%%" % (100.0 * lf, 100.0 * hf)
        if lf < 0.50:
            problems.append("road low-end share %.0f%% < 50%%" % (100.0 * lf))
        if hf > 0.01:
            problems.append("road energy above 4 kHz is %.2f%% (harsh)" % (100.0 * hf))
    elif fname == "canal_ambience.wav":
        hf = _band_fraction(x, 4000.0)
        mid = _band_fraction(x, 150.0, 2500.0)
        extra += " 150-2500Hz=%.0f%% >4kHz=%.3f%%" % (100.0 * mid, 100.0 * hf)
        if hf > 0.005:
            problems.append("canal energy above 4 kHz is %.3f%% (expected < 0.5%%)" % (100.0 * hf))
    elif fname == "horn.wav":
        lf = _band_fraction(x, 250.0, 2500.0)
        extra += " 250-2500Hz=%.0f%%" % (100.0 * lf)
        if lf < 0.60:
            problems.append("horn mid-band share %.0f%% < 60%%" % (100.0 * lf))
    elif fname == "oar_loop.wav":
        lf = _band_fraction(x, 120.0, 3200.0)
        extra += " 120-3200Hz=%.0f%%" % (100.0 * lf)
        if lf < 0.85:
            problems.append("oar in-band share %.0f%% < 85%%" % (100.0 * lf))
    elif fname == "chime.wav":
        lf = _band_fraction(x, 150.0, 6000.0)
        extra += " 150-6000Hz=%.0f%%" % (100.0 * lf)
        if lf < 0.90:
            problems.append("chime in-band share %.0f%% < 90%%" % (100.0 * lf))
    elif fname == "ui_click.wav":
        first = int(0.025 * SR)
        e0 = float(np.sum(x[:first] ** 2))
        e1 = float(np.sum(x[first:] ** 2))
        extra += " first25ms=%.1f%% of energy" % (100.0 * e0 / max(e0 + e1, 1e-15))
        if e0 / max(e0 + e1, 1e-15) < 0.85:
            problems.append("click is not front-loaded (first 25 ms has < 85%% of its energy)")

    ok = not problems
    line = "  %-18s %-9s %-4s dur=%6.3fs peak=%6.2fdBFS rms=%7.2fdBFS dc=%7.1fdBFS clip=%d | %s | %s" % (
        fname, asset, "loop" if loop else "shot", nframes / float(rate), peak_db, rms_db, dc_db, clip, extra,
        "PASS" if ok else "FAIL",
    )
    return ok, line, problems


def main():
    t_all = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("make_audio: Shanhai procedural audio (numpy %s, python %s)" % (np.__version__, sys.version.split()[0]))
    print("  repo root : %s" % ROOT)
    print("  output dir: %s" % OUT_DIR)
    print("  format    : 16-bit PCM mono WAV, %d Hz; deterministic fixed seeds" % SR)

    for track in TRACKS:
        fname, asset, loop, sec, peak_db, _purpose = track
        t0 = time.time()
        samples = BUILDERS[fname]()
        path = OUT_DIR / fname
        write_wav16(path, samples)
        print("  wrote %-18s %7d bytes  %6.2fs  (target: %.1f s, peak %.1f dBFS, %s)" % (
            fname, path.stat().st_size, time.time() - t0, sec, peak_db, "loop" if loop else "one-shot"))

    print("Self-check (all values measured from the 16-bit WAVs read back from disk):")
    all_ok = True
    total_bytes = 0
    for track in TRACKS:
        path = OUT_DIR / track[0]
        if not path.is_file():
            print("  %-18s MISSING" % track[0])
            all_ok = False
            continue
        total_bytes += path.stat().st_size
        ok, line, problems = check_wav(path, track)
        print(line)
        for p in problems:
            print("      -> %s" % p)
        all_ok = all_ok and ok

    if total_bytes > 1_600_000:
        print("  total size %d bytes exceeds the 1.6 MB budget" % total_bytes)
        all_ok = False
    print("  total: %d WAVs, %d bytes (%.2f MiB), %.1f s runtime" % (
        len(TRACKS), total_bytes, total_bytes / (1024.0 * 1024.0), time.time() - t_all))

    if all_ok:
        print("SELF-CHECK PASSED: %d/%d files OK" % (len(TRACKS), len(TRACKS)))
        print("Next: unreal/scripts/import_audio.py (UE editor-python) -> /Game/Shanhai/Audio")
        return 0
    print("SELF-CHECK FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
