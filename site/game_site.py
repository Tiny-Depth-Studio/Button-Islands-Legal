"""Pages every Tiny Depth Studio game site shares: the landing page in each language, the guide page shell, 404.

The same file lives in the three game site repositories (Clicker-Ore-Legal, Button-Islands-Legal,
Pixel-Glitch-Legal), so the three sites keep one layout and one markup; only the theme (site/landing_style.py, the
colours and the game's own touches) differs. A change here is copied to the other two repositories in the same
sitting. Each site's build_site.py gathers its game's data into a dict (see GAME_FIELDS) and calls build().

Landing page, top to bottom: top bar (name, section links, Steam button, language menu), hero (studio, name, store
short description, buttons, chips, store art), features (the store page's feature list), updates (Steam
announcements, in the languages the game has them in), screenshots, player guide (one tile per guide language),
legal (privacy policy and terms, English only, plus support links), footer.

English is the site root (index.html); every other language has its own folder (tr/index.html). Guide pages stay at
the site root as player_guide_<code>.html, the address the games open. Every page links assets/site.css (the base
stylesheet plus the game theme) and loads no script: the Content-Security-Policy allows the stylesheet and images
from this origin (and Steam's image CDN where a site uses it) only.
"""

import datetime
import os
import re

import i18n
from i18n import esc

STUDIO = "Tiny Depth Studio"
STUDIO_URL = "https://tiny-depth-studio.github.io/"
EMAIL = "tinydepthstudio@gmail.com"
NEWS_SHOWN = 4
NO_SPACE_LANGUAGES = ("ja", "zh_hans", "zh_hant")

GAME_FIELDS = """
  name, slug, root (repository root), site_url, site (i18n.Site of the landing languages)
  store: url, live, free, coming_soon, release (Steam's text), platforms, genres, discussions (url or "")
  header (920x430 store art, url or path), hero (background image, url or path; defaults to header)
  favicon (path or ""), image_hosts (extra img-src origins), chips (extra chip keys: controller, cloud, ...)
  store_text: {code: {short, features}}, news: {code: [{title, summary, date, url, lang}]}, news_hub (url)
    (lang: optional HTML language of an item's title and summary, for items not in the page's language)
  media: [{thumb, full, trailer}], guide_codes (languages with a player_guide_<code>.html page)
"""

MONTH_NAMES = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
               "november", "december"]


def css_policy(game):
    hosts = " ".join(["'self'"] + list(game.get("image_hosts", [])))
    return "; ".join([
        "default-src 'none'",
        "img-src " + hosts,
        "style-src 'self'",
        "base-uri 'none'",
        "form-action 'none'",
        "upgrade-insecure-requests",
    ])


def absolute(game, url):
    return url if url.startswith("https://") else game["site_url"] + url.lstrip("/")


def local(prefix, url):
    return url if url.startswith("https://") else prefix + url


# ---------- dates ----------

def parse_release(raw):
    """Steam's release text as ("day", date), ("month", year, month), ("year", year) or None."""
    raw = (raw or "").strip()
    for pattern in ("%d %b, %Y", "%d %b %Y", "%b %d, %Y", "%d %B %Y", "%B %d, %Y", "%Y-%m-%d"):
        try:
            return ("day", datetime.datetime.strptime(raw, pattern).date())
        except ValueError:
            pass
    match = re.match(r"^([A-Za-z]+)\.? (\d{4})$", raw)
    if match:
        name = match.group(1).lower()
        for index, month in enumerate(MONTH_NAMES, 1):
            if month.startswith(name[:3]) and month.startswith(name):
                return ("month", int(match.group(2)), index)
    match = re.match(r"^(\d{4})$", raw)
    if match:
        return ("year", int(match.group(1)))
    return None


def release_chip(text, store):
    release = parse_release(store.get("release"))
    if release is None:
        return ""
    if release[0] == "day":
        shown = text.date(release[1])
    elif release[0] == "month":
        shown = text.month_year(release[1], release[2])
    else:
        shown = str(release[1])
    key = "chip.release_date" if (store.get("coming_soon") or not store.get("live")) else "chip.released"
    return '<span class="chip">{0}</span>'.format(text.html(key, date=shown))


# ---------- shared pieces ----------

