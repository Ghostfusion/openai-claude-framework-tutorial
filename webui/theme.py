"""Visual direction for the browser UI: a dark operations field manual."""

from __future__ import annotations

HEAD_HTML = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;1,9..144,400;1,9..144,500&family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root {
  color-scheme: dark;
  --ink: #0a0e0c;
  --ink-2: #0e1411;
  --panel: #111914;
  --panel-2: #151f19;
  --panel-3: #1a261f;
  --line: rgba(235, 232, 215, 0.11);
  --line-strong: rgba(235, 232, 215, 0.22);
  --paper: #f2eedf;
  --muted: #98a69b;
  --dim: #6e7c72;
  --teal: #35d0a4;
  --teal-soft: rgba(53, 208, 164, 0.12);
  --clay: #e58a63;
  --clay-soft: rgba(229, 138, 99, 0.12);
  --gold: #e5c36f;
  --gold-soft: rgba(229, 195, 111, 0.12);
  --danger: #f08d7e;
  --font-display: 'Fraunces', Georgia, 'Times New Roman', serif;
  --font-body: 'IBM Plex Sans', 'Segoe UI', sans-serif;
  --font-mono: 'IBM Plex Mono', ui-monospace, Consolas, monospace;
  --q-primary: #35d0a4;
}
html, body {
  background: var(--ink) !important;
  color: var(--paper) !important;
  font-family: var(--font-body);
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}
body {
  min-height: 100vh;
  overflow-x: hidden;
  background:
    radial-gradient(1100px 620px at 88% -12%, rgba(229, 138, 99, 0.13), transparent 62%),
    radial-gradient(900px 620px at -8% 4%, rgba(53, 208, 164, 0.10), transparent 58%),
    var(--ink) !important;
}
body::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  background-image:
    linear-gradient(rgba(242, 238, 223, 0.028) 1px, transparent 1px),
    linear-gradient(90deg, rgba(242, 238, 223, 0.028) 1px, transparent 1px);
  background-size: 56px 56px;
  mask-image: linear-gradient(to bottom, rgba(0,0,0,.8), transparent 78%);
  -webkit-mask-image: linear-gradient(to bottom, rgba(0,0,0,.8), transparent 78%);
}
.nicegui-content {
  padding: 0 !important;
  width: 100% !important;
  max-width: none !important;
  gap: 0 !important;
  min-height: 100vh;
}
a { color: inherit; text-decoration: none; }
::selection { background: rgba(53, 208, 164, 0.28); color: var(--paper); }

/* Shell */
.app-shell {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: 286px minmax(0, 1fr);
  min-height: 100vh;
  width: 100%;
}
.sidebar {
  position: sticky;
  top: 0;
  align-self: start;
  height: 100vh;
  display: flex;
  flex-direction: column;
  gap: 26px;
  padding: 30px 24px 22px;
  border-right: 1px solid var(--line);
  background: rgba(10, 14, 12, 0.76);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  overflow-y: auto;
}
.brand {
  display: flex;
  align-items: center;
  gap: 13px;
}
.brand-mark {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  background: linear-gradient(145deg, var(--teal), #1a8f72 54%, var(--clay));
  color: #06110c;
  font-family: var(--font-display);
  font-size: 21px;
  font-weight: 600;
  letter-spacing: -0.05em;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35), 0 0 0 1px rgba(255,255,255,.14) inset;
}
.brand-copy { display: flex; flex-direction: column; gap: 2px; }
.brand-name { font-family: var(--font-display); font-size: 21px; font-weight: 500; letter-spacing: -0.015em; line-height: 1.05; }
.brand-sub { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.17em; text-transform: uppercase; color: var(--muted); }

