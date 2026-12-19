# ai-newsroom

**How a daily AI news show is built, plus a small version you can run yourself.**

Toolpuro Labs publishes [AI Morning News](https://www.youtube.com/@ToolpuroLabs) every day. Research,
writing, narration, graphics and rendering are done by AI agents on GitHub Actions. A human approves
every change to the system. This repository explains how that works and contains a small, clean
re-implementation of its core ideas. It is not a copy of the production code.

<p>
  <img src="docs/media/demo.gif" width="560" alt="Landscape sample: list items light up as the narrator says them">
  <img src="docs/media/demo-portrait.gif" width="158" alt="Portrait sample: a number appears as it is spoken">
</p>

*The sample edition in both formats. Each item appears on the word that introduces it.*

## Quick start (about a minute, no API keys)

```bash
git clone https://github.com/toolpuro/ai-newsroom && cd ai-newsroom
sudo apt install ffmpeg            # macOS: brew install ffmpeg
pip install -r requirements.txt    # just Pillow
python -m newsroom build examples/sample-edition.json --out out
```

You get `out/sample-0001-landscape.mp4` (1920×1080) and `out/sample-0001-portrait.mp4` (1080×1920).
This quick run uses estimated timings and silent audio, so you can test everything in seconds.

**With real narration** (local, free, Python 3.10–3.12):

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
   missing or repeated anchor stops the build instead of guessing, so the graphics cannot drift
   away from what is being said.
5. **Rendering** draws one still whenever the picture changes and lets FFmpeg hold it, which makes
   it fast on a 2-core machine. Long-form and Shorts are equal citizens.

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
