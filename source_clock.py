"""Measure frame cadence and channel cancellation with the practice rushes. Python 3.10+."""
import argparse
from array import array
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import wave


def frame_signatures(executable, source, filters):
    command = [executable, "-hide_banner", "-loglevel", "error", "-i", str(source),
               "-an", "-vf", filters, "-c:v", "rawvideo", "-pix_fmt", "gray",
               "-f", "rawvideo", "pipe:1"]
    data = subprocess.check_output(command)
    size = 208 * 120
    if len(data) % size:
        raise ValueError("A partial picture was returned.")
    return [sha256(data[i:i+size]).hexdigest() for i in range(0, len(data), size)]


def measure(rushes, ffmpeg):
    shot = rushes / "C03-pour.mp4"
    original = frame_signatures(ffmpeg, shot, "scale=208:120,format=gray")
    conformed = frame_signatures(ffmpeg, shot, "scale=208:120,format=gray,fps=24")
    # Require unique source fingerprints before assigning a frame number to a match.
    if len(original) != len(set(original)):
        raise ValueError("Repeated source pictures make the frame identity ambiguous.")
    positions = {digest: index for index, digest in enumerate(original)}
    mapping = [positions[digest] for digest in conformed]
    with wave.open(str(rushes / "A01-counter-interview.wav"), "rb") as wav:
        rate, total = wav.getframerate(), wav.getnframes()
        if wav.getnchannels() != 1 or wav.getsampwidth() != 2:
            raise ValueError("Expected the mono 16-bit practice recording.")
        wav.setpos(3 * rate)
        samples = array("h", wav.readframes(rate))
    if sys.byteorder != "little":
        samples.byteswap()
    # Use a float mix so that negating -32768 cannot overflow a signed 16-bit integer.
    left = [value / 32768 for value in samples]
    inverted_right = [-value for value in left]
    mix = [(a+b)/2 for a, b in zip(left, inverted_right)]
    return {"shot": shot.name, "source_frames": len(original), "source_rate": 16,
            "output_frames": len(conformed), "output_rate": 24,
            "full_source_seconds": str(Fraction(len(original), 16)),
            "full_output_seconds": str(Fraction(len(conformed), 24)),
            "output_to_source_frame": mapping,
            "audio_rate": rate, "audio_sample_count": total,
            "cancellation_test_source_seconds": [3,4],
            "peak_left": max(map(abs,left)), "peak_inverted_right": max(map(abs,inverted_right)),
            "peak_equal_mix": max(map(abs,mix))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rushes", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    print(json.dumps(measure(args.rushes, args.ffmpeg), indent=2))