.nav-section-label {
  font-family: var(--font-mono);
  font-size: 10px;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--dim);
  margin-bottom: 10px;
}
.nav-list { display: flex; flex-direction: column; gap: 5px; width: 100%; }
.nav-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 12px;
  border-radius: 9px;
  border: 1px solid transparent;
  color: var(--muted) !important;
  transition: background .18s ease, border-color .18s ease, color .18s ease, transform .18s ease;
}
.nav-link:hover { background: rgba(242, 238, 223, 0.045); border-color: var(--line); color: var(--paper) !important; }
.nav-link.active { background: linear-gradient(115deg, rgba(53, 208, 164, 0.12), rgba(53, 208, 164, 0.03)); border-color: rgba(53, 208, 164, 0.32); color: var(--paper) !important; }
.nav-link.active .nav-num { color: var(--teal); border-color: rgba(53, 208, 164, 0.45); }
.nav-num {
  width: 29px;
  height: 29px;
  flex: none;
  display: grid;
  place-items: center;
  border: 1px solid var(--line-strong);
  border-radius: 7px;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--muted);
  transition: color .18s ease, border-color .18s ease;
}
.nav-copy { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.nav-title { font-size: 13.5px; font-weight: 500; letter-spacing: 0.005em; }
.nav-sub { font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.09em; text-transform: uppercase; color: var(--dim); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sidebar-spacer { flex: 1; }
.status-card {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 14px;
  background: linear-gradient(160deg, rgba(242, 238, 223, 0.045), rgba(242, 238, 223, 0.015));
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.status-top { display: flex; align-items: center; gap: 8px; }
.status-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--dim); box-shadow: 0 0 0 4px rgba(255,255,255,.03); flex: none; }
.status-dot.live { background: var(--teal); box-shadow: 0 0 0 4px rgba(53, 208, 164, 0.12), 0 0 18px rgba(53, 208, 164, 0.55); }
.status-label { font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--paper); }
.status-detail { font-size: 11.5px; line-height: 1.5; color: var(--muted); overflow-wrap: anywhere; }
.sidebar-note { font-family: var(--font-mono); font-size: 9.5px; line-height: 1.7; color: var(--dim); letter-spacing: 0.04em; }

/* Main canvas */
.main { min-width: 0; padding: 46px 52px 86px; }
.main-inner { max-width: 1180px; margin: 0 auto; display: flex; flex-direction: column; gap: 38px; }
.eyebrow {
  font-family: var(--font-mono);
  font-size: 10.5px;
  letter-spacing: 0.21em;
  text-transform: uppercase;
  color: var(--teal);
  display: flex;
  align-items: center;
  gap: 10px;
}
.eyebrow::before { content: ""; width: 26px; height: 1px; background: currentColor; opacity: .75; }
.page-title {
  font-family: var(--font-display);
  font-weight: 500;
  font-size: clamp(2.6rem, 5.2vw, 4.65rem);
  line-height: 0.98;
  letter-spacing: -0.035em;
  margin: 0;
  color: var(--paper);
}
.page-title em { font-style: italic; font-weight: 400; color: var(--clay); }
.lede { font-size: 16.5px; line-height: 1.65; color: #c2c9bf; max-width: 68ch; margin: 0; }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(250px, 0.75fr); gap: 44px; align-items: end; }
.hero-copy { display: flex; flex-direction: column; gap: 20px; }
.hero-aside { display: flex; flex-direction: column; gap: 12px; }
.hero-note {
  border-left: 2px solid var(--gold);
  padding: 4px 0 4px 16px;
  color: var(--muted);
  font-size: 12.5px;
  line-height: 1.65;
}
.hero-note strong { color: var(--paper); font-weight: 500; }

.chip-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 999px;
  border: 1px solid var(--line-strong);
  font-family: var(--font-mono);
  font-size: 9.5px;
  letter-spacing: 0.11em;
  text-transform: uppercase;
  color: var(--muted);
  background: rgba(255,255,255,.018);
  white-space: nowrap;
}
.chip.teal { color: var(--teal); border-color: rgba(53, 208, 164, 0.32); background: var(--teal-soft); }
.chip.clay { color: var(--clay); border-color: rgba(229, 138, 99, 0.32); background: var(--clay-soft); }
.chip.gold { color: var(--gold); border-color: rgba(229, 195, 111, 0.32); background: var(--gold-soft); }

.status-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.status-tile {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 17px 18px;
  background: rgba(17, 25, 20, 0.72);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.tile-label { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--dim); }
.tile-value { font-family: var(--font-display); font-size: 22px; font-weight: 500; line-height: 1.05; color: var(--paper); }
.tile-detail { font-size: 11.5px; line-height: 1.5; color: var(--muted); overflow-wrap: anywhere; }

