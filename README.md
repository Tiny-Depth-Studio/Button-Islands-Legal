# Button Islands site

Game site for Button Islands, served by GitHub Pages at https://tiny-depth-studio.github.io/Button-Islands-Legal/
(project page under the studio domain, same layout as `Clicker-Ore-Legal` and `Pixel-Glitch-Legal`).
The game opens its privacy policy and terms from here, so the address and those two file names must not move.

`index.html`, `404.html` and `player_guide_en.html` in the root are **generated**; never hand-edit them, the next
build overwrites them.

```bash
python site/extract.py [../Button-Islands-Game]   # in-game guide -> site/data/guide.json (local files only)
python site/steam.py                             # store data + announcements -> site/data/steam.json
python site/build_site.py                        # render every page, re-pin the legal pages' CSP hash
```

## What lives where

| File | Holds |
| --- | --- |
| `site/steam.py` | the only place that talks to Steam. Writes `data/steam.json` once the store page is public. |
| `site/data/steam.json` | **generated, committed.** Store copy, artwork URLs, the six newest announcements. Absent until launch. While its `name` differs from `prelaunch.json` (Steam still shows an older game name), `build_site.py` uses the name and short description from `prelaunch.json` and drops the header art, announcements and trailer, so the page never shows the old name; it switches back to the full store data on the first build after Steam shows the new name. |
| `site/data/prelaunch.json` | hand-written stand-in used while `steam.json` does not exist: store short description and the "coming soon" call to action. It carries no artwork and no screenshots (`header_image` empty, `screenshots` empty), so nothing of the unreleased game is published before the store page is; the page then shows no hero art, no gallery, no `og:image` and no Screenshots link. |
| `site/build_site.py` | renders `index.html`, `404.html` (served by Pages for any missing path) and `player_guide_en.html`, and refreshes the Content-Security-Policy hash in `privacy-policy.html` and `terms-of-service.html`. Landing page and 404 page link to the guide. |
| `site/extract.py` | copies the in-game guide into `data/guide.json`: topic order from the game's `Assets/_Game/Data/Guide/GuideConfig.asset`, English names and bodies from its `Tools/Localization/expansion.json` (`game.guide.<id>.name` / `.body`, one paragraph per line). Takes the game repository path; without one it looks for the sibling `Button-Islands-Game` checkout. |
| `site/data/guide.json` | **generated, committed.** The guide topics `player_guide_en.html` shows, word for word the same as the game's Guide panel (every topic, also those the game still hides until their feature unlocks). |
| `site/base_style.py` | the studio's base stylesheet, the same file on every Tiny Depth Studio site (layout, type scale, top bar, hero, buttons, cards, grids, footer). Change it in all four site repositories together. |
| `site/landing_style.py` | the Button Islands theme on top of the base (sky blue and button gold) and `GUIDE_CSS`, the same sheet plus the guide's topic list and cards. |

## Before and after launch

Steam's `appdetails` answers `success: false` until the store page is public. `steam.py`
then writes nothing and the page renders from `prelaunch.json`. The first scheduled run
after the page goes public writes `steam.json`, and the landing page switches to the
store data, the Steam call to action and the announcements on its own, with the artwork and
screenshots served from Steam's CDN. No game image is ever committed to this repository.

## Security

The pages ship no JavaScript. Each one carries a Content-Security-Policy `<meta>` that
allows only its own inline stylesheet (pinned by SHA-256 hash), images from this site
and Steam's CDN, and nothing else (`default-src 'none'`, no forms, no `<base>`).
Editing a stylesheet by hand is fine: `build_site.py` recomputes the hash on every
build, and the workflow runs on every push that touches the pages.

## How it stays current

`.github/workflows/steam-refresh.yml` runs twice a day (05:23 and 17:23 UTC), on every
push that touches `site/` or the legal pages, and on demand from the Actions tab. It
commits only when something actually changed. Actions are pinned to commit SHAs;
Dependabot (`.github/dependabot.yml`) proposes updates monthly.

- The app id lives in `steam.py` (`APP_ID = 5526030`).
