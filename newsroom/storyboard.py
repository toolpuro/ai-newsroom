"""Storyboard: place every scene and item at the moment its anchor words are spoken.

An anchor is a short verbatim phrase from the narration. It must occur exactly once. The graphic
appears when the first anchor word starts. Nothing is placed by guesswork: a missing or repeated
anchor is an error, so a graphic can never drift away from what the narrator is saying.
"""
from .text import find_all, norm, norm_words


class StoryboardError(ValueError):
    pass


def _time_of(anchor, spoken, timings, where):
    hits = find_all(spoken, norm_words(anchor))
    if len(hits) != 1:
        raise StoryboardError(f"{where}: anchor \"{anchor}\" found {len(hits)} times in the timed narration")
    return timings[hits[0]]["start"]


def captions(timings, max_words=6, max_gap=0.6):
    """Short caption phrases: break after punctuation-sized pauses or `max_words` words."""
    phrases, cur = [], []
    for i, t in enumerate(timings):
        cur.append(i)
        nxt = timings[i + 1] if i + 1 < len(timings) else None
        if len(cur) >= max_words or nxt is None or nxt["start"] - t["end"] > max_gap * 0.5:
            phrases.append({"start": timings[cur[0]]["start"], "end": timings[cur[-1]]["end"],
                            "words": [timings[k]["word"] for k in cur], "first": cur[0]})
            cur = []
    return phrases


def build(edition, timings, duration):
    spoken = [norm(t["word"]) for t in timings]
    stories = {s["id"]: s for s in edition["stories"]}
    scenes = []
    for i, sc in enumerate(edition["scenes"]):
        where = f"scenes[{i}]"
        s = dict(sc, start=_time_of(sc["anchor"], spoken, timings, where))
        s["items"] = [dict(it, start=_time_of(it["anchor"], spoken, timings, f"{where}.items[{j}]"))
                      for j, it in enumerate(sc.get("items", []))]
        if sc["type"] == "metric":
            s["metric"] = dict(sc["metric"], start=_time_of(sc["metric"]["anchor"], spoken, timings, f"{where}.metric"))
        if sc.get("story") in stories:
            story = stories[sc["story"]]
            s["source_name"] = story["sources"][sc["source"]]["name"]
        scenes.append(s)
    order = sorted(range(len(scenes)), key=lambda k: scenes[k]["start"])
    if order != list(range(len(scenes))) or len({s["start"] for s in scenes}) != len(scenes):
        raise StoryboardError("scenes must be listed in the order they are spoken")
    scenes[0]["start"] = 0.0
    for a, b in zip(scenes, scenes[1:] + [None]):
        a["end"] = b["start"] if b else duration
        if a["type"] == "metric" and not a["start"] <= a["metric"]["start"] < a["end"]:
            raise StoryboardError("metric is spoken outside its scene")
        starts = [item["start"] for item in a["items"]]
        if starts != sorted(set(starts)):
            raise StoryboardError("items must follow spoken order with distinct anchors")
        for it in a["items"]:
            if not a["start"] <= it["start"] < a["end"]:
                raise StoryboardError(f"item \"{it['label']}\" is spoken outside its scene")
    return {"duration": duration, "scenes": scenes, "captions": captions(timings)}
