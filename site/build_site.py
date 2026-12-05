"""Render the Button Islands site: the landing page in every game language, the player guides and 404.html.

Pages and layout come from site/game_site.py, the same file on every Tiny Depth Studio game site; this script only
gathers Button Islands' data:

  site/data/steam.json          store state, release date, platforms, genres, store art, screenshots, trailer and
                                the Steam announcements (written by site/steam.py; images stay on Steam's CDN).
                                Before the store page is public there is no steam.json and site/data/prelaunch.json
                                stands in.
  site/data/store_text.json     the store page's short description and feature list per language
                                (written by site/store_text.py from the marketing repository)
  site/data/guide.json          the in-game guide in every game language (written by site/extract.py)
  site/data/i18n/common.json    page text every studio site shares, in every language

Steam announcements are in English only, so the updates section shows on the English page. English is index.html;
every other language is <code>/index.html. The guides are player_guide_<code>.html. The two legal pages are written
by hand with their own inline stylesheet; every build re-pins its hash in their Content-Security-Policy.

Run:  python site/steam.py && python site/build_site.py
"""

import base64
import datetime
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import game_site
import i18n
import landing_style
from i18n import esc

DATA = os.path.join(HERE, "data", "steam.json")
PRELAUNCH = os.path.join(HERE, "data", "prelaunch.json")
SITE_URL = "https://tiny-depth-studio.github.io/Button-Islands-Legal/"
LEGAL_PAGES = ["privacy-policy.html", "terms-of-service.html"]
STEAM_IMAGE_HOSTS = [
    "https://shared.akamai.steamstatic.com",
    "https://cdn.akamai.steamstatic.com",
    "https://shared.fastly.steamstatic.com",
    "https://shared.cloudflare.steamstatic.com",
]


def load(name):
    return json.load(io.open(os.path.join(HERE, "data", name), encoding="utf-8"))


def load_data():
    expected = json.load(io.open(PRELAUNCH, encoding="utf-8"))
    if not os.path.exists(DATA):
        return expected
    data = json.load(io.open(DATA, encoding="utf-8"))
    data["app"]["store_live"] = True
    if data["app"].get("name") != expected["app"]["name"]:
        data["app"]["name"] = expected["app"]["name"]
        data["app"]["header_image"] = ""
        data["news"] = []
        data["trailer"] = None
    return data


def stamp_legal_pages():
    """Re-pin the policy hash on the hand-written legal pages.

    Their stylesheet is edited by hand, and a stale hash would silently drop all
    styling, so every build recomputes it from the page's own <style> block.
    """
    for name in LEGAL_PAGES:
        path = os.path.join(ROOT, name)
        text = io.open(path, encoding="utf-8").read()
        css = re.search(r"<style>(.*?)</style>", text, re.S).group(1)
        digest = base64.b64encode(hashlib.sha256(css.encode("utf-8")).digest()).decode("ascii")
        policy = "; ".join([
            "default-src 'none'",
            "style-src 'sha256-{0}'".format(digest),
            "base-uri 'none'",
            "form-action 'none'",
            "upgrade-insecure-requests",
        ])
        stamped, count = re.subn(
            r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*(">)',
            lambda match: match.group(1) + policy + match.group(2), text, count=1)
        if count != 1:
            raise ValueError("{0} has no Content-Security-Policy meta tag".format(name))
        if stamped != text:
            io.open(path, "w", encoding="utf-8", newline="\n").write(stamped)


def coming_soon(app):
    release = game_site.parse_release(app.get("release_date"))
    return not (release and release[0] == "day" and release[1] <= datetime.date.today())


def media(data):
    tiles = []
    if data.get("trailer"):
        tiles.append({"thumb": data["trailer"]["thumb"], "full": data["app"]["store_url"], "trailer": True})
    tiles += [{"thumb": shot["thumb"], "full": shot["full"]} for shot in data.get("screenshots", [])]
    return tiles


def guide_sections(topics):
    sections = []
    for topic in topics:
        paragraphs = "\n      ".join("<p>{0}</p>".format(esc(line)) for line in topic["paragraphs"])
        sections.append({"id": topic["id"], "title": esc(topic["name"]), "html": paragraphs})
    return sections


def main():
    data = load_data()
    app = data["app"]
    guide = load("guide.json")["languages"]
    common = load(os.path.join("i18n", "common.json"))
    codes = [language["code"] for language in common["languages"]]
    site = i18n.Site(HERE, codes)
    guide_codes = [code for code in codes if code in guide]
    guide_site = i18n.Site(HERE, guide_codes)
    live = bool(app.get("store_live"))
    header = app.get("header_image") or ""
    if not header:
        raise SystemExit("no store art yet: add a header image before building the pre-launch page")
    news = [{"title": item["title"], "summary": item["excerpt"], "date": item["date"], "url": item["url"]}
            for item in sorted(data.get("news") or [], key=lambda item: item["date"], reverse=True)]
    game = {
        "name": "Button Islands",
        "slug": "button-islands",
        "root": ROOT,
        "site_url": SITE_URL,
        "site": site,
        "guide_site": guide_site,
        "guide_codes": guide_codes,
        "store": {
            "url": app["store_url"],
            "live": live,
            "free": bool(app.get("is_free")),
            "coming_soon": coming_soon(app),
            "release": app.get("release_date", ""),
            "platforms": app.get("platforms", []),
            "genres": app.get("genres", []),
            "discussions": "https://steamcommunity.com/app/{0}/discussions/".format(app["id"]) if live else "",
        },
        "header": header,
        "image_hosts": STEAM_IMAGE_HOSTS,
        "chips": [],
        "store_text": load("store_text.json")["button-islands"],
        "news": {"en": news},
        "news_hub": "https://steamcommunity.com/app/{0}/allnews/".format(app["id"]),
        "media": media(data),
    }
    game_site.build(game, landing_style.CSS)
    for code in guide_codes:
        text = guide_site.text(code)
        title = text("guide.title")
        page = game_site.guide_page(
            game, guide_site, code, "{0} - {1}".format(title, game["name"]),
            game["store_text"].get(code, game["store_text"]["en"])["short"], esc(title), "",
            guide_sections(guide[code]))
        i18n.write(ROOT, "player_guide_{0}.html".format(code), page)
    stamp_legal_pages()
    print("Button Islands ({0}): {1} landing pages, {2} guides, 404".format(
        "store" if live else "pre-launch", len(codes), len(guide_codes)))


if __name__ == "__main__":
    main()
