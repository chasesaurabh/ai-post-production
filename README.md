# AI Post-Production

Practice rushes, editable timelines and listening exercises for *AI Post-Production*.

## Read, cut and compare

Download **ai-post-production-practice-book-v1.0.1.zip** from the [first-edition companion release](https://github.com/chasesaurabh/ai-post-production/releases/tag/book-v1.0.1). Extract it before opening a project. Keep the folders inside `media-kit` together. The four reference films play in a normal media player. The timelines were rendered with Shotcut’s 26.11.15 engine on Windows. Split, Lift and Undo were also tested in the Shotcut 25.03.29 editor on Linux. This patch gives each use of a source clip its own editable instance.

| Chapters | Open or listen to |
| --- | --- |
| 1–4 | The rushes starter, `cue-sheet.json`, `interview-asr.json` and the two-voice comparison |
| 5–6 | The two one-minute profiles in `projects`, and `comparisons/selector-first-four.wav` |
| 7–10 | The grinder comparison and the sound-and-captions folder |
| 11–14 | Portrait crop comparisons, the rear-cup matte and the two C12 extensions |
| 15–18 | The two portrait cuts, the revised ending and the reference exports |

Use the image or sound itself first. These optional commands help check a disputed source time or find two similar answers. Run them from the extracted source directory, with the extracted `media-kit` alongside it.

```sh
python source_clock.py ../media-kit/rushes
python phrase_search.py ../media-kit/interview-asr.json ../media-kit/cue-sheet.json "blue cups on friday" "see from the door"
```

Python 3.10 or later runs both commands. The clock exercise also needs FFmpeg in your command search path, or the path to its executable supplied with `--ffmpeg`. The grinder exercise below uses NumPy and FFmpeg with the `arnndn` filter. The code license is MIT. Consult `MEDIA-RIGHTS.md` in the practice kit for the separate media terms and recording credits.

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
