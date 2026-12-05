"""Languages and page text for every Tiny Depth Studio site.

The same file lives in all four site repositories (tiny-depth-studio.github.io and the three <Game>-Legal sites),
together with site/data/i18n/common.json (text every site shares). Each site adds its own text in
site/data/i18n/site.json (optional). Both files are keyed by language code, then by text key; English is the reference.

A page is rendered once per language, with no script: English stays at the site root (index.html), every other
language gets its own folder (tr/index.html). The language menu in the top bar is a plain <details> list of
links with the studio's own flags, served once for all four sites from the studio root (/assets/flags/<code>.svg).

A build fails when a language misses a key English has, so no page ever mixes two languages.

Language codes are the studio's own, the same in every game and on every site (es_la, pt_br, zh_hans ...).
"""

import datetime
import html
import io
import json
import os

FLAG_ROOT = "/assets/flags/"
COMMON = os.path.join("data", "i18n", "common.json")
SITE = os.path.join("data", "i18n", "site.json")


def esc(text):
    return html.escape(text or "", quote=True)


class Language(object):
    def __init__(self, entry):
        self.code = entry["code"]
        self.html = entry["html"]
        self.name = entry["name"]
        self.steam = entry["steam"]
        self.rtl = bool(entry.get("rtl"))

    @property
    def dir_attr(self):
        return ' dir="rtl"' if self.rtl else ""

    @property
    def prefix(self):
        """Relative path from this language's landing page back to the site root."""
        return "" if self.code == "en" else "../"

    @property
    def folder(self):
        return "" if self.code == "en" else self.code + "/"

    def flag(self):
        return FLAG_ROOT + self.code + ".svg"


class Text(object):
    """Text of one language: text("key", name="...") formats the string with str.format."""

    def __init__(self, language, strings, dates):
        self.language = language
        self.strings = strings
        self.dates = dates

    def __call__(self, key, **values):
        return self.strings[key].format(**values) if values else self.strings[key]

    def html(self, key, **values):
        return esc(self(key, **values))

    def date(self, value):
        """A day in this language. value: unix seconds, a datetime.date or an ISO 'YYYY-MM-DD' string."""
        if isinstance(value, (int, float)):
            value = datetime.datetime.fromtimestamp(value, datetime.timezone.utc).date()
        elif isinstance(value, str):
            value = datetime.date.fromisoformat(value)
        return self.dates["day"].format(d=value.day, m=value.month, y=value.year,
                                        month=self.dates["months"][value.month - 1])

    def month_year(self, year, month):
        months = self.dates.get("months_nom") or self.dates["months"]
        return self.dates["month_year"].format(y=year, m=month, month=months[month - 1])


class Site(object):
    def __init__(self, site_dir, codes):
        common = json.load(io.open(os.path.join(site_dir, COMMON), encoding="utf-8"))
        own_path = os.path.join(site_dir, SITE)
        own = json.load(io.open(own_path, encoding="utf-8")) if os.path.exists(own_path) else {"en": {}}
        known = {entry["code"]: Language(entry) for entry in common["languages"]}
        order = [entry["code"] for entry in common["languages"]]
        self.languages = [known[code] for code in order if code in codes]
        missing = [code for code in codes if code not in known]
        if missing:
            raise KeyError("unknown language codes: " + ", ".join(missing))
        self._text = {}
        reference = dict(common["strings"]["en"], **own["en"])
        for language in self.languages:
            strings = dict(common["strings"][language.code], **own.get(language.code, {}))
            gaps = sorted(set(reference) - set(strings))
            if gaps:
                raise KeyError("{0} misses {1}".format(language.code, ", ".join(gaps)))
            self._text[language.code] = Text(language, strings, common["dates"][language.code])

    def text(self, code):
        return self._text[code]

    def language(self, code):
        return self._text[code].language


def language_menu(site, current, href, label):
    """Top bar language menu. href(language) gives the link to the same page in that language."""
    now = site.language(current)
    items = []
    for language in site.languages:
        mark = ' aria-current="page"' if language.code == current else ""
        items.append(
            '<li><a href="{href}" hreflang="{html}" lang="{html}"{dir}{mark}>'
            '<img src="{flag}" alt="" width="24" height="16" loading="lazy"><span>{name}</span></a></li>'.format(
                href=esc(href(language)), html=language.html, dir=language.dir_attr, mark=mark,
                flag=language.flag(), name=esc(language.name)))
    return ('<details class="lang-menu">'
            '<summary aria-label="{label}: {name}"><img src="{flag}" alt="" width="24" height="16">'
            '<span>{short}</span></summary>'
            '<ul class="lang-list">{items}</ul></details>').format(
        label=esc(label), name=esc(now.name), flag=now.flag(), short=now.html.split("-")[0].upper(),
        items="".join(items))


def alternates(site, absolute_href):
    """hreflang links for <head>: absolute_href(language) is the absolute URL of the page in that language."""
    links = ['<link rel="alternate" hreflang="{0}" href="{1}">'.format(language.html, esc(absolute_href(language)))
             for language in site.languages]
    english = [language for language in site.languages if language.code == "en"]
    if english:
        links.append('<link rel="alternate" hreflang="x-default" href="{0}">'.format(esc(absolute_href(english[0]))))
    return "\n".join(links) + "\n"


def write(root, relative_path, text):
    path = os.path.join(root, relative_path)
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
