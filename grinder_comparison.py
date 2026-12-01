"""Build a level-matched listening exercise with FFmpeg, NumPy, and reference stems."""
import argparse
import hashlib
import json
import subprocess
import time
import wave
from pathlib import Path

import numpy as np

RATE = 48000


def convert(ffmpeg, arguments, data=None, cwd=None):
    command = [ffmpeg, "-hide_banner", "-loglevel", "error", *arguments]
    return subprocess.run(command, input=data, stdout=subprocess.PIPE, check=True, cwd=cwd).stdout


def decode(ffmpeg, path):
    raw = convert(ffmpeg, ["-i", str(path), "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"])
    return np.frombuffer(raw, dtype="<f4").astype(float)


def rms(samples):
    return float(np.sqrt(np.mean(np.square(samples))))


def db(ratio):
    return float(20 * np.log10(max(ratio, 1e-12)))


def write_wav(path, samples):
    assert np.max(np.abs(samples)) < 1
    with wave.open(str(path), "wb") as audio:
        audio.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        audio.writeframes(np.rint(samples * 32767).astype("<i2").tobytes())


def align(reference, processed):
    # A known clean stem lets the test align the wet path before parallel blending.
    span = 3 * RATE
    start = RATE
    a, b = reference[start:start+span], processed[start:start+span]
    size = 1 << (2 * span - 1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(b, size) * np.conj(np.fft.rfft(a, size)), size)
    delays = np.arange(-2400, 2401)
    lag = int(delays[np.argmax(corr[delays % size])])
    result = np.zeros_like(reference)
    lo = max(0, -lag)
    hi = min(len(reference), len(processed) - lag)
    result[lo:hi] = processed[lo+lag:hi+lag]
    return result, lag


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input_dir", type=Path, help="Contains speech.ogg, grinder.mp3, std.rnnn")
    ap.add_argument("output_dir", type=Path)
    ap.add_argument("--ffmpeg", default="ffmpeg")
    args = ap.parse_args()
    src, out = args.input_dir.resolve(), args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    speech = decode(args.ffmpeg, src / "speech.ogg")[:8*RATE]
    noise = decode(args.ffmpeg, src / "grinder.mp3")[3*RATE:13*RATE]
    if len(speech) != 8*RATE or len(noise) != 10*RATE:
        raise ValueError("Source excerpt is too short for this exercise")
    voice = np.zeros_like(noise)
    voice[RATE:9*RATE] = speech
    voiced = slice(RATE,9*RATE)
    noise *= rms(speech) / rms(noise[voiced])
    gain = 0.65 / np.max(np.abs(voice + noise))
    voice *= gain
    dry = voice + gain * noise
    start = time.perf_counter()
    raw = convert(args.ffmpeg, ["-f","f32le","-ac","1","-ar",str(RATE),"-i","-",
                  "-af","arnndn=m=std.rnnn","-f","f32le","-"], dry.astype("<f4").tobytes(), src)
    wall = time.perf_counter() - start
    wet, lag = align(voice, np.frombuffer(raw,dtype="<f4"))
    versions = {"original": dry, "blend-50": (dry + wet)/2, "full-pass": wet}
    # Equal RMS over the same eight seconds. A quieter render must not win by default.
    versions = {name: x * rms(dry[voiced]) / rms(x[voiced]) for name,x in versions.items()}
    versions["voice-reference"] = voice
    gain = min(1.0, 0.95 / max(np.max(np.abs(x)) for x in versions.values()))
    report = {"sample_rate": RATE, "seconds": 10, "speech_window_s": [1,9],
              "input_speech_noise_ratio_db": db(rms(voice[voiced])/rms((dry-voice)[voiced])),
              "wet_alignment_samples": lag, "filter_wall_seconds": wall,
              "ffmpeg": convert(args.ffmpeg,["-version"]).decode().splitlines()[0],
              "inputs_sha256": {k:hashlib.sha256((src/k).read_bytes()).hexdigest()
                                for k in ["speech.ogg","grinder.mp3","std.rnnn"]}, "versions":{}}
    for name,x in versions.items():
        audio = x * gain
        write_wav(out / (name + ".wav"),audio)
        report["versions"][name] = {
            "speech_window_dbfs":db(rms(audio[voiced])),
            "noise_only_dbfs":db(rms(audio[RATE//4:3*RATE//4])),
            "peak_dbfs":db(np.max(np.abs(audio)))}
    (out/"measurement.json").write_text(json.dumps(report, indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
