"""Base stylesheet shared by every Tiny Depth Studio site.

The same file lives in all four site repositories: tiny-depth-studio.github.io (the studio home page) and the three
game sites (Clicker-Ore-Legal, Button-Islands-Legal, Pixel-Glitch-Legal). It holds the layout, the type scale, the
spacing and the components every page shares: top bar, hero, buttons, chips, section heads, cards, media and
language grids, footer. A change here is copied to the other three repositories in the same sitting, so the four
sites keep one family look.

Each site's own stylesheet comes after this one and only sets the theme: the tokens below (colours, fonts, corner
radii) and the game's own touches (glow, sky, scanlines). Page markup uses these class names:

  .topbar > .topbar-inner > .topbar-brand, .topbar-nav, .topbar-cta
  .hero > .hero-bg, .wrap > .kicker, h1, .lede, .hero-actions, .chips > .chip, .hero-art
  section.block > .wrap > .block-head (.kicker, h2, .block-dek), .card-grid > .card, .media-grid > .shot,
                          .lang-grid > .lang-card, .legal-row, .block-more
  .wrap > footer.site > span
  .doc (long text pages: legal pages, guides; left aligned)

Tokens every theme sets: --bg, --bg-soft, --card, --card-hover, --text, --text-dim, --text-faint, --line,
--line-strong, --accent, --accent-strong, --on-accent. Optional, with defaults: --link, --link-hover, --font,
--font-display, --font-mono, --radius, --radius-sm, --radius-btn, --radius-chip, --wrap.
"""

