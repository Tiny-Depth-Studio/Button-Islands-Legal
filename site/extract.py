"""Copy the in-game guide, in every game language, into site/data/guide.json.

The guide pages (player_guide_<code>.html) show the same topics, in the same order and with the same text as the
Guide panel of the game. The game repository is the source:

  Assets/_Game/Data/Guide/GuideConfig.asset            topic order
  .../LocalizationSystem/Scripts/Utils/Tables/ExpansionTextTable.cs
                                                       English: table.Add(GameTextKeys.GuideTopicName("<id>"), "...")
  .../LocalizationSystem/Scripts/Utils/Translations/*.cs
                                                       every other language: table.AddTranslation(Id,
                                                       GameTextKeys.GuideTopicName("<id>"), "..."). A translation
                                                       class may be split over several files (partial class); its
                                                       language is the "const Language Id = Language.<Name>" of
                                                       whichever part holds it
  .../HotkeySystem/Scripts/Core/KeyTextArguments.cs    which key fills each {n} of a topic body: an input binding
                                                       (.../InputSystem/Scripts/Core/InputService.cs) or a hotkey
                                                       (Assets/_Game/Data/Config/HotkeyConfig.asset)

Keys are written as on a QWERTY keyboard, the game's own fallback label. Bodies are split into paragraphs at new
lines. A language that misses a topic, a translation file without a known language, a placeholder without a key and
rich text tags all fail the run, so a page never mixes two languages or shows raw markup.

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
SYSTEMS = os.path.join("Assets", "_Game", "Scripts", "Systems")
UTILS = os.path.join(SYSTEMS, "LocalizationSystem", "Scripts", "Utils")
ENGLISH = os.path.join(UTILS, "Tables", "ExpansionTextTable.cs")
TRANSLATIONS = os.path.join(UTILS, "Translations")
KEY_ARGUMENTS = os.path.join(SYSTEMS, "HotkeySystem", "Scripts", "Core", "KeyTextArguments.cs")
HOTKEY_ACTIONS = os.path.join(SYSTEMS, "HotkeySystem", "Data", "Enums", "HotkeyAction.cs")
HOTKEY_CONFIG = os.path.join("Assets", "_Game", "Data", "Config", "HotkeyConfig.asset")
INPUT_SERVICE = os.path.join(SYSTEMS, "InputSystem", "Scripts", "Core", "InputService.cs")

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
CLASS = re.compile(r"\bstatic (?:partial )?class (\w+)")
LANGUAGE = re.compile(r"\bconst Language Id = Language\.(\w+);")
PLACEHOLDER = re.compile(r"\{(\d+)\}")
MARKUP = re.compile(r"</?[a-zA-Z#][^>]*>|\{\d")

# Values of the Input System's Key enum that the game may bind: letters, digits, function keys.
KEYS = {15 + index: letter for index, letter in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
KEYS.update({41 + index: digit for index, digit in enumerate("1234567890")})
KEYS.update({94 + index: "F{0}".format(index + 1) for index in range(12)})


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


def read(game, *path):
    return io.open(os.path.join(game, *path), encoding="utf-8-sig").read()


def topic_ids(game):
    return re.findall(r"^  - id: (\S+)\s*$", read(game, CONFIG), re.M)


def input_keys(game):
    """InputKeyBinding name -> key label, from the first keyboard binding of its action (and composite part)."""
    text = read(game, INPUT_SERVICE)
    keys = {}
    for binding, action, part in re.findall(
            r'InputKeyBinding\.(\w+) => FindKeyboardKey\((\w+), (?:null|"(\w+)")\)', text):
        if part:
            block = re.search(re.escape(action) + r"\.AddCompositeBinding\([^;]*;", text)
            match = block and re.search(r'\.With\("' + part + r'", "<Keyboard>/(\w+)"\)', block.group(0), re.I)
        else:
            match = re.search(re.escape(action) + r' = \w+\.AddAction\([^;]*"<Keyboard>/(\w+)"\);', text)
        if match:
            keys[binding] = match.group(1).upper()
    return keys


def hotkeys(game):
    """HotkeyAction name -> key label, from the first binding of the action in HotkeyConfig.asset."""
    names = {int(value): name for name, value in re.findall(r"(\w+) = (\d+)", read(game, HOTKEY_ACTIONS))}
    keys = {}
    for action, key in re.findall(r"^  - action: (\d+)\s*\n\s+key: (\d+)\s*$", read(game, HOTKEY_CONFIG), re.M):
        if int(key) in KEYS:
            keys.setdefault(names.get(int(action)), KEYS[int(key)])
    return keys


def key_arguments(game):
    """Topic id -> the key labels behind {0}, {1}, ... of its body."""
    sources = {"Input": input_keys(game), "Hotkey": hotkeys(game)}
    result = {}
    for topic, block in re.findall(
            r'\[GameTextKeys\.GuideTopicBody\("([a-z0-9_]+)"\)\] = (?:Plain|Highlighted)\((.*?)\)\s*(?:,\s*\[|\};)',
            read(game, KEY_ARGUMENTS).replace("[GameTextKeys.", "[[GameTextKeys."), re.S):
        labels = []
        for source, name in re.findall(r"From(Input|Hotkey)\((?:InputKeyBinding|HotkeyAction)\.(\w+)\)", block):
            if name not in sources[source]:
                raise SystemExit("Guide topic '{0}' names the key of {1}, which has no known binding.".format(topic, name))
            labels.append(sources[source][name])
        result[topic] = labels
    return result


def fill_keys(text, labels, where):
    used = {int(index) for index in PLACEHOLDER.findall(text)}
    if used != set(range(len(labels))):
        raise SystemExit("{0}: placeholders {1} do not match its {2} keys.".format(where, sorted(used), len(labels)))
    text = PLACEHOLDER.sub(lambda match: labels[int(match.group(1))], text)
    if MARKUP.search(text):
        raise SystemExit("{0} holds markup: {1}".format(where, MARKUP.search(text).group(0)))
    return text


def entries(text, texts):
    for kind, topic, literal in ENTRY.findall(text):
        texts[(topic, kind)] = unescape(literal)


def all_texts(game):
    result = {"en": {}}
    entries(read(game, ENGLISH), result["en"])
    classes = {}
    for path in sorted(glob.glob(os.path.join(game, TRANSLATIONS, "*.cs"))):
        text = read(path)
        match = CLASS.search(text)
        if not match:
            raise SystemExit("{0} holds no translation class.".format(os.path.basename(path)))
        classes.setdefault(match.group(1), []).append(text)
    for name, parts in sorted(classes.items()):
        match = LANGUAGE.search("\n".join(parts))
        if not match or match.group(1) not in CODES:
            raise SystemExit("{0} names no language this site knows.".format(name))
        for text in parts:
            entries(text, result.setdefault(CODES[match.group(1)], {}))
    missing = sorted(set(CODES.values()) - set(result))
    if missing:
        raise SystemExit("No translation of the game for: {0}.".format(", ".join(missing)))
    return result


def main():
    game = find_game(sys.argv)
    ids = topic_ids(game)
    if not ids:
        raise SystemExit("GuideConfig lists no topics.")
    arguments = key_arguments(game)
    languages = {}
    for code, texts in all_texts(game).items():
        topics = []
        for topic_id in ids:
            name, body = texts.get((topic_id, "Name")), texts.get((topic_id, "Body"))
            if not name or not body:
                raise SystemExit("Guide topic '{0}' has no {1} text.".format(topic_id, code))
            where = "Guide topic '{0}' ({1})".format(topic_id, code)
            name = fill_keys(name, [], where)
            body = fill_keys(body, arguments.get(topic_id, []), where)
            topics.append({"id": topic_id, "name": name,
                           "paragraphs": [line.strip() for line in body.split("\n") if line.strip()]})
        languages[code] = topics
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(
        json.dumps({"order": ids, "languages": languages}, ensure_ascii=False, indent=1) + "\n")
    print("guide.json: {0} topics in {1} languages".format(len(ids), len(languages)))


if __name__ == "__main__":
    main()
