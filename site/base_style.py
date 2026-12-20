"""Base stylesheet shared by every Tiny Depth Studio site.

The same file lives in all four site repositories: tiny-depth-studio.github.io (the studio home page) and the three
game sites (Clicker-Ore-Legal, Button-Islands-Legal, Pixel-Glitch-Legal). It holds the layout, the type scale, the
spacing and the components every page shares: top bar, hero, buttons, chips, section heads, cards, media and
language grids, footer. A change here is copied to the other three repositories in the same sitting, so the four
sites keep one family look.

Each site's own stylesheet comes after this one and only sets the theme: the tokens below (colours, fonts, corner
radii) and the game's own touches (glow, sky, scanlines). Page markup uses these class names:

  .topbar > .topbar-inner > .topbar-brand, .topbar-nav, .topbar-end > .topbar-cta, details.lang-menu
  .hero > .hero-bg, .wrap > .kicker, h1, .lede, .hero-actions, .chips > .chip, .hero-art
  section.block > .wrap > .block-head (.kicker, h2, .block-dek), .card-grid > .card, .media-grid > .shot,
                          .lang-grid > .lang-card, .legal-row, .block-more
  .wrap > footer.site > span
  .feature-grid > li (strong, text)
  .doc (long text pages: legal pages; aligned to the start of the line)
  .guide > nav.guide-toc, .guide-main > details.guide-toc-mobile, header.guide-head, section.guide-section
           (.section-head > .section-num + h2, .section-dek, .topic, .callout, .table-wrap, .strategy-track)

The language menu (details.lang-menu > summary + ul.lang-list) is plain HTML: no script on any page. Flags come
from the studio root, /assets/flags/<code>.svg. Right-to-left pages (dir="rtl") work through logical properties.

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
  .topbar-end { justify-self: end; display: flex; align-items: center; gap: 0.6rem; }

  /* ---------- language menu ---------- */
  .lang-menu { position: relative; }
  .lang-menu summary {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.4rem 0.65rem;
    border: 1px solid var(--line-strong);
    border-radius: var(--radius-btn);
    background: var(--card);
    color: var(--text);
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    list-style: none;
    cursor: pointer;
    user-select: none;
  }
  .lang-menu summary::-webkit-details-marker { display: none; }
  .lang-menu summary::after {
    content: "";
    width: 0.38rem;
    height: 0.38rem;
    margin: 0 0.1rem 0.2rem;
    border-right: 1.5px solid currentColor;
    border-bottom: 1.5px solid currentColor;
    transform: rotate(45deg);
  }
  .lang-menu[open] summary::after { margin-bottom: -0.15rem; transform: rotate(225deg); }
  .lang-menu summary:hover { background: var(--card-hover); }
  .lang-menu summary:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
  .lang-menu img, .lang-flag { flex: none; border-radius: 3px; box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.16); }
  .lang-menu summary img { width: 22px; height: 15px; }
  .lang-list {
    position: absolute;
    top: calc(100% + 0.5rem);
    inset-inline-end: 0;
    z-index: 40;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.1rem;
    width: max-content;
    max-height: min(72vh, 34rem);
    overflow-y: auto;
    margin: 0;
    padding: 0.4rem;
    list-style: none;
    text-align: start;
    background: var(--bg-soft);
    border: 1px solid var(--line-strong);
    border-radius: var(--radius-sm);
    box-shadow: 0 22px 48px -20px rgba(0, 0, 0, 0.55);
  }
  .lang-list a {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0.42rem 0.65rem;
    border-radius: 8px;
    color: var(--text-dim);
    font-size: 0.86rem;
    white-space: nowrap;
  }
  .lang-list img { width: 21px; height: 14px; }
  .lang-list a:hover { background: var(--card-hover); color: var(--text); }
  .lang-list a[aria-current] { background: var(--card); color: var(--text); font-weight: 600; }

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
    width: 100%;
    height: 100%;
    object-fit: cover;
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
    text-align: start;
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
  /* The trailer takes two columns and two rows, so the two screenshots beside it stack to its height instead of one
     of them standing alone in a row as tall as the trailer. */
  .shot.trailer { grid-column: span 2; grid-row: span 2; }
  .shot.trailer img { height: 100%; }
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
    text-align: start;
    padding: 0.85rem 1rem;
    border-radius: var(--radius-sm);
    border: 1px solid var(--line);
    background: var(--card);
    color: var(--text);
    transition: transform 0.16s ease, background 0.16s ease, border-color 0.16s ease;
  }
  .lang-card:hover { color: var(--text); transform: translateY(-2px); background: var(--card-hover); border-color: var(--line-strong); }
  .lang-card .lang-flag { width: 36px; height: 24px; }
  .lang-card span { font-size: 0.95rem; font-weight: 600; line-height: 1.3; }

  /* ---------- features ---------- */
  .feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(250px, 100%), 1fr));
    gap: 0.8rem;
    margin: 0;
    padding: 0;
    list-style: none;
    text-align: start;
  }
  .feature-grid li {
    padding: 1.05rem 1.2rem;
    border-radius: var(--radius);
    border: 1px solid var(--line);
    background: var(--card);
    color: var(--text-dim);
    font-size: 0.93rem;
    line-height: 1.5;
  }
  .feature-grid strong {
    display: block;
    margin-bottom: 0.3rem;
    font-family: var(--font-display);
    font-size: 1rem;
    color: var(--text);
  }
  .feature-grid strong.run { display: inline; margin: 0; font-family: inherit; font-size: inherit; }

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

  /* ---------- player guides ---------- */
  .guide {
    display: grid;
    grid-template-columns: 250px minmax(0, 1fr);
    gap: clamp(1.5rem, 4vw, 3rem);
    align-items: start;
    padding: clamp(2rem, 5vw, 3.2rem) 0 3rem;
    text-align: start;
  }
  .guide-toc {
    position: sticky;
    top: 4.8rem;
    max-height: calc(100vh - 6rem);
    overflow-y: auto;
    padding-inline-end: 0.3rem;
  }
  .guide-toc ol, .guide-toc-mobile ol {
    display: flex;
    flex-direction: column;
    gap: 0.1rem;
    margin: 0;
    padding: 0;
    list-style: none;
  }
  .guide-toc a, .guide-toc-mobile a {
    display: flex;
    gap: 0.55rem;
    padding: 0.32rem 0.55rem;
    border-radius: 8px;
    border-inline-start: 2px solid transparent;
    color: var(--text-dim);
    font-size: 0.88rem;
    line-height: 1.35;
  }
  .guide-toc a:hover, .guide-toc-mobile a:hover { color: var(--text); background: var(--card); border-inline-start-color: var(--accent); }
  .toc-label {
    margin: 0 0 0.6rem;
    padding-inline-start: 0.55rem;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--text-faint);
  }
  .toc-num { flex: none; min-width: 1.5rem; padding-top: 0.08rem; font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-faint); }
  .guide-toc-mobile { display: none; margin: 0 0 2rem; border: 1px solid var(--line); border-radius: var(--radius-sm); background: var(--card); }
  .guide-toc-mobile summary { padding: 0.75rem 1rem; font-weight: 600; cursor: pointer; }
  .guide-toc-mobile ol { padding: 0 0.5rem 0.8rem; }
  .guide-head { margin-bottom: 2.6rem; padding-bottom: 2rem; border-bottom: 1px solid var(--line); }
  .guide-head h1 { font-size: clamp(2rem, 5vw, 2.8rem); margin-bottom: 0.8rem; }
  .guide-head .lede { margin: 0; max-width: 62ch; text-align: start; }
  .guide-section { margin-bottom: 3.2rem; scroll-margin-top: 5rem; }
  .section-head { display: flex; align-items: baseline; gap: 0.7rem; margin-bottom: 0.4rem; }
  .section-num { font-family: var(--font-mono); font-size: 0.9rem; color: var(--accent); }
  .guide-section h2 { font-size: clamp(1.35rem, 3vw, 1.65rem); }
  .section-dek { margin: 0.3rem 0 1.4rem; max-width: 64ch; color: var(--text-dim); }
  .guide-main p, .guide-main li { max-width: 72ch; }
  .guide-main ul { padding-inline-start: 1.3rem; }
  .topic {
    margin-bottom: 0.9rem;
    padding: 1.15rem 1.3rem;
    border: 1px solid var(--line);
    border-radius: var(--radius);
    background: var(--card);
    scroll-margin-top: 5rem;
  }
  .topic h3 { margin-bottom: 0.5rem; font-size: 1.1rem; }
  .topic p { margin: 0 0 0.55rem; color: var(--text-dim); }
  .topic p:last-child, .topic ul:last-child { margin-bottom: 0; }
  .callout {
    margin: 1.2rem 0;
    padding: 0.95rem 1.2rem;
    border-inline-start: 3px solid var(--accent);
    border-radius: var(--radius-sm);
    background: var(--card);
    font-size: 0.95rem;
  }
  .callout.warn { border-inline-start-color: var(--warn, #d9735a); }
  .callout-label, .stage-label {
    margin-bottom: 0.35rem;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--accent);
  }
  .callout.warn .callout-label { color: var(--warn, #d9735a); }
  .table-wrap { margin: 1.2rem 0; overflow-x: auto; border: 1px solid var(--line); border-radius: var(--radius-sm); }
  .guide table { width: 100%; min-width: 440px; border-collapse: collapse; font-size: 0.9rem; }
  .guide thead th {
    padding: 0.6rem 0.85rem;
    border-bottom: 1px solid var(--line);
    background: var(--bg-soft);
    color: var(--text-dim);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-align: start;
    text-transform: uppercase;
    white-space: nowrap;
  }
  .guide tbody td { padding: 0.55rem 0.85rem; border-bottom: 1px solid var(--line); font-variant-numeric: tabular-nums; }
  .guide tbody tr:last-child td { border-bottom: none; }
  .guide td.num, .guide th.num { font-family: var(--font-mono); }
  .guide td.strong { color: var(--accent-strong); font-weight: 600; }
  .strategy-track { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(210px, 100%), 1fr)); gap: 0.7rem; margin: 1.4rem 0; }
  .strategy-stage { padding: 1rem 1.1rem; border: 1px solid var(--line); border-radius: var(--radius-sm); background: var(--card); }
  .strategy-stage ul { margin: 0; padding-inline-start: 1.1rem; font-size: 0.88rem; color: var(--text-dim); }
  .strategy-stage li { margin-bottom: 0.25rem; }
  .guide-note { margin-top: 3rem; padding-top: 1.5rem; border-top: 1px solid var(--line); color: var(--text-faint); font-size: 0.86rem; }

  @media (max-width: 860px) {
    .topbar-inner { grid-template-columns: 1fr auto; }
    .topbar-nav { display: none; }
    .shot.trailer { grid-column: span 1; grid-row: span 1; }
    .guide { grid-template-columns: 1fr; }
    .guide-toc { display: none; }
    .guide-toc-mobile { display: block; }
  }
  @media (max-width: 560px) {
    .topbar-cta { display: none; }
    .lang-list { position: fixed; top: 3.9rem; inset-inline: 1rem; width: auto; grid-template-columns: 1fr 1fr; }
    .lang-list a { padding: 0.45rem 0.5rem; font-size: 0.82rem; white-space: normal; }
  }
  /* Arabic letters join into words: letter spacing or a monospaced font would pull them apart. */
  :lang(ar) { letter-spacing: 0 !important; font-family: var(--font) !important; }
  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    .btn, .card, .shot, .shot img, .lang-card, .hero-art { transition: none; }
  }
"""
