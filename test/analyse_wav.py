"""Peak, RMS, first non-zero frame and spectral peak of WAV files.

Usage: analyse_wav.py <file.wav> ...
Also writes <file.wav>.npy: 48000 frames from the first non-zero frame.
"""

import sys
import wave

import numpy as np


def load(p):
    with wave.open(p) as w:
        n = w.getnframes()
        ch = w.getnchannels()
        sw = w.getsampwidth()
        raw = w.readframes(n)
        rate = w.getframerate()
    if sw == 2:
        a = np.frombuffer(raw, np.int16).astype(float) / 32768
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        a = (
            (
                b[:, 0].astype(np.int32)
                | (b[:, 1].astype(np.int32) << 8)
                | (b[:, 2].astype(np.int32) << 16)
            )
            << 8
            >> 8
        ) / 8388608.0
    elif sw == 4:
        a = np.frombuffer(raw, np.int32).astype(float) / 2**31
    else:
        raise wave.Error(f"{sw * 8}-bit samples are not supported")
    return a.reshape(-1, ch), rate


def load_any(p):
    # The wave module reads only PCM. soundfile reads the other formats (float).
    try:
        return load(p)
    except wave.Error:
        import soundfile as sf

        return sf.read(p)


def first_nonzero(a):
    nz = np.nonzero(abs(a[:, 0]) > 1e-4)[0]
    return nz[0] if len(nz) else None


def spectral_peak(a, sr, start):
    seg = a[start : start + 16384, 0] if start is not None else a[:16384, 0]
    sp = abs(np.fft.rfft(seg * np.hanning(len(seg))))
    f = np.fft.rfftfreq(len(seg), 1 / sr)
    return f[sp.argmax()]


def main():
    for p in sys.argv[1:]:
        a, sr = load_any(p)
        print(
            p.split("/")[-1], a.shape, sr, f"peak {abs(a).max():.3f} rms {(a**2).mean() ** 0.5:.4f}"
        )
        nz = first_nonzero(a)
        print(" first nonzero", nz)
        print(f" spectral peak Hz {spectral_peak(a, sr, nz):.1f}")
        if nz is not None:
            np.save(p + ".npy", a[nz : nz + 48000])


if __name__ == "__main__":
    main()