def head(game, language, title, description, prefix, canonical="", alternates="", og_type="website", robots=""):
    favicon = ""
    if game.get("favicon"):
        favicon = '<link rel="icon" type="image/png" href="{0}{1}">\n'.format(prefix, game["favicon"])
    lang = language.html if language else "en"
    direction = language.dir_attr if language else ""
    return """<!DOCTYPE html>
<html lang="{lang}"{dir}>
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{og_image}">
<meta property="og:type" content="{og_type}">
{robots}{canonical}{alternates}{favicon}<link rel="stylesheet" href="{prefix}assets/site.css">
</head>
<body>
""".format(lang=lang, dir=direction, csp=css_policy(game), title=esc(title), description=esc(description),
           og_image=esc(absolute(game, game["header"])), og_type=og_type,
           robots='<meta name="robots" content="noindex">\n' if robots else "",
           canonical='<link rel="canonical" href="{0}">\n'.format(esc(canonical)) if canonical else "",
           alternates=alternates, favicon=favicon, prefix=prefix)


def store_buttons(game, text):
    store = game["store"]
    if not store.get("live"):
        hero = '<span class="btn soon" aria-disabled="true">{0}</span>'.format(text.html("cta.soon"))
        top = '<span class="btn sm soon topbar-cta" aria-disabled="true">{0}</span>'.format(text.html("cta.soon_short"))
        return hero, top
    if store.get("free"):
        label = "cta.play_free"
    elif store.get("coming_soon"):
        label = "cta.wishlist"
    else:
        label = "cta.buy"
    url = esc(store["url"])
    return ('<a class="btn" href="{0}">{1}</a>'.format(url, text.html(label)),
            '<a class="btn sm topbar-cta" href="{0}">Steam</a>'.format(url))


def topbar(game, text, brand_href, nav, cta, menu):
    links = "".join('<a href="{0}">{1}</a>'.format(esc(href), esc(label)) for href, label in nav)
    return """<div class="topbar">
  <div class="topbar-inner">
    <a class="topbar-brand" href="{brand_href}"><span lang="en" translate="no">{name}</span></a>
    <nav class="topbar-nav" aria-label="{name}">{links}</nav>
    <div class="topbar-end">{cta}{menu}</div>
  </div>
</div>
""".format(brand_href=esc(brand_href), name=esc(game["name"]), links=links, cta=cta, menu=menu)


def footer(text, prefix, updated=None):
    year = datetime.date.today().year
    stamp = " · " + text.html("footer.updated", date=text.date(updated)) if updated else ""
    return """<div class="wrap">
  <footer class="site">
    <span>© {year} <a href="{studio_url}">{studio}</a> · <a href="mailto:{email}">{email}</a></span>
    <span><a href="{prefix}privacy-policy.html" hreflang="en">{privacy}</a> · <a href="{prefix}terms-of-service.html" hreflang="en">{terms}</a>{stamp}</span>
  </footer>
</div>
</body>
</html>
""".format(year=year, studio_url=STUDIO_URL, studio=STUDIO, email=EMAIL, prefix=prefix,
           privacy=text.html("legal.privacy"), terms=text.html("legal.terms"), stamp=stamp)


def landing_href(language, prefix):
    return (prefix + language.folder) or "./"


def section(section_id, kicker, title, dek, body, more=""):
    dek_html = '\n        <p class="block-dek">{0}</p>'.format(dek) if dek else ""
    more_html = '\n      <div class="block-more">{0}</div>'.format(more) if more else ""
    return """  <section class="block" id="{id}">
    <div class="wrap">
      <div class="block-head">
        <span class="kicker">{kicker}</span>
        <h2>{title}</h2>{dek}
      </div>
{body}{more}
    </div>
  </section>
""".format(id=section_id, kicker=kicker, title=title, dek=dek_html, body=body, more=more_html)


# ---------- landing ----------

