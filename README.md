# AI Post-Production

Listening exercises for *AI Post-Production: A Video Editor’s Guide to Getting More from the Footage You Have*. You can do the editorial comparison in any audio or video editor that plays WAV files.

## Reproduce the grinder comparison

Use Python 3.11, NumPy and an FFmpeg build with the `arnndn` filter. The test was run with FFmpeg 7.1. Verify your installation with `ffmpeg -h filter=arnndn`. Create a folder named `inputs` and save the following three downloads using the exact filenames below.

| Filename | Source |
|---|---|
| `speech.ogg` | [LibriSpeech excerpt hosted by librosa](https://librosa.org/data/audio/5703-47212-0000.ogg) |
| `grinder.mp3` | [Joseph Sardin’s hand-grinder recording](https://bigsoundbank.com/UPLOAD/mp3/0834.mp3) |
| `std.rnnn` | [Original Xiph RNNoise model in FFmpeg format](https://raw.githubusercontent.com/richardpl/arnndn-models/master/std.rnnn) |

```sh
python -m pip install numpy
python grinder_comparison.py inputs listening
```

Import `original.wav`, `blend-50.wav` and `full-pass.wav` from the output folder onto separate tracks. Start all three at the same time. Solo one track at a time. The opening second contains grinder alone. Listen through the second second and write down the first phrase you can understand. Reveal `voice-reference.wav` last. The report includes the input file checksums, estimated filter delay and measured levels.

Use `--ffmpeg` with the absolute path of the executable if FFmpeg is outside your command search path. Render time depends on the machine. All audio output is mono, 48 kHz, 16-bit PCM. The filter uses local computation.

## Credits

Garth Comira narrates *The Ashiel Mystery* in the [LibriSpeech collection](https://www.openslr.org/12/), distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The example excerpts, resamples, mixes and processes that recording. Joseph Sardin recorded [Coffee grinder #2](https://bigsoundbank.com/old-coffee-grinder-s0834.html), dedicated to the public domain under CC0. The [model converter’s repository](https://github.com/richardpl/arnndn-models) identifies the standard model as the one originally bundled with Xiph RNNoise. Download the model from the source above. The MIT license in this repository covers the companion code.
