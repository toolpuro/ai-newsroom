# ai-newsroom

**Turn one script into two captioned videos.** Use a recording or generate speech locally. A phrase in the script cues each graphic, so you can change the narration without editing a video timeline.

[Download the 9.6-second narrated demo](docs/media/listen.mp4?raw=true) · [See the script](examples/ai-news.json) · [Watch the production show](https://www.youtube.com/@ToolpuroLabs/videos)

The downloadable preview uses FFmpeg's Flite SLT voice with estimated word times within each sentence. The GitHub demo uses Kokoro. Both are synthetic voices.

<p>
  <img src="docs/media/demo.gif" width="560" alt="Landscape sample: list items light up as the narrator says them">
  <img src="docs/media/demo-portrait.gif" width="158" alt="Portrait sample: a number appears as it is spoken">
</p>

*Above, the longer sample edition in landscape and portrait. Both videos contain the full script.*

## Try it on GitHub

1. Fork this repository and open **Actions** in your fork. Enable workflows if prompted.
2. Select **Generate demo video → Run workflow** on the default branch and choose a script.
3. When the run finishes, open **Artifacts → sample-edition** and extract the ZIP for both MP4s and the timing files.

No API keys or local installation needed. The workflow downloads a speech model and uses your Actions allowance. Artifacts expire after 14 days. The existing Monday schedule renders the longer sample when scheduled workflows are enabled. Keep private recordings off public forks.

| Script | What to try |
|---|---|
| [AI news](examples/ai-news.json) | Change the headline above a moving waveform |
| [Business briefing](examples/business.json) | Adapt a fictional delivery report with decorative bars |
| [Science lesson](examples/lesson.json) | Explain orbital motion with a stylised illustration |
| [Full walkthrough](examples/sample-edition.json) | Time a number, list and timeline to a script |

## Run locally

Use Python 3.12 and FFmpeg with libx264. Install FFmpeg with `sudo apt install ffmpeg` on Ubuntu or `brew install ffmpeg` on macOS.

```bash
git clone https://github.com/toolpuro/ai-newsroom
cd ai-newsroom
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m newsroom build examples/lesson.json --out out
```

**Windows PowerShell** with Git and Python 3.12 installed

```powershell
winget install --id Gyan.FFmpeg -e
# Reopen PowerShell after installation
ffmpeg -version
git clone https://github.com/toolpuro/ai-newsroom
cd ai-newsroom
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m newsroom build examples/lesson.json --out out
```

Open `out/lesson-landscape.mp4` (1920×1080) and `out/lesson-portrait.mp4` (1080×1920). The default preview is silent. On Windows use the same virtual environment executable for the commands below.

## Bring your own voice

Read the script's segments in order and save the complete recording outside the output directory.

```bash
python -m newsroom build examples/lesson.json --audio voice.wav --out out
```

WAV and MP3 work with FFmpeg. Without timestamps, the renderer estimates timing by word length across the recording. Pauses can cause drift. For precise cues add `--timings voice.words.json` with one entry per word in script order, in seconds. Example for the two words “A satellite”

```json
{"words":[{"word":"A","start":0.1,"end":0.2},{"word":"satellite","start":0.2,"end":0.9}]}
```

Use the generated `.words.json` as a template. Supply actual times from your editor or aligner and choose a fresh output folder. The tool checks word order and time ranges. It does not transcribe recordings.

## Generate speech locally

Use Python 3.12 and install espeak-ng first.

```bash
pip install -r requirements-tts.txt
python -m newsroom build examples/sample-edition.json --tts kokoro --out out
```

Narration comes from [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), an open-weight
speech model released under Apache-2.0. It runs on a normal CPU. The model is downloaded once.

## How it works

```
editorial.json ──► validate ──► narration + word timings ──► storyboard ──► MP4 (16:9 and 9:16)
   (AI writer)     (contract)      (Kokoro or estimate)       (anchors)     (Pillow + FFmpeg)
```

1. **One editorial file** is the only thing an AI writer produces: stories, sources, the narration
   script and the scenes. Everything after it is ordinary, deterministic code.
2. **Validation** checks the file against a [contract](docs/CONTRACT.md) and lists every problem at
   once. Sources must be HTTPS. Every scene is tied to an *anchor*, a phrase that must appear
   exactly once in the narration.
3. **Narration** produces audio plus a start and end time for every word.
4. **Storyboard.** Each scene, list item and number appears at the moment its anchor is spoken. A
   missing or repeated anchor stops the build instead of guessing, which helps keep graphics from drifting
   away from what is being said.
5. **Rendering** draws one still whenever the picture changes and lets FFmpeg hold it, which makes
   it fast on a 2-core machine. Animated titles add up to 24 frames over two seconds.

Try breaking it: change an anchor in `examples/sample-edition.json` and run
`python -m newsroom validate examples/sample-edition.json`.

## Read more

- [Architecture of the real show](docs/ARCHITECTURE.md): agents, checkpoints, safety rules
- [Editorial contract](docs/CONTRACT.md): the JSON format
- [Lessons learned](docs/LESSONS.md): what broke in the first weeks, and the fix
- [Working with several AI agents](docs/agent-workflow/README.md): templates for roles, task handoff and reports

## Limits

- This is a teaching-size pipeline: five scene types, simple graphics, no research step, no publishing.
- `--tts kokoro` was written against kokoro 0.7.16. Hyphenated words may get interpolated timings.
- Estimate mode is for testing; its audio is silent.

## Licence

Code: [Apache-2.0](LICENSE). Documentation and sample files: [CC BY 4.0](LICENSE-docs.md). The
Toolpuro name, the show and its host character are not covered ([TRADEMARKS.md](TRADEMARKS.md)).
Dependencies: [THIRD-PARTY.md](THIRD-PARTY.md). This repository does not use Remotion.

## Troubleshooting

- **No sound?** Choose `--audio` or `--tts kokoro`. The basic install produces silence.
- **Anchor error?** Run `python -m newsroom validate examples/lesson.json`. Use a phrase that occurs once and keep list entries in spoken order.
- **Unexpected fonts?** Set `NEWSROOM_FONT_REGULAR` and `NEWSROOM_FONT_BOLD` to local font file paths.
- **Want to change the title animation?** Set the title scene's `illustration` to `signal`, `growth` or `orbit`. Remove the field for a still. Keep titles short to leave room for motion.
- **How does this relate to Toolpuro Labs?** This is a standalone implementation of ideas from AI Morning News. The production show uses a separate renderer and automated distribution.

[Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)