def chips(game, text):
    store = game["store"]
    values = []
    if store.get("live") and store.get("free"):
        values.append('<span class="chip hot">{0}</span>'.format(text.html("chip.free")))
    values.append(release_chip(text, store))
    names = {"windows": "Windows", "mac": "macOS", "linux": "Linux", "deck": "Steam Deck"}
    for platform in store.get("platforms", []):
        values.append('<span class="chip">{0}</span>'.format(esc(names.get(platform, platform.title()))))
    for genre in store.get("genres", []):
        key = "genre." + re.sub(r"[^a-z]+", "_", genre.lower()).strip("_")
        if key in text.strings:
            values.append('<span class="chip">{0}</span>'.format(text.html(key)))
    for key in game.get("chips", []):
        values.append('<span class="chip">{0}</span>'.format(text.html("chip." + key)))
    return "".join(value for value in values if value)


def feature_items(features, code):
    items = []
    for item in features:
        body = esc(item["text"])
        if item.get("title"):
            body = "<strong>{0}</strong>{1}".format(esc(item["title"]), body)
        elif item.get("lead"):
            joiner = "" if code in NO_SPACE_LANGUAGES or item["text"][:1] in "、，,.。:;" else " "
            body = '<strong class="run">{0}</strong>{1}{2}'.format(esc(item["lead"]), joiner, body)
        items.append("        <li>{0}</li>".format(body))
    return '      <ul class="feature-grid">\n{0}\n      </ul>'.format("\n".join(items))


def news_cards(game, text, code):
    page_lang = game["site"].language(code).html
    cards = []
    for item in game.get("news", {}).get(code, [])[:NEWS_SHOWN]:
        # An item in another language (English announcements on the Arabic page) carries its own lang, and dir="auto"
        # so a left-to-right text on a right-to-left page keeps its trailing "..." and full stops at its own end.
        lang = item.get("lang")
        own = ' lang="{0}" dir="auto"'.format(esc(lang)) if lang and lang != page_lang else ""
        cards.append("""        <a class="card" href="{url}">
          <span class="card-meta"><span>{date}</span></span>
          <h3{own}>{title}</h3>
          <p{own}>{summary}</p>
          <span class="more">{read}</span>
        </a>""".format(url=esc(item["url"]), date=esc(text.date(item["date"])), title=esc(item["title"]),
                       summary=esc(item["summary"]), read=text.html("news.read"), own=own))
    return cards


def media_tiles(game, text, prefix):
    tiles, number = [], 0
    for shot in game.get("media", []):
        if shot.get("trailer"):
            alt = text("alt.trailer", game=game["name"])
        else:
            number += 1
            alt = text("alt.screenshot", game=game["name"], n=number)
        tiles.append('        <a class="shot{0}" href="{1}"><img src="{2}" alt="{3}" width="640" height="360" '
                     'loading="lazy"></a>'.format(" trailer" if shot.get("trailer") else "",
                                                  esc(local(prefix, shot["full"])), esc(local(prefix, shot["thumb"])),
                                                  esc(alt)))
    return tiles


def guide_tiles(game, code, prefix):
    order = [language for language in game["guide_languages"] if language.code == code] + \
            [language for language in game["guide_languages"] if language.code != code]
    tiles = []
    for language in order:
        tiles.append('        <a class="lang-card" href="{0}player_guide_{1}.html" hreflang="{2}" lang="{2}"{3}>'
                     '<img class="lang-flag" src="{4}" alt="" width="36" height="24" loading="lazy">'
                     '<span>{5}</span></a>'.format(prefix, language.code, language.html, language.dir_attr,
                                                    language.flag(), esc(language.name)))
    return '      <div class="lang-grid">\n{0}\n      </div>'.format("\n".join(tiles))


