"""Copy the in-game guide into site/data/guide.json.

The guide page (guide.html) shows the same topics, in the same order and with
the same English text as the Guide panel of the game. The game repository is
the source: its GuideConfig asset holds the topic order, and the localization
source Tools/Localization/expansion.json holds the English names and bodies
(keys game.guide.<id>.name and game.guide.<id>.body, paragraphs split at new
lines). Run this after the guide changes in the game, then build the site.

Run:  python site/guide_export.py [path to the game repository]
Without a path it looks for a sibling checkout named Button-Islands-Game or
Clicker-Button-Game. Reads local files only.
"""

import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "data", "guide.json")
SIBLINGS = ["Button-Islands-Game", "Clicker-Button-Game"]
CONFIG = os.path.join("Assets", "_Game", "Data", "Guide", "GuideConfig.asset")
TEXTS = os.path.join("Tools", "Localization", "expansion.json")


def find_game(argv):
    if len(argv) > 1:
        return os.path.abspath(argv[1])
    for name in SIBLINGS:
        path = os.path.join(os.path.dirname(ROOT), name)
        if os.path.exists(os.path.join(path, CONFIG)):
            return path
    raise SystemExit("Game repository not found; pass its path.")


def topic_ids(game):
    text = io.open(os.path.join(game, CONFIG), encoding="utf-8").read()
    return re.findall(r"^  - id: (\S+)\s*$", text, re.M)


def english_texts(game):
    data = json.load(io.open(os.path.join(game, TEXTS), encoding="utf-8"))
    pattern = re.compile(r'^GameTextKeys\.GuideTopic(Name|Body)\("([a-z0-9_]+)"\)$')
    texts = {}
    for entry in data["entries"]:
        match = pattern.match(entry.get("expr", ""))
        if match:
            texts[(match.group(2), match.group(1))] = entry["en"]
    return texts


def main():
    game = find_game(sys.argv)
    texts = english_texts(game)
    topics = []
    for topic_id in topic_ids(game):
        name = texts.get((topic_id, "Name"))
        body = texts.get((topic_id, "Body"))
        if not name or not body:
            raise SystemExit("Guide topic '{0}' has no English text.".format(topic_id))
        topics.append({
            "id": topic_id,
            "name": name,
            "paragraphs": [line for line in body.split("\n") if line.strip()],
        })
    if not topics:
        raise SystemExit("GuideConfig lists no topics.")
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(
        json.dumps({"topics": topics}, ensure_ascii=False, indent=2) + "\n")
    print("guide.json: {0} topics".format(len(topics)))


if __name__ == "__main__":
    main()
