# Contributing

Thanks for looking. This is an experimental, best-effort project run by one person with AI agents,
so replies can take a few days.

- **Issues:** bugs with the command you ran and its output, or ideas with a short use case.
- **Pull requests:** small and focused. `python -m unittest discover -s tests -t .` must pass, and
  both output formats must still render. Describe what you changed and what you did not test.
- **Scope:** teaching-size and dependency-light. New scene types and TTS backends are welcome;
  publishing integrations are out of scope.
- By contributing you agree that your code is licensed under Apache-2.0 and your documentation
  under CC BY 4.0.

Please don't include API keys, personal data or media you don't have the rights to.

## Reviewing a change

Run `python -m unittest discover -s tests -t . -v` with FFmpeg and ffprobe available. Check for skipped tests. For graphics, render `python -m newsroom build examples/lesson.json --out out` and inspect both layouts at the start, during motion and at the final caption. Include the commands and platform in your pull request. Use fictional data and synthetic or cleared audio in examples.
