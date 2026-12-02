# Landing page build

`index.html`, `404.html` and `guide.html` in the repository root are **generated**. Edit the
files here and rebuild; never hand-edit the HTML, the next build overwrites it.

```bash
python site/steam.py        # fetch store data + announcements -> site/data/steam.json
python site/build_site.py   # render index.html, 404.html, guide.html, re-pin the legal pages' CSP hash
```

After the in-game guide changes, copy it from the game repository first (local files only):

```bash
python site/guide_export.py ../Button-Islands-Game   # -> site/data/guide.json, then build_site.py
```

Same layout as `Clicker-Ore-Legal`, so a fix in one carries over to the other.

## What lives where

| File | Holds |
| --- | --- |
| `steam.py` | the only place that talks to Steam. Writes `data/steam.json` once the store page is public. |
| `data/steam.json` | **generated, committed.** Store copy, artwork URLs, the six newest announcements. Absent until launch. While its `name` differs from `prelaunch.json` (Steam still shows an older game name), `build_site.py` uses the name and short description from `prelaunch.json` and drops the header art, announcements and trailer, so the page never shows the old name; it switches back to the full store data on the first build after Steam shows the new name. |
| `data/prelaunch.json` | hand-written stand-in used while `steam.json` does not exist: store short description and the "coming soon" call to action. It carries no artwork and no screenshots (`header_image` empty, `screenshots` empty), so nothing of the unreleased game is published before the store page is; the page then shows no hero art, no gallery, no `og:image` and no Screenshots link. |
| `build_site.py` | renders `index.html`, `404.html` (served by Pages for any missing path) and `guide.html`, and refreshes the Content-Security-Policy hash in `privacy-policy.html` and `terms-of-service.html`. Landing page and 404 page link to the guide. |
| `guide_export.py` | copies the in-game guide into `data/guide.json`: topic order from the game's `Assets/_Game/Data/Guide/GuideConfig.asset`, English names and bodies from its `Tools/Localization/expansion.json` (`game.guide.<id>.name` / `.body`, one paragraph per line). Takes the game repository path; without one it looks for a sibling `Button-Islands-Game` or `Clicker-Button-Game` checkout. |
| `data/guide.json` | **generated, committed.** The guide topics `guide.html` shows, word for word the same as the game's Guide panel (every topic, also those the game still hides until their feature unlocks). |
| `landing_style.py` | the landing page stylesheet (Clicker Ore's, recoloured to the Button Islands sky blue and button gold) and `GUIDE_CSS`, the same sheet plus the guide's topic list and cards. |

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
