"""Render a storyboard to MP4 with Pillow and FFmpeg. CPU only, no browser, no paid services.

The picture only changes when something happens (a scene starts, an item or number appears, the
spoken word moves on), so the renderer draws one still per change and lets FFmpeg hold it for the
right duration. A three-minute episode renders in well under a minute on a 2-core runner.
"""
import os
import shutil
import subprocess

from . import motion
from PIL import Image, ImageDraw, ImageFont

FPS = 25
FORMATS = {"landscape": (1920, 1080), "portrait": (1080, 1920)}
BG, GRID, FG, DIM, ACCENT, FAINT = "#0b1426", "#13203a", "#f2f5fa", "#8a97ad", "#38d6f5", "#2a3a58"
FONT_CANDIDATES = {
    "bold": ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "regular": ["/usr/share/fonts/opentype/inter/Inter-Regular.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}


def _font(kind, size, _cache={}):
    key = (kind, size)
    if key not in _cache:
        for path in [os.environ.get(f"NEWSROOM_FONT_{kind.upper()}", "")] + FONT_CANDIDATES[kind]:
            if path and os.path.exists(path):
                _cache[key] = ImageFont.truetype(path, size)
                break
        else:
            _cache[key] = ImageFont.load_default(size)
    return _cache[key]


def _fit(draw, text, kind, size, width, minimum=12):
    """Largest font of `kind`, at most `size`, that fits `text` on one line within `width`."""
    while size > minimum and draw.textlength(text, font=_font(kind, size)) > width:
        size = int(size * 0.92)
    return _font(kind, size)


def _wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


class Canvas:
    def __init__(self, fmt, edition_title):
        self.W, self.H = FORMATS[fmt]
        self.portrait = fmt == "portrait"
        self.u = self.W / 1920 if not self.portrait else self.W / 1080 * 1.25
        self.edition_title = edition_title
        self.base = Image.new("RGB", (self.W, self.H), BG)
        d = ImageDraw.Draw(self.base)
        step = int(80 * self.u)
        for x in range(0, self.W, step):
            d.line([(x, 0), (x, self.H)], fill=GRID, width=1)
        for y in range(0, self.H, step):
            d.line([(0, y), (self.W, y)], fill=GRID, width=1)

    def s(self, v):
        return int(v * self.u)

    def frame(self, sb, state):
        scene_i, n_items, metric_on, cap_i, word_i, phase = state
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        scenes = sb["scenes"]
        sc = scenes[scene_i]
        mx = self.s(110) if not self.portrait else self.s(70)
        top = self.s(120) if not self.portrait else int(self.H * 0.14)

        # header + progress bar (one segment per scene)
        d.text((mx, self.s(48)), self.edition_title.upper(), font=_font("bold", self.s(26)), fill=DIM)
        seg_w = (self.W - 2 * mx) / len(scenes)
        for k in range(len(scenes)):
            x0 = mx + k * seg_w + 3
            d.rectangle([x0, self.s(92), x0 + seg_w - 6, self.s(92) + max(3, self.s(5))],
                        fill=ACCENT if k == scene_i else (DIM if k < scene_i else FAINT))

        # scene title
        tf = _font("bold", self.s(76 if sc["type"] in ("title", "end") else 62))
        y = top + self.s(40)
        for line in _wrap(d, sc["title"], tf, self.W - 2 * mx):
            d.text((mx, y), line, font=tf, fill=FG)
            y += self.s(88)
        if sc.get("subtitle"):
            sf = _font("regular", self.s(36))
            y += self.s(16)
            for line in _wrap(d, sc["subtitle"], sf, self.W - 2 * mx):
                d.text((mx, y + self.s(6)), line, font=sf, fill=DIM)
                y += self.s(48)
        y += self.s(50)

        if phase is not None and y + self.s(180) < self.H * .76:
            motion.draw(d, sc["illustration"], phase, mx, y, self.u, ACCENT, DIM)
        items = sc["items"]
        if sc["type"] == "bullets" or (sc["type"] == "timeline" and self.portrait):
            for k, it in enumerate(items):
                on = k < n_items
                latest = on and k == n_items - 1
                colour = (ACCENT if latest else FG) if on else FAINT
                box = self.s(22)
                if on:
                    d.rectangle([mx, y + self.s(14), mx + box, y + self.s(14) + box], fill=colour)
                else:
                    d.rectangle([mx, y + self.s(14), mx + box, y + self.s(14) + box], outline=FAINT, width=2)
                lf = _font("bold", self.s(46))
                d.text((mx + self.s(50), y), it["label"], font=lf, fill=colour)
                y += self.s(60)
                if it.get("detail"):
                    df = _font("regular", self.s(32))
                    for line in _wrap(d, it["detail"], df, self.W - 2 * mx - self.s(50)):
                        d.text((mx + self.s(50), y), line, font=df, fill=DIM if on else FAINT)
                        y += self.s(42)
                y += self.s(34)
        elif sc["type"] == "timeline":
            n = max(1, len(items))
            x_step = (self.W - 2 * mx) / n
            ly = y + self.s(60)
            d.line([(mx, ly), (self.W - mx, ly)], fill=FAINT, width=self.s(4))
            for k, it in enumerate(items):
                on = k < n_items
                cx = int(mx + x_step * (k + 0.5))
                r = self.s(16)
                colour = (ACCENT if k == n_items - 1 else FG) if on else FAINT
                d.ellipse([cx - r, ly - r, cx + r, ly + r], fill=colour if on else BG, outline=colour, width=3)
                lf = _font("bold", self.s(40))
                ty = ly + self.s(44)
                for line in _wrap(d, it["label"], lf, x_step - self.s(30)):
                    d.text((cx, ty), line, font=lf, fill=colour, anchor="ma")
                    ty += self.s(50)
                if it.get("detail"):
                    df = _font("regular", self.s(30))
                    for line in _wrap(d, it["detail"], df, x_step - self.s(30)):
                        d.text((cx, ty + self.s(6)), line, font=df, fill=DIM if on else FAINT, anchor="ma")
                        ty += self.s(40)
        elif sc["type"] == "metric":
            m = sc["metric"]
            prefix = {"approx": "≈ ", "over": "> ", "under": "< "}.get(m.get("qualifier", "exact"), "")
            text = f"{prefix}{m['value']}"
            mf = _fit(d, text, "bold", self.s(220 if not self.portrait else 200), self.W - 2 * mx)
            d.text((mx, y), text, font=mf, fill=ACCENT if metric_on else FAINT)
            cy = y + int(mf.size * 1.15)
            if m.get("unit"):
                uf = _fit(d, m["unit"], "bold", self.s(64), self.W - 2 * mx)
                d.text((mx, cy), m["unit"], font=uf, fill=FG if metric_on else FAINT)
                cy += int(uf.size * 1.5)
            if m.get("caption"):
                cf = _font("regular", self.s(40))
                for line in _wrap(d, m["caption"], cf, self.W - 2 * mx):
                    d.text((mx, cy), line, font=cf, fill=DIM if metric_on else FAINT)
                    cy += self.s(52)

        if sc.get("source_name"):
            d.text((mx, int(self.H * (0.66 if self.portrait else 0.80))), f"Source: {sc['source_name']}",
                   font=_font("regular", self.s(28)), fill=DIM)

        # captions: current phrase, spoken word in accent; above the Shorts UI on portrait
        if cap_i is not None:
            cap = sb["captions"][cap_i]
            words = cap["words"]
            cf = _fit(d, " ".join(words), "bold", self.s(52 if not self.portrait else 46), self.W - 2 * mx - self.s(40))
            widths = [d.textlength(w + " ", font=cf) for w in words]
            total = sum(widths)
            cy = int(self.H * (0.72 if self.portrait else 0.88))
            pad = self.s(18)
            x = (self.W - total) / 2
            d.rounded_rectangle([x - pad, cy - pad, x + total + pad - widths[-1] + d.textlength(words[-1], font=cf),
                                 cy + self.s(62) + pad], radius=self.s(14), fill="#060c18")
            for k, w in enumerate(words):
                d.text((x, cy), w, font=cf, fill=ACCENT if cap["first"] + k == word_i else FG)
                x += widths[k]
        d.text((self.W - mx, self.s(48)), "ai-newsroom sample", font=_font("regular", self.s(24)), fill=FAINT, anchor="ra")
        return img


def _state_at(sb, timings, t):
    scenes = sb["scenes"]
    si = max(k for k, s in enumerate(scenes) if s["start"] <= t)
    sc = scenes[si]
    n_items = sum(1 for it in sc["items"] if it["start"] <= t)
    metric_on = sc["type"] == "metric" and sc["metric"]["start"] <= t
    cap_i = next((k for k, c in enumerate(sb["captions"]) if c["start"] <= t < c["end"] + 0.25), None)
    word_i = next((k for k in range(len(timings) - 1, -1, -1) if timings[k]["start"] <= t), None)
    if cap_i is None:
        word_i = None
    phase = None
    if sc.get("illustration") in motion.STYLES:
        phase = min(motion.STEPS, int((t - sc["start"]) * 12))
    return (si, n_items, metric_on, cap_i, word_i, phase)


def render(edition, sb, timings, wav, out_path, fmt="landscape", workdir=None):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required (apt install ffmpeg)")
    workdir = workdir or out_path + ".frames"
    os.makedirs(workdir, exist_ok=True)
    canvas = Canvas(fmt, edition["title"])
    times = {0.0, sb["duration"]}
    for sc in sb["scenes"]:
        times.add(sc["start"])
        if sc.get("illustration") in motion.STYLES:
            times.update(sc["start"] + k / 12 for k in range(1, motion.STEPS + 1))
        times.update(it["start"] for it in sc["items"])
        if sc["type"] == "metric":
            times.add(sc["metric"]["start"])
    for c in sb["captions"]:
        times.update((c["start"], c["end"] + 0.25))
    times.update(t["start"] for t in timings)
    # quantise to frames so every still lasts a whole number of frames
    ticks = sorted({round(t * FPS) for t in times if 0 <= t <= sb["duration"]})
    entries, last_state = [], None
    for a, b in zip(ticks, ticks[1:]):
        state = _state_at(sb, timings, (a + 0.5) / FPS)
        if state == last_state:
            entries[-1][1] += b - a
            continue
        name = f"f{len(entries):05d}.png"
        canvas.frame(sb, state).save(os.path.join(workdir, name))
        entries.append([name, b - a])
        last_state = state
    lst = os.path.join(workdir, "list.txt")
    with open(lst, "w") as fh:
        for name, frames in entries:
            fh.write(f"file '{name}'\nduration {frames / FPS:.4f}\n")
        fh.write(f"file '{entries[-1][0]}'\n")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
           "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
           "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
    return {"stills": len(entries), "path": out_path}