def landing(game, code):
    site = game["site"]
    text = site.text(code)
    language = site.language(code)
    prefix = language.prefix
    store_text = game["store_text"].get(code) or {}
    short = store_text.get("short")
    if not short:
        raise KeyError("{0}: no store short description in {1}".format(game["slug"], code))
    hero_cta, top_cta = store_buttons(game, text)

    sections, nav = [], []
    features = store_text.get("features") or []
    if features:
        nav.append(("#features", text("nav.features")))
        sections.append(section("features", text.html("nav.features"), text.html("features.title"), "",
                                feature_items(features, code)))
    cards = news_cards(game, text, code)
    if cards:
        nav.append(("#news", text("nav.updates")))
        more = '<a class="btn ghost" href="{0}">{1}</a>'.format(esc(game["news_hub"]), text.html("news.all")) \
            if game.get("news_hub") else ""
        sections.append(section("news", text.html("nav.updates"), text.html("news.title"), text.html("news.dek"),
                                '      <div class="card-grid">\n{0}\n      </div>'.format("\n".join(cards)), more))
    tiles = media_tiles(game, text, prefix)
    if tiles:
        nav.append(("#media", text("nav.media")))
        trailer = any(shot.get("trailer") for shot in game["media"])
        sections.append(section("media", text.html("nav.media"), text.html("media.title"),
                                text.html("media.dek_trailer" if trailer else "media.dek"),
                                '      <div class="media-grid">\n{0}\n      </div>'.format("\n".join(tiles))))
    nav.append(("#guide", text("nav.guide")))
    sections.append(section("guide", text.html("nav.guide"), text.html("guide.title"), text.html("guide.dek"),
                            guide_tiles(game, code, prefix)))
    nav.append(("#legal", text("nav.legal")))
    legal = ['<a class="btn ghost" href="{0}privacy-policy.html" hreflang="en">{1}</a>'.format(prefix, text.html("legal.privacy")),
             '<a class="btn ghost" href="{0}terms-of-service.html" hreflang="en">{1}</a>'.format(prefix, text.html("legal.terms")),
             '<a class="btn ghost" href="mailto:{0}">{1}</a>'.format(EMAIL, text.html("support.email"))]
    if game["store"].get("discussions"):
        legal.append('<a class="btn ghost" href="{0}">{1}</a>'.format(esc(game["store"]["discussions"]),
                                                                      text.html("support.discussions")))
    sections.append(section("legal", text.html("nav.legal"), text.html("legal.title"), text.html("legal.dek"),
                            '      <div class="legal-row">\n        {0}\n      </div>'.format("\n        ".join(legal))))

    art_href = game["store"]["url"] if game["store"].get("live") else ("#media" if tiles else "#top")
    hero = """<header class="hero" id="top">
  <img class="hero-bg" src="{bg}" alt="" width="1920" height="620">
  <div class="wrap">
    <a class="kicker studio-link" href="{studio_url}" lang="en" translate="no">{studio}</a>
    <h1 lang="en" translate="no">{name}</h1>
    <p class="lede">{short}</p>
    <div class="hero-actions">
      {cta}
      <a class="btn ghost" href="#guide">{guide}</a>
    </div>
    <div class="chips">{chips}</div>
    <a class="hero-art" href="{art_href}"><img src="{art}" alt="{art_alt}" width="920" height="430"></a>
  </div>
</header>
""".format(bg=esc(local(prefix, game.get("hero") or game["header"])), studio_url=STUDIO_URL, studio=STUDIO,
           name=esc(game["name"]), short=esc(short), cta=hero_cta, guide=text.html("cta.guide"), chips=chips(game, text),
           art_href=esc(art_href), art=esc(local(prefix, game["header"])),
           art_alt=text.html("alt.artwork", game=game["name"]))

    menu = i18n.language_menu(site, code, lambda other: landing_href(other, prefix), text("lang.label"))
    alternates = i18n.alternates(site, lambda other: game["site_url"] + other.folder)
    title = "{0} - {1}".format(game["name"], text("game." + game["slug"]))
    news = game.get("news", {}).get(code, [])
    updated = max((item["date"] for item in news), default=None, key=_sort_key)
    return (head(game, language, title, short, prefix, canonical=game["site_url"] + language.folder,
                 alternates=alternates)
            + topbar(game, text, "#top", nav, top_cta, menu)
            + hero + "<main>\n" + "".join(sections) + "</main>\n"
            + footer(text, prefix, updated))


def _sort_key(value):
    if isinstance(value, (int, float)):
        return datetime.datetime.fromtimestamp(value, datetime.timezone.utc).date().isoformat()
    return str(value)


# ---------- guide pages ----------

