"""Small animated title illustrations in a shared 600 x 180 design space."""
import math

STYLES = ("signal", "growth", "orbit")
STEPS = 24


def draw(d, style, frame, left, top, scale, ink, muted):
    t = frame / STEPS
    width = max(2, round(5 * scale))

    def point(x, y):
        return left + x * scale, top + y * scale

    if style == "signal":
        for i in range(40):
            h = 8 + 68 * abs(math.sin(i * .17) * math.cos(i * .47 - t * math.tau))
            x = 7 + 15 * i
            d.line([point(x, 90 - h), point(x, 90 + h)], ink, width)
    elif style == "growth":
        for i, height in enumerate([45, 70, 56, 106, 130, 165]):
            x = 100 * i
            h = height * min(1, max(.02, t * 2 - i * .2))
            d.rectangle([point(x, 175 - h), point(x + 78, 175)], ink if i == 5 else muted)
    elif style == "orbit":
        for r in (62, 155, 270):
            b = r * .29
            d.ellipse([point(300-r, 90-b), point(300+r, 90+b)], outline=muted, width=width)
            angle = math.tau * t + r
            x, y = 300 + r * math.cos(angle), 90 + b * math.sin(angle)
            d.ellipse([point(x-10, y-10), point(x+10, y+10)], ink)
        d.ellipse([point(286, 76), point(314, 104)], ink)
