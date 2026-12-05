"""Stylesheet of every generated page (written to assets/site.css): landing pages, player guides, 404.

The studio's shared base (base_style.py, the same file on every Tiny Depth Studio site) plus the Button Islands
theme: calm, under the game's sky. A fixed blue-to-pale sky with soft cloud glows, navy text, white panels with
hairline borders, flat blue buttons; white cards over the sky; the game's wordmark colours show only as a thin strip under the top bar. No
images and no web fonts.
"""

from base_style import BASE_CSS

THEME = """
  :root {
    --bg: #f6f9fd;
    --bg-soft: #eef5fc;
    --surface: #ffffff;
    --card: #eef5fc;
    --card-hover: #e5eff9;
    --sky-top: #3fb4ff;
    --sky-mid: #8fd6ff;
    --sky-low: #d9f3ff;
    --sky-strong: #9fd3ff;
    --on-sky: #1a2a4a;
    --text: #142038;
    --text-dim: #4a5874;
    --text-faint: #7a879f;
    --accent: #1f6fd6;
    --accent-strong: #1858ad;
    --on-accent: #ffffff;
    --link: #1f6fd6;
    --link-hover: #1858ad;
    --gold: #f2b324;
    --line: #dde6f1;
    --line-strong: #c6d3e4;
    --shadow: 0 1px 2px rgba(20, 32, 56, 0.06), 0 12px 32px -18px rgba(20, 32, 56, 0.28);
    color-scheme: light;
  }

  body {
    min-height: 100vh;
    background:
      radial-gradient(38% 14% at 14% 22%, rgba(255, 255, 255, 0.85), transparent 70%),
      radial-gradient(30% 11% at 22% 26%, rgba(255, 255, 255, 0.7), transparent 70%),
      radial-gradient(34% 12% at 84% 14%, rgba(255, 255, 255, 0.8), transparent 70%),
      radial-gradient(26% 10% at 76% 19%, rgba(255, 255, 255, 0.65), transparent 70%),
      radial-gradient(40% 12% at 60% 62%, rgba(255, 255, 255, 0.55), transparent 70%),
      linear-gradient(180deg, var(--sky-top) 0%, var(--sky-mid) 42%, var(--sky-low) 100%);
    background-attachment: fixed;
  }
  ::selection { background: var(--sky-strong); color: var(--text); }

  .topbar { background: rgba(255, 255, 255, 0.9); }
  .topbar::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: -1px;
    height: 3px;
    background: linear-gradient(90deg,
      #3b86f0 0 16.6%, #1fb3a6 16.6% 33.3%, #3fbf63 33.3% 50%,
      #f2b324 50% 66.6%, #e8384f 66.6% 83.3%, #8b4fd8 83.3% 100%);
  }

  .btn { box-shadow: 0 1px 2px rgba(20, 32, 56, 0.12), 0 8px 20px -12px rgba(31, 111, 214, 0.7); }
  .btn:hover { background: var(--accent-strong); }
  .btn.ghost { background: var(--surface); box-shadow: 0 1px 2px rgba(20, 32, 56, 0.06); }
  .btn.ghost:hover { background: var(--bg-soft); border-color: var(--text-faint); }
  .btn.soon, .btn.soon:hover {
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--gold);
    box-shadow: inset 0 0 0 1px var(--gold);
  }

  .hero .kicker, .hero .lede { color: var(--on-sky); }
  a.studio-link:hover { color: #ffffff; }
  .chip { font-weight: 600; border-color: var(--line-strong); background: rgba(255, 255, 255, 0.75); }
  .chip.hot { color: var(--accent); border-color: var(--sky-strong); }
  .hero-art { border-color: var(--line); box-shadow: var(--shadow); }

  .hero-bg { opacity: 0.2; filter: blur(22px) saturate(130%); transform: scale(1.12); }
  section.block + section.block { border-top-color: rgba(20, 32, 56, 0.08); }
  .card, .lang-card, .feature-grid li, .topic, .strategy-stage, .callout { background: var(--surface); box-shadow: var(--shadow); }
  a.card:hover, .lang-card:hover { background: var(--surface); border-color: var(--sky-strong); }
  .shot { background: var(--bg-soft); box-shadow: var(--shadow); }
  .shot:hover { border-color: var(--sky-strong); }
  .lang-list { background: var(--surface); }
  .guide-toc { padding: 0.8rem 0.4rem; border-radius: var(--radius); background: rgba(255, 255, 255, 0.85); box-shadow: var(--shadow); }
  .guide-head { border-bottom-color: rgba(20, 32, 56, 0.12); }
  .guide-head .kicker, .guide-head h1 { color: var(--on-sky); }

  footer.site { border-top: none; color: var(--text-dim); }
"""

CSS = BASE_CSS + THEME