def guide_page(game, guide_site, code, page_title, description, title_html, lede_html, sections, note_html=""):
    """One player guide page. sections: [{id, title (html), dek (html, optional), html}]."""
    text = guide_site.text(code)
    language = guide_site.language(code)
    landing_site = game["site"]
    home = (language.folder if code in [entry.code for entry in landing_site.languages] else "") or "./"
    toc = "\n".join(
        '      <li><a href="#{0}"><span class="toc-num">{1:02d}</span><span>{2}</span></a></li>'.format(
            esc(entry["id"]), index, entry["title"]) for index, entry in enumerate(sections, 1))
    blocks = []
    for index, entry in enumerate(sections, 1):
        dek = '\n      <p class="section-dek">{0}</p>'.format(entry["dek"]) if entry.get("dek") else ""
        blocks.append("""    <section class="guide-section" id="{id}">
      <div class="section-head"><span class="section-num">{num:02d}</span><h2>{title}</h2></div>{dek}
      {html}
    </section>""".format(id=esc(entry["id"]), num=index, title=entry["title"], dek=dek, html=entry["html"]))
    note = '\n    <p class="guide-note">{0}</p>'.format(note_html) if note_html else ""
    _, top_cta = store_buttons(game, text)
    menu = i18n.language_menu(guide_site, code, lambda other: "player_guide_{0}.html".format(other.code),
                              text("lang.label"))
    alternates = i18n.alternates(guide_site, lambda other: "{0}player_guide_{1}.html".format(game["site_url"], other.code))
    nav = [(home, text("nav.home")), (home + "#guide", text("nav.guide")), (home + "#legal", text("nav.legal"))]
    body = """<main class="wrap" id="top">
<div class="guide">
  <nav class="guide-toc" aria-label="{contents}">
    <p class="toc-label">{contents}</p>
    <ol>
{toc}
    </ol>
  </nav>
  <div class="guide-main">
    <header class="guide-head">
      <a class="kicker" href="{home}" lang="en" translate="no">{name}</a>
      <h1>{title}</h1>
      {lede}
    </header>
    <details class="guide-toc-mobile">
      <summary>{contents}</summary>
      <ol>
{toc}
      </ol>
    </details>
{blocks}{note}
  </div>
</div>
</main>
""".format(contents=text.html("nav.contents"), toc=toc, home=esc(home), name=esc(game["name"]), title=title_html,
           lede='<p class="lede">{0}</p>'.format(lede_html) if lede_html else "", blocks="\n".join(blocks), note=note)
    return (head(game, language, page_title, description, "",
                 canonical="{0}player_guide_{1}.html".format(game["site_url"], code), alternates=alternates,
                 og_type="article")
            + topbar(game, text, home, nav, top_cta, menu) + body + footer(text, ""))


# ---------- 404 ----------

def not_found(game):
    """English only: GitHub Pages serves it for any missing path, so every link is absolute."""
    site = game["site"]
    text = site.text("en")
    site_url = game["site_url"]
    menu = i18n.language_menu(site, "en", lambda other: site_url + other.folder, text("lang.label"))
    body = """<header class="hero">
  <div class="wrap">
    <span class="kicker">404</span>
    <h1>Nothing down here</h1>
    <p class="lede">This page does not exist. It may have moved, or the link was mistyped.</p>
    <div class="hero-actions">
      <a class="btn" href="{site}">Back to {name}</a>
      <a class="btn ghost" href="{site}#guide">{guide}</a>
    </div>
  </div>
</header>
""".format(site=site_url, name=esc(game["name"]), guide=text.html("guide.title"))
    _, top_cta = store_buttons(game, text)
    return (head(game, site.language("en"), "Page not found - " + game["name"], "This page does not exist.", site_url,
                 robots=True)
            + topbar(game, text, site_url, [(site_url, text("nav.home"))], top_cta, menu)
            + body + footer(text, site_url))


# ---------- build ----------

def build(game, stylesheet):
    """Write assets/site.css, the landing page in every language and 404.html. Returns the landing languages."""
    root = game["root"]
    site = game["site"]
    guide_known = {language.code: language for language in game["guide_site"].languages}
    game["guide_languages"] = [guide_known[code] for code in game["guide_codes"]]
    i18n.write(root, os.path.join("assets", "site.css"), stylesheet.lstrip("\n"))
    codes = [language.code for language in site.languages]
    for code in codes:
        i18n.write(root, site.language(code).folder + "index.html", landing(game, code))
    i18n.write(root, "404.html", not_found(game))
    return codes