.section-head { display: flex; align-items: baseline; justify-content: space-between; gap: 18px; border-bottom: 1px solid var(--line); padding-bottom: 12px; }
.section-kicker { font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.19em; text-transform: uppercase; color: var(--dim); }
.section-title { font-family: var(--font-display); font-size: 28px; font-weight: 500; letter-spacing: -0.015em; }

/* Week cards */
.week-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }
.week-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 13px;
  padding: 24px 24px 22px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: linear-gradient(150deg, rgba(24, 34, 28, 0.86), rgba(13, 19, 15, 0.82));
  overflow: hidden;
  transition: transform .2s ease, border-color .2s ease, background .2s ease;
  text-decoration: none !important;
}
.week-card::before {
  content: "";
  position: absolute;
  left: 0; top: 0; bottom: 0;
  width: 3px;
  background: var(--teal);
  opacity: .85;
}
.week-card.accent-clay::before { background: var(--clay); }
.week-card.accent-gold::before { background: var(--gold); }
.week-card:hover { transform: translateY(-3px); border-color: var(--line-strong); background: linear-gradient(150deg, rgba(30, 43, 35, 0.92), rgba(15, 22, 17, 0.9)); }
.week-card-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }
.week-card-num { font-family: var(--font-display); font-size: 46px; line-height: 0.8; font-weight: 400; color: var(--paper); letter-spacing: -0.04em; opacity: .92; }
.week-card-arrow { font-family: var(--font-mono); color: var(--muted); font-size: 15px; transition: transform .2s ease, color .2s ease; }
.week-card:hover .week-card-arrow { transform: translate(3px, -3px); color: var(--paper); }
.week-card-kicker { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.17em; text-transform: uppercase; color: var(--teal); }
.week-card.accent-clay .week-card-kicker { color: var(--clay); }
.week-card.accent-gold .week-card-kicker { color: var(--gold); }
.week-card-title { font-family: var(--font-display); font-size: 25px; line-height: 1.06; font-weight: 500; letter-spacing: -0.015em; margin: 0; }
.week-card-desc { font-size: 13.5px; line-height: 1.6; color: var(--muted); margin: 0; }
.week-card-list { display: flex; flex-direction: column; gap: 5px; margin-top: 2px; }
.week-card-list-item { display: flex; align-items: flex-start; gap: 9px; font-family: var(--font-mono); font-size: 10.5px; line-height: 1.55; color: #b4beb4; }
.week-card-list-item::before { content: "↳"; color: var(--dim); flex: none; }

/* Week page */
.week-hero { display: grid; grid-template-columns: 150px minmax(0, 1fr); gap: 28px; align-items: start; }
.week-hero-num { font-family: var(--font-display); font-size: clamp(5rem, 11vw, 9rem); line-height: 0.72; font-weight: 400; letter-spacing: -0.06em; color: transparent; -webkit-text-stroke: 1px rgba(242, 238, 223, 0.42); }
.week-hero-copy { display: flex; flex-direction: column; gap: 14px; }
.week-title { font-family: var(--font-display); font-weight: 500; font-size: clamp(2.2rem, 4.2vw, 3.7rem); line-height: 0.98; letter-spacing: -0.03em; margin: 0; }
.week-desc { font-size: 15.5px; line-height: 1.65; color: #c2c9bf; max-width: 64ch; margin: 0; }

.week-tabs { background: transparent !important; color: var(--muted) !important; border-bottom: 1px solid var(--line); width: 100%; }
.week-tabs .q-tabs__content { justify-content: flex-start !important; }
.week-tabs .q-tab { min-height: 47px; padding: 0 20px; font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 0.15em; text-transform: uppercase; color: var(--muted) !important; }
.week-tabs .q-tab--active { color: var(--paper) !important; }
.week-tabs .q-tab__indicator { background: var(--gold) !important; height: 3px; }
.week-tabs .q-tab .q-focus-helper { display: none; }
.q-tab-panels { background: transparent !important; }
.q-tab-panel { padding: 24px 0 0 !important; }

/* Buttons */
.q-btn { font-family: var(--font-mono); font-size: 10.5px !important; letter-spacing: 0.11em; text-transform: uppercase; border-radius: 7px !important; min-height: 40px; padding: 0 16px !important; box-shadow: none !important; }
.q-btn.btn-primary { background: var(--teal) !important; color: #05110d !important; font-weight: 600; }
.q-btn.btn-primary:hover { background: #4be0b6 !important; }
.q-btn.btn-outline { background: transparent !important; color: var(--paper) !important; border: 1px solid var(--line-strong) !important; }
.q-btn.btn-outline:hover { border-color: var(--teal) !important; color: var(--teal) !important; background: var(--teal-soft) !important; }
.q-btn.btn-ghost { background: transparent !important; color: var(--muted) !important; border: 1px solid transparent !important; }
.q-btn.btn-ghost:hover { color: var(--paper) !important; border-color: var(--line) !important; }
.q-btn.btn-danger { background: transparent !important; color: var(--clay) !important; border: 1px solid rgba(229, 138, 99, 0.35) !important; }
.q-btn.btn-danger:hover { background: var(--clay-soft) !important; }
.q-btn[disabled], .q-btn.disabled { opacity: .36 !important; }
.quiz-wrap > .q-btn { align-self: flex-start; }

/* Lab runner */
.run-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  padding: 16px 18px;
  border: 1px solid var(--line);
  border-radius: 13px 13px 0 0;
  background: rgba(17, 25, 20, 0.82);
}
.run-bar-spacer { flex: 1; }
.run-status { display: inline-flex; align-items: center; gap: 8px; font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted); }
.run-status .status-dot { background: var(--dim); }
.run-status.running .status-dot { background: var(--gold); box-shadow: 0 0 0 4px var(--gold-soft), 0 0 14px rgba(229, 195, 111, 0.55); animation: pulse 1.4s ease-in-out infinite; }
.run-status.done .status-dot { background: var(--teal); box-shadow: 0 0 0 4px var(--teal-soft); }
.run-status.failed .status-dot { background: var(--danger); box-shadow: 0 0 0 4px rgba(240, 141, 126, 0.12); }
.console-card { border: 1px solid var(--line); border-top: 0; border-radius: 0 0 14px 14px; overflow: hidden; background: #070b09; }
.console-head { display: flex; align-items: center; gap: 8px; padding: 10px 16px; border-bottom: 1px solid var(--line); background: rgba(255,255,255,.018); }
.console-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--line-strong); }
.console-title { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--dim); margin-left: 6px; }
.console-log {
  height: 472px;
  overflow-y: auto !important;
  padding: 16px 18px;
  background: transparent !important;
  font-family: var(--font-mono);
  font-size: 12px;
  line-height: 1.68;
  color: #cfd7cd;
}
.console-log .log-line { display: block !important; width: 100%; white-space: pre-wrap; overflow-wrap: anywhere; min-height: 0.7em; }
.console-log .log-default { color: #c6cec5; }
.console-log .log-dim { color: var(--dim); }
.console-log .log-ok { color: var(--teal); }
.console-log .log-info { color: #8fb9c9; }
.console-log .log-warn { color: var(--gold); }
.console-log .log-error { color: var(--danger); }
.console-log .log-tool { color: #d7b7e8; }
.console-log .log-claude { color: var(--clay); }
.console-log .log-section { color: var(--paper); font-weight: 500; }
.console-log .log-approval { color: var(--gold); }
.lab-note { font-size: 12.5px; line-height: 1.65; color: var(--muted); padding: 2px 2px 0; }
.lab-note strong { color: var(--paper); font-weight: 500; }
.lab-empty { color: var(--dim); font-family: var(--font-mono); font-size: 11.5px; line-height: 1.7; }

/* Markdown content */
.markdown-card { border: 1px solid var(--line); border-radius: 14px; padding: 28px 34px; background: rgba(15, 22, 17, 0.76); }
.nicegui-markdown { color: #ccd4ca; font-family: var(--font-body); font-size: 14px; line-height: 1.72; }
.nicegui-markdown h1, .nicegui-markdown h2, .nicegui-markdown h3 { font-family: var(--font-display); font-weight: 500; color: var(--paper); letter-spacing: -0.015em; line-height: 1.12; }
.nicegui-markdown h1 { font-size: 30px; margin: 0 0 18px; }
.nicegui-markdown h2 { font-size: 23px; margin: 32px 0 12px; padding-bottom: 8px; border-bottom: 1px solid var(--line); }
.nicegui-markdown h3 { font-size: 18px; margin: 24px 0 8px; color: var(--gold); }
.nicegui-markdown p { margin: 10px 0; }
.nicegui-markdown a { color: var(--teal) !important; text-decoration: underline; text-underline-offset: 3px; }
.nicegui-markdown code { font-family: var(--font-mono); font-size: 0.88em; color: var(--gold); background: rgba(229, 195, 111, 0.09); border: 1px solid rgba(229, 195, 111, 0.14); border-radius: 4px; padding: 1px 5px; }
.nicegui-markdown pre { background: #070b09 !important; border: 1px solid var(--line); border-radius: 10px; padding: 15px 17px; overflow-x: auto; }
.nicegui-markdown pre code { background: transparent; border: 0; padding: 0; color: #d5ddd3; }
.nicegui-markdown table { width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 12.5px; display: table; }
.nicegui-markdown th { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--gold); text-align: left; }
.nicegui-markdown th, .nicegui-markdown td { border: 1px solid var(--line); padding: 8px 10px; vertical-align: top; }
.nicegui-markdown tr:nth-child(even) td { background: rgba(255,255,255,.018); }
.nicegui-markdown blockquote { border-left: 2px solid var(--teal); margin: 14px 0; padding: 4px 0 4px 16px; color: var(--muted); }
.nicegui-markdown ul, .nicegui-markdown ol { padding-left: 22px; }
.nicegui-markdown li { margin: 4px 0; }
.nicegui-markdown hr { border: 0; border-top: 1px solid var(--line); margin: 28px 0; }

/* Lesson plan */
.lesson-plan { display: flex; flex-direction: column; gap: 22px; min-width: 0; max-width: 100%; }
.lesson-summary {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(260px, 0.8fr);
  gap: 28px;
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 28px 30px;
  background: linear-gradient(150deg, rgba(24, 34, 28, 0.9), rgba(13, 19, 15, 0.82));
}
.lesson-summary-copy { display: flex; flex-direction: column; gap: 12px; }
.lesson-heading {
  font-family: var(--font-display);
  font-size: clamp(1.9rem, 3vw, 2.7rem);
  font-weight: 500;
  line-height: 1.02;
  letter-spacing: -0.025em;
  margin: 0;
}
.lesson-summary-text { font-size: 14px; line-height: 1.7; color: #c2c9bf; margin: 0; max-width: 64ch; }
.lesson-summary-side { display: flex; flex-direction: column; gap: 16px; justify-content: space-between; align-items: flex-start; }
.lesson-project { border-left: 2px solid var(--gold); padding: 2px 0 2px 14px; display: flex; flex-direction: column; gap: 6px; }
.lesson-project-text { font-size: 12px; line-height: 1.6; color: var(--muted); }
.lesson-inline-md { display: inline; margin: 0 !important; font-family: var(--font-body) !important; font-size: inherit !important; line-height: inherit !important; color: inherit !important; }
.lesson-inline-md p { display: inline; margin: 0 !important; }
.lesson-inline-md code { font-family: var(--font-mono); font-size: 0.9em; color: var(--gold); background: rgba(229, 195, 111, 0.09); border: 1px solid rgba(229, 195, 111, 0.14); border-radius: 4px; padding: 1px 5px; }

.day-tabs { background: transparent !important; color: var(--muted) !important; border-bottom: 1px solid var(--line); width: 100%; max-width: 100%; overflow: hidden; }
.day-tabs .q-tabs__content { justify-content: flex-start !important; flex-wrap: nowrap; overflow-x: auto; max-width: 100%; }
.day-tabs .q-tab {
  min-height: 64px;
  padding: 0 22px;
  flex: 1 1 0;
  justify-content: center;
  font-family: var(--font-mono);
  font-size: 10.5px;
  letter-spacing: 0.12em;
  color: var(--muted) !important;
  text-transform: uppercase;
  white-space: nowrap;
}
.day-tabs .q-tab--active { color: var(--paper) !important; background: linear-gradient(180deg, transparent, rgba(229, 195, 111, 0.06)); }
.day-tabs .q-tab__indicator { background: var(--gold) !important; height: 3px; }
.day-tabs .q-tab .q-focus-helper { display: none; }
.day-panels { background: transparent !important; }
.day-panels .q-tab-panel { padding: 18px 0 0 !important; }
.day-plan { display: flex; flex-direction: column; gap: 20px; }
.day-head { display: flex; flex-direction: column; gap: 10px; }
.day-kicker { font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--gold); }
.day-title {
  font-family: var(--font-display);
  font-size: clamp(1.8rem, 3vw, 2.5rem);
  font-weight: 500;
  line-height: 1.04;
  letter-spacing: -0.02em;
  margin: 0;
  color: var(--paper);
}
.day-focus { font-size: 15px; line-height: 1.6; color: #c2c9bf; max-width: 70ch; margin: 0; }
.day-outcomes {
  border: 1px solid var(--line);
  border-radius: 12px;
  background: rgba(17, 25, 20, 0.72);
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.day-section-label { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--dim); }
.outcome-line { position: relative; padding-left: 20px; font-size: 13px; line-height: 1.55; color: #c8d0c6; }
.outcome-line::before { content: "✓"; position: absolute; left: 0; top: 0; color: var(--teal); font-family: var(--font-mono); font-size: 11px; }

.schedule-head { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; border-bottom: 1px solid var(--line); padding-bottom: 10px; flex-wrap: wrap; }
.schedule-title { font-family: var(--font-display); font-size: 22px; font-weight: 500; color: var(--paper); }
.schedule-summary { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.08em; color: var(--dim); }
.schedule { display: flex; flex-direction: column; gap: 12px; }
.study-block {
  display: grid;
  grid-template-columns: 126px minmax(0, 1fr);
  border: 1px solid var(--line);
  border-radius: 13px;
  background: rgba(15, 22, 17, 0.78);
  overflow: hidden;
}
.block-rail { display: flex; flex-direction: column; gap: 6px; padding: 18px 14px; border-right: 1px solid var(--line); background: rgba(255, 255, 255, 0.018); }
.block-time { font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 0.02em; color: var(--gold); white-space: nowrap; }
.block-duration { font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--dim); }
.block-main { padding: 16px 20px 18px; display: flex; flex-direction: column; gap: 10px; min-width: 0; }
.block-top { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.block-kind {
  display: inline-flex;
  align-items: center;
  padding: 3px 8px;
  border-radius: 999px;
  border: 1px solid var(--line-strong);
  font-family: var(--font-mono);
  font-size: 8.5px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
  background: rgba(255, 255, 255, 0.02);
}
.block-kind.kind-study, .block-kind.kind-recall { color: var(--teal); border-color: rgba(53, 208, 164, 0.32); background: var(--teal-soft); }
.block-kind.kind-build { color: var(--clay); border-color: rgba(229, 138, 99, 0.32); background: var(--clay-soft); }
.block-kind.kind-walkthrough, .block-kind.kind-lab { color: var(--gold); border-color: rgba(229, 195, 111, 0.32); background: var(--gold-soft); }
.block-kind.kind-synthesis { color: var(--paper); border-color: var(--line-strong); }
.block-title { font-family: var(--font-display); font-size: 19px; font-weight: 500; line-height: 1.15; letter-spacing: -0.01em; margin: 0; color: var(--paper); }
.block-body { min-width: 0; }
.block-markdown { font-size: 13px !important; line-height: 1.68 !important; color: #c7d0c6 !important; }
.block-markdown p { margin: 0 0 8px !important; }
.block-markdown p:last-child { margin-bottom: 0 !important; }
.block-markdown ul, .block-markdown ol { margin: 6px 0 0; }
.block-markdown li { margin: 3px 0; }
.block-tasks { display: flex; flex-direction: column; gap: 7px; border-top: 1px dashed var(--line); padding-top: 11px; }
.block-tasks-label { font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--clay); }
 .block-task { position: relative; padding-left: 16px; font-size: 12.5px; line-height: 1.55; color: #b9c4b9; }
 .block-task::before { content: "→"; position: absolute; left: 0; top: 1px; color: var(--dim); font-family: var(--font-mono); font-size: 10px; }
 .block-task-md { margin: 0 !important; font-size: 12.5px !important; line-height: 1.55 !important; color: #b9c4b9 !important; }
 .block-task-md p { display: inline; margin: 0 !important; }
 .block-task-md code { font-family: var(--font-mono); font-size: 0.9em; color: var(--gold); background: rgba(229, 195, 111, 0.09); border: 1px solid rgba(229, 195, 111, 0.14); border-radius: 4px; padding: 1px 5px; }

.lab-anchor {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  flex-wrap: wrap;
  border: 1px solid rgba(229, 195, 111, 0.24);
  border-radius: 12px;
  padding: 14px 18px;
  background: rgba(229, 195, 111, 0.055);
}
.lab-anchor-copy { display: flex; flex-direction: column; gap: 4px; }
.lab-anchor-note { font-size: 12px; color: var(--muted); line-height: 1.5; }
.lab-command { font-family: var(--font-mono); font-size: 11.5px; color: var(--gold); background: #070b09; border: 1px solid var(--line); border-radius: 7px; padding: 9px 12px; overflow-wrap: anywhere; }
.lesson-two-col { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 0.85fr); gap: 14px; }
.lesson-card {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 16px 18px;
  background: rgba(17, 25, 20, 0.78);
  display: flex;
  flex-direction: column;
  gap: 11px;
}
.checkpoint-card { border-left: 2px solid var(--gold); }
.deliverable-card { border-left: 2px solid var(--teal); }
.checkpoint-line { display: flex; align-items: flex-start; gap: 10px; }
.checkpoint-num { font-family: var(--font-mono); font-size: 9.5px; color: var(--gold); padding-top: 2px; flex: none; }
.checkpoint-text { font-size: 13px; line-height: 1.55; color: #c8d0c6; }
.deliverable-text { font-size: 13px; line-height: 1.65; color: #c8d0c6; }
.sources-card {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 16px 18px;
  background: rgba(17, 25, 20, 0.55);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.source-list { display: flex; flex-wrap: wrap; gap: 8px; }
.source-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid var(--line);
  border-radius: 999px;
  padding: 6px 11px;
  font-family: var(--font-mono);
  font-size: 9.5px;
  letter-spacing: 0.02em;
  color: var(--muted) !important;
  background: rgba(255, 255, 255, 0.018);
  text-decoration: none !important;
  transition: border-color 0.18s ease, color 0.18s ease, background 0.18s ease;
}
.source-link:hover { color: var(--teal) !important; border-color: rgba(53, 208, 164, 0.35); background: var(--teal-soft); }
.source-arrow { color: var(--dim); font-size: 11px; }
.lesson-readme { border: 1px solid var(--line); border-radius: 12px; background: rgba(15, 22, 17, 0.65); overflow: hidden; }
.lesson-readme .q-expansion-item__container { border-radius: 12px; }
.lesson-readme .q-item {
  min-height: 52px;
  padding: 0 18px;
  font-family: var(--font-mono);
  font-size: 10px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted) !important;
}
.lesson-readme .q-item.q-item--active, .lesson-readme .q-item:hover { color: var(--paper) !important; }
.lesson-readme-card { border: 0 !important; border-top: 1px solid var(--line) !important; border-radius: 0 !important; background: transparent !important; padding: 24px 26px !important; }

/* Quiz */
.quiz-wrap { display: flex; flex-direction: column; gap: 16px; }
.quiz-card { border: 1px solid var(--line); border-radius: 13px; padding: 20px 22px; background: rgba(17, 25, 20, 0.8); display: flex; flex-direction: column; gap: 11px; }
.quiz-qtop { display: flex; align-items: center; gap: 10px; }
.quiz-qnum { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--gold); }
.quiz-question { font-family: var(--font-display); font-size: 21px; line-height: 1.25; font-weight: 500; color: var(--paper); }
.quiz-radio .q-radio__inner { color: var(--muted); }
.quiz-radio .q-radio__label { font-size: 13.5px; line-height: 1.55; color: #c7d0c6; }
.quiz-radio .q-radio__inner--truthy { color: var(--teal) !important; }
.quiz-feedback { border-left: 2px solid var(--line-strong); padding: 7px 0 7px 13px; font-size: 12.5px; line-height: 1.6; color: var(--muted); }
.quiz-feedback.correct { border-left-color: var(--teal); color: #a9ded0; }
.quiz-feedback.wrong { border-left-color: var(--clay); color: #edb59f; }
.quiz-result { border: 1px solid rgba(229, 195, 111, 0.3); border-radius: 13px; padding: 20px 22px; background: var(--gold-soft); display: flex; align-items: center; gap: 18px; flex-wrap: wrap; }
.quiz-result-score { font-family: var(--font-display); font-size: 38px; line-height: 1; color: var(--gold); }
.quiz-result-copy { display: flex; flex-direction: column; gap: 3px; flex: 1; min-width: 200px; }
.quiz-result-title { font-family: var(--font-display); font-size: 20px; color: var(--paper); }
.quiz-result-detail { font-size: 12.5px; color: var(--muted); }

/* Dialog */
.approval-card {
  width: min(560px, calc(100vw - 36px));
  background: var(--panel-2) !important;
  color: var(--paper) !important;
  border: 1px solid var(--line-strong);
  border-radius: 15px !important;
  padding: 24px 26px !important;
  box-shadow: 0 30px 80px rgba(0,0,0,.6) !important;
}
.dialog-eyebrow { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--gold); }
.dialog-title { font-family: var(--font-display); font-size: 26px; font-weight: 500; line-height: 1.1; color: var(--paper); }
.dialog-body { font-family: var(--font-body); font-size: 13.5px; line-height: 1.65; color: #c2c9bf; white-space: pre-wrap; overflow-wrap: anywhere; }
.dialog-actions { display: flex; justify-content: flex-end; gap: 9px; margin-top: 6px; }

/* Footer */
.footer-note { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; border-top: 1px solid var(--line); padding-top: 18px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.08em; color: var(--dim); text-transform: uppercase; }

/* Reveal motion */
@keyframes reveal { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: .45; } }
.reveal-1 { animation: reveal .55s cubic-bezier(.2,.7,.2,1) both; }
.reveal-2 { animation: reveal .55s cubic-bezier(.2,.7,.2,1) .08s both; }
.reveal-3 { animation: reveal .55s cubic-bezier(.2,.7,.2,1) .16s both; }
.week-card { animation: reveal .5s cubic-bezier(.2,.7,.2,1) both; }

/* Scrollbars */
* { scrollbar-width: thin; scrollbar-color: rgba(242,238,223,.18) transparent; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-thumb { background: rgba(242,238,223,.18); border-radius: 999px; }
::-webkit-scrollbar-track { background: transparent; }

@media (max-width: 1080px) {
  .main { padding: 36px 34px 70px; }
  .hero-grid { grid-template-columns: 1fr; gap: 26px; }
  .status-grid { grid-template-columns: 1fr; }
  .lesson-summary { grid-template-columns: 1fr; gap: 20px; }
}
@media (max-width: 860px) {
  .app-shell { grid-template-columns: 1fr; }
  .sidebar { position: relative; height: auto; border-right: 0; border-bottom: 1px solid var(--line); padding: 20px 20px 16px; gap: 16px; }
  .nav-list { flex-direction: row; overflow-x: auto; padding-bottom: 2px; }
  .nav-link { flex: none; padding: 8px 10px; }
  .nav-sub, .sidebar-spacer, .sidebar-note, .status-card { display: none; }
  .main { padding: 28px 20px 56px; }
  .week-grid { grid-template-columns: 1fr; }
  .week-hero { grid-template-columns: 1fr; gap: 8px; }
  .week-hero-num { font-size: 4.6rem; }
  .markdown-card { padding: 20px 18px; }
  .console-log { height: 380px; }
  .lesson-summary { padding: 20px 18px; }
  .study-block { grid-template-columns: 1fr; }
  .block-rail { flex-direction: row; align-items: center; gap: 10px; border-right: 0; border-bottom: 1px solid var(--line); padding: 10px 16px; }
  .block-main { padding: 14px 16px 16px; }
  .lesson-two-col { grid-template-columns: 1fr; }
  .day-tabs .q-tab { min-height: 50px; padding: 0 8px; font-size: 9px; letter-spacing: 0.06em; }
  .lab-anchor { align-items: flex-start; }
  .lab-command { width: 100%; }
  .lesson-readme-card { padding: 20px 18px !important; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
}
</style>
"""
