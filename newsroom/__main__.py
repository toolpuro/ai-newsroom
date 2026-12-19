"""Command line: python -m newsroom build examples/sample-edition.json --out out/"""
import argparse
import json
import os
import sys
import time

from . import contract, render, storyboard, tts


def build(args):
    t0 = time.time()
    edition = contract.validate(contract.load(args.edition))
    os.makedirs(args.out, exist_ok=True)
    name = edition["edition"]
    wav = os.path.join(args.out, f"{name}.wav")
    words_path = os.path.join(args.out, f"{name}.words.json")
    text = contract.narration_text(edition)
    print(f"1/3 narration ({args.tts}) …", flush=True)
    timings, duration = tts.synthesize(text, wav, words_path, backend=args.tts)
    print(f"    {len(timings)} words, {duration:.1f} s")
    sb = storyboard.build(edition, timings, duration)
    with open(os.path.join(args.out, f"{name}.storyboard.json"), "w", encoding="utf-8") as fh:
        json.dump(sb, fh, indent=1, ensure_ascii=False)
    print(f"2/3 storyboard: {len(sb['scenes'])} scenes, {len(sb['captions'])} caption phrases")
    formats = ["landscape", "portrait"] if args.format == "both" else [args.format]
    for fmt in formats:
        out = os.path.join(args.out, f"{name}-{fmt}.mp4")
        r = render.render(edition, sb, timings, wav, out, fmt, os.path.join(args.out, f"frames-{fmt}"))
        print(f"3/3 {fmt}: {out} ({r['stills']} stills)")
    print(f"done in {time.time() - t0:.1f} s")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="newsroom", description="Build a news video from an editorial JSON file.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="check an editorial file against the contract")
    v.add_argument("edition")
    b = sub.add_parser("build", help="narrate, storyboard and render")
    b.add_argument("edition")
    b.add_argument("--out", default="out")
    b.add_argument("--tts", choices=["estimate", "kokoro"], default="estimate")
    b.add_argument("--format", choices=["landscape", "portrait", "both"], default="both")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "validate":
            contract.validate(contract.load(a.edition))
            print("OK")
        else:
            build(a)
    except (contract.ContractError, storyboard.StoryboardError) as e:
        print("FAILED\n" + "\n".join(f"  - {line}" for line in str(e).splitlines()), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