BASE_CSS = """
  :root {
    --font: "Segoe UI Variable Text", "Segoe UI", ui-sans-serif, system-ui, -apple-system, Inter, Roboto,
            "Helvetica Neue", Arial, sans-serif;
    --font-display: "Segoe UI Variable Display", "Segoe UI", ui-sans-serif, system-ui, -apple-system, Inter, Roboto,
                    "Helvetica Neue", Arial, sans-serif;
    --font-mono: "Cascadia Mono", "SF Mono", "JetBrains Mono", Menlo, Consolas, ui-monospace, monospace;
    --radius: 14px;
    --radius-sm: 12px;
    --radius-btn: 10px;
    --radius-chip: 999px;
    --wrap: 1120px;
  }

  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font);
    font-size: 17px;
    line-height: 1.6;
    text-align: center;
    -webkit-font-smoothing: antialiased;
  }
  img { max-width: 100%; height: auto; display: block; }
  a { color: var(--link, var(--accent-strong)); text-decoration: none; }
  a:hover { color: var(--link-hover, var(--accent)); }
  a:focus-visible, .btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; border-radius: 6px; }
  h1, h2, h3 {
    margin: 0;
    font-family: var(--font-display);
    font-weight: 700;
    line-height: 1.15;
    letter-spacing: -0.02em;
    text-wrap: balance;
  }

  .wrap {
    width: min(var(--wrap), 100%);
    margin: 0 auto;
    padding: 0 clamp(1.1rem, 5vw, 2.6rem);
  }
  .narrow { --wrap: 820px; }

  /* ---------- top bar ---------- */
  .topbar {
    position: sticky;
    top: 0;
    z-index: 30;
    background: color-mix(in srgb, var(--bg) 85%, transparent);
    border-bottom: 1px solid var(--line);
    backdrop-filter: blur(14px) saturate(140%);
  }
  .topbar-inner {
    width: min(var(--wrap), 100%);
    min-height: 3.6rem;
    margin: 0 auto;
    padding: 0.6rem clamp(1.1rem, 5vw, 2.6rem);
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
    gap: 1rem;
  }
  .topbar-brand {
    justify-self: start;
    display: inline-flex;
    align-items: center;
    font-family: var(--font-display);
    font-weight: 700;
    font-size: 0.98rem;
    color: var(--text);
  }
  .topbar-brand:hover { color: var(--text); }
  .topbar-brand img { width: 28px; height: 28px; margin-inline-end: 0.55rem; }
  .topbar-nav { display: flex; gap: 1.4rem; font-size: 0.9rem; font-weight: 500; }
  .topbar-nav a { color: var(--text-dim); }
  .topbar-nav a:hover { color: var(--text); }
  .topbar-cta { justify-self: end; }

  /* ---------- buttons ---------- */
  .btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    font-family: inherit;
    font-size: 0.95rem;
    font-weight: 600;
    line-height: 1.3;
    padding: 0.7rem 1.4rem;
    border-radius: var(--radius-btn);
    border: 1px solid transparent;
    background: var(--accent);
    color: var(--on-accent);
    transition: transform 0.16s ease, background 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;
  }
  .btn:hover { color: var(--on-accent); transform: translateY(-1px); }
  .btn.sm { padding: 0.45rem 1rem; font-size: 0.86rem; }
  .btn.ghost { background: var(--card); color: var(--text); border-color: var(--line-strong); box-shadow: none; }
  .btn.ghost:hover { background: var(--card-hover); color: var(--text); }
  .btn.soon, .btn.soon:hover {
    cursor: default;
    transform: none;
    background: var(--card);
    color: var(--text-dim);
    border: 1px dashed var(--line-strong);
    box-shadow: none;
  }

  /* ---------- hero ---------- */
  .hero {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    padding: clamp(4rem, 11vw, 7rem) 0 clamp(3rem, 8vw, 5rem);
  }
  .hero-bg {
    position: absolute;
    inset: 0;
    z-index: -2;
    background-size: cover;
    background-position: center;
  }
  .kicker {
    display: inline-block;
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 1rem;
  }
  .hero h1 { font-size: clamp(2.6rem, 8vw, 4.6rem); line-height: 1.04; margin-bottom: 1rem; }
  .lede {
    color: var(--text-dim);
    font-size: clamp(1.02rem, 2.3vw, 1.2rem);
    max-width: 58ch;
    margin: 0 auto 1.8rem;
  }
  .hero-actions {
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 0.75rem;
    margin-bottom: 1.7rem;
  }
  .chips { display: flex; justify-content: center; flex-wrap: wrap; gap: 0.4rem; }
  .chip {
    font-size: 0.77rem;
    font-weight: 500;
    padding: 0.27rem 0.72rem;
    border-radius: var(--radius-chip);
    border: 1px solid var(--line);
    background: var(--card);
    color: var(--text-dim);
  }
  .chip.hot { color: var(--accent-strong); border-color: var(--line-strong); }
  .hero-art {
    display: block;
    width: min(760px, 100%);
    margin: clamp(2.2rem, 6vw, 3.4rem) auto 0;
    border-radius: var(--radius);
    overflow: hidden;
    border: 1px solid var(--line-strong);
  }

  /* ---------- sections ---------- */
  section.block { padding: clamp(3rem, 8vw, 5rem) 0; }
  section.block + section.block { border-top: 1px solid var(--line); }
  .block-head { margin-bottom: clamp(1.6rem, 4vw, 2.4rem); }
  .block-head .kicker { margin-bottom: 0.6rem; }
  .block-head h2 { font-size: clamp(1.6rem, 4vw, 2.2rem); }
  .block-dek { color: var(--text-dim); font-size: 1rem; max-width: 58ch; margin: 0.7rem auto 0; }
  .block-more { margin-top: clamp(1.6rem, 4vw, 2.2rem); }

  /* ---------- cards ---------- */
  .card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr)); gap: 1rem; }
  .card {
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
    text-align: left;
    padding: 1.4rem 1.5rem;
    border-radius: var(--radius);
    border: 1px solid var(--line);
    background: var(--card);
    color: inherit;
    transition: transform 0.18s ease, background 0.18s ease, border-color 0.18s ease;
  }
  a.card:hover, .card.lift:hover {
    color: inherit;
    transform: translateY(-3px);
    background: var(--card-hover);
    border-color: var(--line-strong);
  }
  .card h3 { font-size: 1.06rem; line-height: 1.32; }
  .card p { margin: 0; font-size: 0.93rem; color: var(--text-dim); }
  .card-meta { display: flex; gap: 0.55rem; flex-wrap: wrap; font-size: 0.75rem; color: var(--text-faint); }
  .card .more { margin-top: auto; font-size: 0.86rem; font-weight: 600; color: var(--link, var(--accent-strong)); }

  /* ---------- media ---------- */
  .media-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(248px, 100%), 1fr)); gap: 0.85rem; }
  .shot {
    position: relative;
    display: block;
    border-radius: var(--radius-sm);
    overflow: hidden;
    border: 1px solid var(--line);
    background: var(--bg-soft);
    transition: transform 0.18s ease, border-color 0.18s ease;
  }
  .shot:hover { transform: translateY(-3px); border-color: var(--line-strong); }
  .shot img { width: 100%; aspect-ratio: 16 / 9; object-fit: cover; transition: transform 0.35s ease; }
  .shot:hover img { transform: scale(1.04); }
  .shot.trailer { grid-column: span 2; }
  .shot.trailer::after {
    content: "\\25B6";
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    font-size: 2.2rem;
    color: #ffffff;
    text-shadow: 0 4px 18px rgba(0, 0, 0, 0.6);
    background: linear-gradient(180deg, rgba(0, 0, 0, 0.05), rgba(0, 0, 0, 0.4));
  }

  /* ---------- languages ---------- */
  .lang-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr)); gap: 0.7rem; }
  .lang-card {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    text-align: left;
    padding: 0.85rem 1rem;
    border-radius: var(--radius-sm);
    border: 1px solid var(--line);
    background: var(--card);
    color: var(--text);
    transition: transform 0.16s ease, background 0.16s ease, border-color 0.16s ease;
  }
  .lang-card:hover { color: var(--text); transform: translateY(-2px); background: var(--card-hover); border-color: var(--line-strong); }

  /* ---------- legal row + footer ---------- */
  .legal-row { display: flex; justify-content: center; flex-wrap: wrap; gap: 0.7rem; }
  footer.site {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.45rem;
    padding: 2.4rem 0 3.4rem;
    border-top: 1px solid var(--line);
    color: var(--text-faint);
    font-size: 0.86rem;
  }
  footer.site a { color: var(--text-dim); }
  footer.site a:hover { color: var(--text); }

  /* ---------- long text pages ---------- */
  .doc { text-align: start; padding: clamp(2rem, 5vw, 3.5rem) 0 2rem; }

  @media (max-width: 860px) {
    .topbar-inner { grid-template-columns: 1fr auto; }
    .topbar-nav { display: none; }
    .shot.trailer { grid-column: span 1; }
  }
  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    .btn, .card, .shot, .shot img, .lang-card { transition: none; }
  }
"""
