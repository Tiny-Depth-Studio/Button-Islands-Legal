"""Copy each game's Steam store text into site/data/store_text.json: the short description and the feature list.

The same file lives in all four site repositories. The source is the studio's marketing repository (a sibling
checkout, Tiny-Depth-Studio-Marketing), which holds the store text in every language Steam shows: the text players
already read on the store page, translated with the game. A game site keeps its own game's short description and
feature list; the studio site keeps the short description of every game, for its game cards.

  Button Islands, Pixel Glitch  <Game>/StoreText/<steam language>.txt: "#short" then the text; the feature list
                                is the last [list] block of the "#about" text.
  Clicker Ore                   ClickerOre/StoreText/StoreDescription_*_storepage.json (the newest): per Steam
                                language app[content][short_description] and the last [list] block of
                                app[content][about] (its first FEATURES_SHOWN items).

A feature item "[b]Title[/b] - text" becomes {"title", "text"}; an item whose bold part runs on into the sentence
becomes {"lead", "text"}; an item without bold text becomes {"text"}.

Run locally after the store text changes, then build the site:  python site/store_text.py [path to marketing repo]
Reads local files only. The workflows build from the committed store_text.json.
"""

import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "data", "store_text.json")
COMMON = os.path.join(HERE, "data", "i18n", "common.json")
MARKETING = "Tiny-Depth-Studio-Marketing"
FEATURES_SHOWN = 12

GAMES = {
    "clicker-ore": {"repo": "Clicker-Ore-Legal", "folder": "ClickerOre", "kind": "storepage"},
    "button-islands": {"repo": "Button-Islands-Legal", "folder": "ButtonIslands", "kind": "txt"},
    "pixel-glitch": {"repo": "Pixel-Glitch-Legal", "folder": "PixelGlitch", "kind": "txt"},
}
STUDIO_REPO = "tiny-depth-studio.github.io"

SEPARATORS = ("–", "—", "-", ":", "：")


def clean(text):
    text = re.sub(r"\[/?(?:i|u|strike|p|h\d)\]", "", text)
    text = re.sub(r"\[url=[^\]]*\]|\[/url\]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def capitalised(text):
    return text[:1].upper() + text[1:] if text else text


def feature(item):
    item = item.strip()
    match = re.match(r"^\[b\](.*?)\[/b\](.*)$", item, re.S)
    if not match:
        return {"text": clean(item)}
    bold, rest = clean(match.group(1)), clean(match.group(2))
    if not rest:
        return {"text": bold}
    if bold.endswith(SEPARATORS):
        return {"title": bold.rstrip("".join(SEPARATORS)).strip(), "text": capitalised(rest)}
    if rest.startswith(SEPARATORS):
        return {"title": bold, "text": capitalised(rest.lstrip("".join(SEPARATORS)).strip())}
    return {"lead": bold, "text": rest}


def feature_list(about, limit=None):
    blocks = re.findall(r"\[list\](.*?)\[/list\]", about, re.S)
    if not blocks:
        return []
    items = [part for part in re.split(r"\[\*\]", blocks[-1]) if part.strip()]
    return [feature(item) for item in items[:limit]]


def read_txt(path):
    text = io.open(path, encoding="utf-8").read().replace("\r\n", "\n")
    sections = dict(re.findall(r"^#(\w+)\n(.*?)(?=^#\w+\n|\Z)", text, re.M | re.S))
    return {"short": clean(sections.get("short", "")), "features": feature_list(sections.get("about", ""))}


def read_storepage(path):
    data = json.load(io.open(path, encoding="utf-8"))
    result = {}
    for steam, fields in data["languages"].items():
        result[steam] = {
            "short": clean(fields.get("app[content][short_description]", "")),
            "features": feature_list(fields.get("app[content][about]", ""), FEATURES_SHOWN),
        }
    return result


def game_texts(marketing, slug):
    spec = GAMES[slug]
    folder = os.path.join(marketing, spec["folder"], "StoreText")
    if spec["kind"] == "storepage":
        pages = sorted(glob.glob(os.path.join(folder, "StoreDescription_*_storepage.json")))
        if not pages:
            raise SystemExit("no storepage JSON in " + folder)
        return read_storepage(pages[-1])
    result = {}
    for path in glob.glob(os.path.join(folder, "*.txt")):
        result[os.path.splitext(os.path.basename(path))[0]] = read_txt(path)
    return result


def main():
    marketing = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(ROOT), MARKETING)
    if not os.path.isdir(marketing):
        raise SystemExit("Marketing repository not found; pass its path.")
    languages = json.load(io.open(COMMON, encoding="utf-8"))["languages"]
    repo = os.path.basename(ROOT)
    studio = repo == STUDIO_REPO
    slugs = list(GAMES) if studio else [slug for slug, spec in GAMES.items() if spec["repo"] == repo]
    if not slugs:
        raise SystemExit("unknown repository " + repo)
    out = {}
    for slug in slugs:
        texts = game_texts(marketing, slug)
        entry = {}
        for language in languages:
            text = texts.get(language["steam"])
            if not text or not text["short"]:
                continue
            entry[language["code"]] = {"short": text["short"]} if studio else text
        if "en" not in entry:
            raise SystemExit("{0}: no English store text".format(slug))
        out[slug] = entry
        print("{0}: {1} languages".format(slug, len(entry)))
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
