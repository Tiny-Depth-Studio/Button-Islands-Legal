"""Copy the in-game guide, in every game language, into site/data/guide.json.

The guide pages (player_guide_<code>.html) show the same topics, in the same order and with the same text as the
Guide panel of the game. The game repository is the source:

  Assets/_Game/Data/Guide/GuideConfig.asset            topic order
  .../LocalizationSystem/Scripts/Utils/Tables/ExpansionTextTable.cs
                                                       English: table.Add(GameTextKeys.GuideTopicName("<id>"), "...")
  .../LocalizationSystem/Scripts/Utils/Translations/*.cs
                                                       every other language: table.AddTranslation(Id,
                                                       GameTextKeys.GuideTopicName("<id>"), "..."), the file's
                                                       language in "const Language Id = Language.<Name>"

Bodies are split into paragraphs at new lines. A language that misses a topic fails the run, so a page never mixes
two languages.

Run:  python site/extract.py [path to the game repository]
Without a path it looks for the sibling checkout Button-Islands-Game. Reads local files only.
"""

import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "data", "guide.json")
SIBLINGS = ["Button-Islands-Game"]
CONFIG = os.path.join("Assets", "_Game", "Data", "Guide", "GuideConfig.asset")
UTILS = os.path.join("Assets", "_Game", "Scripts", "Systems", "LocalizationSystem", "Scripts", "Utils")
ENGLISH = os.path.join(UTILS, "Tables", "ExpansionTextTable.cs")
TRANSLATIONS = os.path.join(UTILS, "Translations")

# Language enum of the game -> language code of the studio's sites.
CODES = {
    "Turkish": "tr", "French": "fr", "Italian": "it", "German": "de", "Spanish": "es", "SpanishLatinAmerica": "es_la",
    "Portuguese": "pt", "PortugueseBrazil": "pt_br", "Dutch": "nl", "Danish": "da", "Norwegian": "no",
    "Swedish": "sv", "Finnish": "fi", "Polish": "pl", "Czech": "cs", "Hungarian": "hu", "Romanian": "ro",
    "Bulgarian": "bg", "Greek": "el", "Russian": "ru", "Ukrainian": "uk", "ChineseSimplified": "zh_hans",
    "ChineseTraditional": "zh_hant", "Japanese": "ja", "Korean": "ko", "Thai": "th", "Vietnamese": "vi",
    "Indonesian": "id", "Malay": "ms", "Arabic": "ar",
}

STRING = r'"((?:[^"\\]|\\.)*)"'
ENTRY = re.compile(r'GameTextKeys\.GuideTopic(Name|Body)\("([a-z0-9_]+)"\),\s*' + STRING)


def find_game(argv):
    if len(argv) > 1:
        return os.path.abspath(argv[1])
    for name in SIBLINGS:
        path = os.path.join(os.path.dirname(ROOT), name)
        if os.path.exists(os.path.join(path, CONFIG)):
            return path
    raise SystemExit("Game repository not found; pass its path.")


def unescape(literal):
    return json.loads('"' + literal.replace("\\'", "'") + '"')


def topic_ids(game):
    text = io.open(os.path.join(game, CONFIG), encoding="utf-8").read()
    return re.findall(r"^  - id: (\S+)\s*$", text, re.M)


def entries(path, texts):
    for kind, topic, literal in ENTRY.findall(io.open(path, encoding="utf-8-sig").read()):
        texts[(topic, kind)] = unescape(literal)


def all_texts(game):
    result = {"en": {}}
    entries(os.path.join(game, ENGLISH), result["en"])
    for path in sorted(glob.glob(os.path.join(game, TRANSLATIONS, "*.cs"))):
        match = re.search(r"const Language Id = Language\.(\w+);", io.open(path, encoding="utf-8-sig").read())
        if not match or match.group(1) not in CODES:
            continue
        entries(path, result.setdefault(CODES[match.group(1)], {}))
    return result


def main():
    game = find_game(sys.argv)
    ids = topic_ids(game)
    if not ids:
        raise SystemExit("GuideConfig lists no topics.")
    languages = {}
    for code, texts in all_texts(game).items():
        topics = []
        for topic_id in ids:
            name, body = texts.get((topic_id, "Name")), texts.get((topic_id, "Body"))
            if not name or not body:
                raise SystemExit("Guide topic '{0}' has no {1} text.".format(topic_id, code))
            topics.append({"id": topic_id, "name": name,
                           "paragraphs": [line.strip() for line in body.split("\n") if line.strip()]})
        languages[code] = topics
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(
        json.dumps({"order": ids, "languages": languages}, ensure_ascii=False, indent=1) + "\n")
    print("guide.json: {0} topics in {1} languages".format(len(ids), len(languages)))


if __name__ == "__main__":
    main()
