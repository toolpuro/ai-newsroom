# Third-party software

Nothing third-party is bundled in this repository. These are installed separately.
Checked by hand for each release. The CI licence job checks the base install.

| Component | Version | Licence | Needed for |
|---|---|---|---|
| Pillow | 13.0.0 | MIT-CMU (HPND) | Drawing stills (always) |
| FFmpeg | system package | LGPL-2.1+ / GPL (depends on the build) | Encoding (always) |
| Inter font | system package `fonts-inter` | SIL OFL 1.1 | Text (falls back to DejaVu Sans) |
| kokoro | 0.7.16 | Apache-2.0 | `--tts kokoro` only |
| Kokoro-82M weights | downloaded on first use | Apache-2.0 | `--tts kokoro` only |
| PyTorch 2.8.0, transformers 4.57.6, misaki, numpy, scipy | via kokoro | BSD / Apache-2.0 / MIT | `--tts kokoro` only |
| espeak-ng | system package | GPL-3.0 | Pronouncing unknown words with `--tts kokoro` |

espeak-ng (GPL) is used only as a separate system program by the optional TTS step and is not
distributed with this code.
