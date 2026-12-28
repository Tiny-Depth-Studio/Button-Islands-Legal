# Button Islands site

Game site for Button Islands, served by GitHub Pages at https://tiny-depth-studio.github.io/Button-Islands-Legal/
(project page under the studio domain, same layout as `Clicker-Ore-Legal` and `Pixel-Glitch-Legal`).
The game opens its privacy policy and terms from here, so the address and those two file names must not move.

The site comes in all 31 languages the game ships. English is `index.html`; every other language is
`<code>/index.html`, and the guides are `player_guide_<code>.html`. A flag menu in the top bar switches language.
The privacy policy and terms stay in English.

`index.html`, `<code>/index.html`, `404.html`, `player_guide_<code>.html` and `assets/site.css` are **generated**;
never hand-edit them, the next build overwrites them.

```bash
python site/extract.py [../Button-Islands-Game]   # in-game guide, every language -> site/data/guide.json
python site/store_text.py                        # store description + feature list per language (marketing repo)
python site/steam.py                             # store data + announcements -> site/data/steam.json
python site/build_site.py                        # render every page, re-pin the legal pages' CSP hash
```

## What lives where

| File | Holds |
| --- | --- |
| `site/steam.py` | the only place that talks to Steam. Writes `data/steam.json` once the store page is public. |
| `site/data/steam.json` | **generated, committed.** Store copy, artwork URLs, the six newest announcements. Absent until launch. While its `name` differs from `prelaunch.json` (Steam still shows an older game name), `build_site.py` uses the name and short description from `prelaunch.json` and drops the header art, announcements and trailer, so the page never shows the old name; it switches back to the full store data on the first build after Steam shows the new name. |
| `site/data/prelaunch.json` | hand-written stand-in used while `steam.json` does not exist: store short description and the "coming soon" call to action. It carries no artwork and no screenshots (`header_image` empty, `screenshots` empty), so nothing of the unreleased game is published before the store page is; the page then shows no hero art, no gallery, no `og:image` and no Screenshots link. |
| `site/build_site.py` | gathers Button Islands' data and renders every page through `site/game_site.py`, and refreshes the Content-Security-Policy hash in `privacy-policy.html` and `terms-of-service.html`. Steam announcements are English only, so the updates section shows on the English page. |
| `site/extract.py` | copies the in-game guide, in every language, into `data/guide.json`: topic order from the game's `Assets/_Game/Data/Guide/GuideConfig.asset`, English from `Tables/ExpansionTextTable.cs`, every other language from `Translations/*.cs` of its localization system (one class per language, split over several files), and the keys named in the text (`{0}`, `{1}`, ...) from the game's real bindings (`KeyTextArguments.cs`, `HotkeyConfig.asset`, `InputService.cs`). Takes the game repository path; without one it looks for the sibling `Button-Islands-Game` checkout. A language that misses a topic, a key placeholder without a binding and leftover markup fail the run. |
| `site/data/guide.json` | **generated, committed.** The guide topics every `player_guide_<code>.html` shows, word for word the same as the game's Guide panel (every topic, also those the game still hides until their feature unlocks). |
| `site/store_text.py` | reads the store page text per language from `../Tiny-Depth-Studio-Marketing/ButtonIslands/StoreText/` into `data/store_text.json` (**generated, committed**). Run it by hand after the store text changes. |
| `site/game_site.py` | the page layout of every Tiny Depth Studio game site (head, top bar, hero, features, updates, media, guide, legal, footer, guide pages). The same file in all three `<Game>-Legal` repositories: change it in all three together. |
| `site/i18n.py`, `site/data/i18n/common.json` | languages, dates and the page text every studio site shares, in every language; the same files in all four site repositories. A build fails when a language misses a key, so no page mixes two languages. |
| `site/base_style.py` | the studio's base stylesheet, the same file on every Tiny Depth Studio site (layout, type scale, top bar, language menu, hero, buttons, cards, grids, guide, footer). Change it in all four site repositories together. |
| `site/landing_style.py` | the Button Islands theme on top of the base (sky blue and button gold). |

## Before and after launch

Steam's `appdetails` answers `success: false` until the store page is public. `steam.py`
then writes nothing and the page renders from `prelaunch.json`. The first scheduled run
after the page goes public writes `steam.json`, and the landing page switches to the
store data, the Steam call to action and the announcements on its own, with the artwork and
screenshots served from Steam's CDN. No game image is ever committed to this repository.

## Security

The pages ship no JavaScript. Each one carries a Content-Security-Policy `<meta>`
(`default-src 'none'`, no forms, no `<base>`). The generated pages load one stylesheet,
`assets/site.css`, from this origin (`style-src 'self'`) and images from this site, the
studio's flags and Steam's CDN. The two legal pages keep their own inline stylesheet,
pinned by SHA-256 hash: editing it by hand is fine, `build_site.py` recomputes the hash on
every build, and the workflow runs on every push that touches the pages.

## How it stays current

`.github/workflows/steam-refresh.yml` runs twice a day (05:23 and 17:23 UTC), on every
push that touches `site/` or the legal pages, and on demand from the Actions tab. It
commits only when something actually changed. Actions are pinned to commit SHAs;
Dependabot (`.github/dependabot.yml`) proposes updates monthly.

- The app id lives in `steam.py` (`APP_ID = 5526030`).
