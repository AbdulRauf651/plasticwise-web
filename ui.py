"""PlasticWise AI - look and feel (CSS + small HTML helpers).
Style: dark terminal / scanner look with a boot screen, bottom nav dock, scanning hero and typing console."""
import html
import streamlit as st

EMOJI = {"battery": "🔋", "biological": "🍎", "cardboard": "📦", "clothes": "👕", "glass": "🍾",
         "metal": "🥫", "paper": "📄", "plastic": "♻️", "shoes": "👟", "trash": "🗑️"}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root { --bg:#021613; --panel:rgba(8,44,35,.55); --line:rgba(74,222,128,.24); --neon:#4ade80; --mint:#86efac;
  --dim:#7aa690; --text:#d5f5e3; --orange:#fb923c; --red:#ef4444; --mono:'JetBrains Mono',monospace; }

html, body, [class*="css"], .stMarkdown, button, input { font-family:'Space Grotesk','Segoe UI',sans-serif; }
.stApp { background: radial-gradient(900px 560px at 8% 0%, rgba(34,197,94,.17), transparent 60%),
  radial-gradient(800px 560px at 100% 45%, rgba(20,184,166,.14), transparent 60%), var(--bg); background-attachment: fixed; color: var(--text); }
.stApp::before { content:""; position:fixed; inset:0; pointer-events:none; z-index:0; opacity:.5;
  background-image: linear-gradient(rgba(74,222,128,.045) 1px, transparent 1px), linear-gradient(90deg, rgba(74,222,128,.045) 1px, transparent 1px);
  background-size: 44px 44px; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility:hidden; height:0; }
.block-container { position:relative; z-index:2; max-width:1100px; padding-top:1.2rem; padding-bottom:7.5rem; }
h1,h2,h3 { color:var(--mint); font-weight:600; letter-spacing:-.5px; }

@keyframes fadeUp { from{opacity:0;transform:translateY(22px)} to{opacity:1;transform:none} }
@keyframes popIn { 0%{transform:scale(.9);opacity:0} 60%{transform:scale(1.04)} 100%{transform:scale(1);opacity:1} }
@keyframes blink { 50%{opacity:0} }
@keyframes type { to { width: calc(var(--c) * 1ch); } }
@keyframes scan { 0%{top:-6%} 100%{top:104%} }
@keyframes grow { from{width:0} to{width:var(--w)} }
@keyframes shine { 0%{transform:translateX(-120%) skewX(-20deg)} 60%,100%{transform:translateX(260%) skewX(-20deg)} }
@keyframes bootout { to{opacity:0;visibility:hidden} }
@keyframes bootln { from{opacity:0;transform:translateX(-8px)} to{opacity:1;transform:none} }
@keyframes bootbar { to{width:100%} }
@keyframes dockIn { from{opacity:0;transform:translate(-50%,40px)} to{opacity:1;transform:translate(-50%,0)} }
@keyframes found { 0%,34%{background:var(--red);color:#fff;box-shadow:0 0 18px rgba(239,68,68,.6)} 38%,66%{background:var(--orange);color:#2b1300;box-shadow:0 0 18px rgba(251,146,60,.6)}
  70%,100%{background:var(--neon);color:#032b17;box-shadow:0 0 22px rgba(74,222,128,.7)} }
@keyframes swapA { 0%,66%{opacity:1} 70%,100%{opacity:0} }
@keyframes swapB { 0%,66%{opacity:0} 70%,100%{opacity:1} }
@keyframes streamUp { to{transform:translateY(-50%)} }
@keyframes pulseBorder { 0%,100%{box-shadow:0 0 0 0 rgba(74,222,128,.35)} 50%{box-shadow:0 0 0 10px rgba(74,222,128,0)} }

/* ---------- boot screen (plays once on load) ---------- */
.boot { position:fixed; inset:0; z-index:99999; background:#01100e; display:flex; align-items:center; justify-content:center;
  font-family:var(--mono); color:var(--mint); animation: bootout .6s 2.9s forwards; pointer-events:none; }
.boot .in { width:min(520px,86vw); font-size:.85rem; line-height:1.9; }
.boot .in div { opacity:0; animation: bootln .35s both; }
.boot .in div:nth-child(1){animation-delay:.1s} .boot .in div:nth-child(2){animation-delay:.5s} .boot .in div:nth-child(3){animation-delay:.9s}
.boot .in div:nth-child(5){animation-delay:2.3s} .boot .in div:nth-child(6){animation-delay:2.5s}
.boot .pbar { height:8px; border:1px solid var(--line); border-radius:4px; margin:10px 0; opacity:1 !important; animation:none !important; overflow:hidden; }
.boot .pbar i { display:block; height:100%; width:0; background:var(--neon); animation: bootbar 1.9s .4s steps(20) forwards; }
.boot .ok { background:var(--neon); color:#032b17; display:inline-block; padding:0 8px; font-weight:600; }

/* ---------- brand ---------- */
.brand { font-weight:700; font-size:1.5rem; color:var(--mint); padding-top:8px; letter-spacing:-.4px; }
.brand span { color:var(--neon); }

/* ---------- radios: outlined pills (e.g. Photo source) ---------- */
div[role="radiogroup"] { gap:12px; flex-wrap:wrap; }
label[data-testid="stRadioOption"], label[data-baseweb="radio"] { position:relative; overflow:hidden; cursor:pointer; margin:0;
  background:var(--panel); border:1px solid var(--line); border-radius:999px; padding:11px 30px; justify-content:center;
  transition: transform .25s cubic-bezier(.2,.8,.2,1), box-shadow .25s, border-color .25s, background .25s; }
label[data-testid="stRadioOption"] p, label[data-baseweb="radio"] p { font-size:1.02rem !important; font-weight:600; margin:0; color:var(--text) !important; }
label[data-testid="stRadioOption"] > div:first-child, label[data-baseweb="radio"] > div:first-child,
label[data-baseweb="radio"] > span:first-child, label[data-baseweb="radio"] input + div {
  display:none !important; width:0 !important; height:0 !important; margin:0 !important; opacity:0 !important; position:absolute !important; }
label[data-testid="stRadioOption"]:hover, label[data-baseweb="radio"]:hover { transform:translateY(-3px); border-color:var(--neon); box-shadow:0 10px 26px rgba(74,222,128,.25); }
label[data-testid="stRadioOption"][data-selected="true"], label[data-baseweb="radio"]:has(input:checked) { background:var(--neon); border-color:var(--neon); animation:popIn .3s both; box-shadow:0 0 28px rgba(74,222,128,.45); }
label[data-testid="stRadioOption"][data-selected="true"] p, label[data-baseweb="radio"]:has(input:checked) p { color:#032b17 !important; font-weight:700; }

/* ---------- NAV DOCK: the radio in the same row as the brand floats at the bottom ---------- */
div[data-testid="stHorizontalBlock"]:has(.brand) div[data-testid="stRadio"] { position:fixed; bottom:22px; left:50%; transform:translateX(-50%); z-index:1000; width:auto !important;
  background:var(--mint); border-radius:24px; padding:7px; box-shadow:0 20px 50px rgba(0,0,0,.6), 0 0 44px rgba(74,222,128,.28);
  animation: dockIn .9s 3s cubic-bezier(.2,.8,.2,1) both; }
div[data-testid="stHorizontalBlock"]:has(.brand) div[role="radiogroup"] { gap:4px; flex-wrap:nowrap; justify-content:center; }
div[data-testid="stHorizontalBlock"]:has(.brand) label[data-baseweb="radio"], div[data-testid="stHorizontalBlock"]:has(.brand) label[data-testid="stRadioOption"] {
  background:transparent; border:none; border-radius:18px; padding:11px 26px; box-shadow:none; }
div[data-testid="stHorizontalBlock"]:has(.brand) label p { color:#06331c !important; }
div[data-testid="stHorizontalBlock"]:has(.brand) label:hover { background:rgba(3,43,23,.12); transform:translateY(-2px); box-shadow:none; }
div[data-testid="stHorizontalBlock"]:has(.brand) label[data-selected="true"], div[data-testid="stHorizontalBlock"]:has(.brand) label:has(input:checked) {
  background:#032b17; box-shadow:0 6px 18px rgba(3,43,23,.5); }
div[data-testid="stHorizontalBlock"]:has(.brand) label[data-selected="true"] p, div[data-testid="stHorizontalBlock"]:has(.brand) label:has(input:checked) p { color:var(--mint) !important; }

/* ---------- contrast + dot fixes (override everything above) ---------- */
label[data-baseweb="radio"] > *:not(input):not(:has([data-testid="stMarkdownContainer"])),
label[data-testid="stRadioOption"] > *:not(input):not(:has([data-testid="stMarkdownContainer"])) { display:none !important; }
label[data-baseweb="radio"] *, label[data-testid="stRadioOption"] * { color:var(--text) !important; font-weight:600; }
label[data-baseweb="radio"]:has(input:checked) *, label[data-testid="stRadioOption"][data-selected="true"] * { color:#032b17 !important; font-weight:700; }
/* dock: dark text on light bar, light text on dark selected pill */
div[data-testid="stHorizontalBlock"]:has(.brand) label * { color:#042f1a !important; font-size:1.04rem !important; letter-spacing:.2px; }
div[data-testid="stHorizontalBlock"]:has(.brand) div[data-testid="stRadio"] { background:#a7f3d0; padding:8px; }
div[data-testid="stHorizontalBlock"]:has(.brand) label { padding:12px 30px !important; min-width:104px; }
div[data-testid="stHorizontalBlock"]:has(.brand) label:hover { background:rgba(3,43,23,.14) !important; }
div[data-testid="stHorizontalBlock"]:has(.brand) label:has(input:checked), div[data-testid="stHorizontalBlock"]:has(.brand) label[data-selected="true"] {
  background:#032b17 !important; box-shadow:0 8px 20px rgba(3,43,23,.55), inset 0 0 0 1px rgba(134,239,172,.35); }
div[data-testid="stHorizontalBlock"]:has(.brand) label:has(input:checked) *, div[data-testid="stHorizontalBlock"]:has(.brand) label[data-selected="true"] * { color:#d1fae5 !important; }

/* ---------- hero: scanning scene ---------- */
.hero2 { position:relative; overflow:hidden; border-radius:26px; padding:60px 52px; margin:14px 0 26px; min-height:420px; display:flex; justify-content:space-between; gap:24px;
  background: linear-gradient(160deg, rgba(3,38,30,.95), rgba(2,22,19,.95)); border:1px solid var(--line); box-shadow:0 24px 60px rgba(0,0,0,.5); }
.scan-grid { position:absolute; inset:0; z-index:0; opacity:.55;
  background-image: linear-gradient(rgba(74,222,128,.18) 1px, transparent 1px), linear-gradient(90deg, rgba(74,222,128,.18) 1px, transparent 1px);
  background-size:26px 26px; -webkit-mask-image:linear-gradient(180deg, transparent 20%, #000 75%); mask-image:linear-gradient(180deg, transparent 20%, #000 75%); }
.scanline { position:absolute; left:0; right:0; height:90px; z-index:1; pointer-events:none; animation:scan 5.5s linear infinite;
  background:linear-gradient(180deg, transparent, rgba(74,222,128,.22), transparent); border-bottom:1px solid rgba(134,239,172,.5); }
.dtag { position:absolute; z-index:2; font-family:var(--mono); font-size:.68rem; font-weight:600; padding:4px 10px; border-radius:4px; white-space:nowrap; animation: found 7s infinite; }
.dtag i, .dtag b { font-style:normal; display:block; } .dtag i { animation:swapA 7s infinite; } .dtag b { position:absolute; left:10px; top:4px; animation:swapB 7s infinite; }
.dtag.a { left:44%; bottom:26%; } .dtag.b { left:60%; bottom:14%; animation-delay:1.2s; } .dtag.c { left:36%; bottom:8%; animation-delay:2.4s; }
.dtag.b i, .dtag.b b { animation-delay:1.2s; } .dtag.c i, .dtag.c b { animation-delay:2.4s; }
.hero-main { position:relative; z-index:3; max-width:560px; }
.hl { font-size:3.6rem; line-height:1.04; font-weight:600; color:var(--neon); letter-spacing:-1.5px; animation:fadeUp .9s 3s both; }
.cur { display:inline-block; width:.5em; height:.85em; margin-left:6px; background:var(--neon); vertical-align:-2px; animation:blink 1s steps(1) infinite; }
.hero-main p { font-size:1.06rem; line-height:1.7; color:var(--text); opacity:.85; margin:18px 0 0; animation:fadeUp .9s 3.2s both; }
.badges { display:flex; flex-wrap:wrap; gap:10px; margin-top:20px; animation:fadeUp .9s 3.4s both; }
.badges span { font-family:var(--mono); font-size:.76rem; padding:6px 12px; border:1px solid var(--line); border-radius:6px; background:rgba(74,222,128,.07); transition:all .2s; }
.badges span:hover { border-color:var(--neon); transform:translateY(-3px); }
.console { position:relative; z-index:3; width:250px; align-self:flex-start; font-family:var(--mono); font-size:.72rem; line-height:1.9; color:var(--mint);
  background:rgba(1,16,14,.7); border:1px solid var(--line); border-radius:10px; padding:0 14px 14px; backdrop-filter:blur(6px); animation:fadeUp .9s 3.3s both; }
.console .ctab { display:inline-block; margin:0 0 10px -14px; padding:4px 14px; border-bottom:2px solid var(--neon); color:var(--neon); font-size:.7rem; }
.console .ln { overflow:hidden; white-space:nowrap; width:0; animation:type 1.1s steps(24) forwards; }
.console .ln.d { color:var(--dim); } .console .ln.o { color:var(--orange); }

/* ---------- cards (terminal windows) ---------- */
.stats { display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:8px; }
.stat, .step, .card { position:relative; background:var(--panel); border:1px solid var(--line); border-radius:16px; padding:24px;
  backdrop-filter:blur(8px); box-shadow:0 10px 30px rgba(0,0,0,.3); transition:transform .3s cubic-bezier(.2,.8,.2,1), border-color .3s, box-shadow .3s; animation:fadeUp .7s both; overflow:hidden; }
.stat::before, .step::before, .card::before { content:""; position:absolute; left:0; right:0; top:0; height:2px; background:linear-gradient(90deg, transparent, var(--neon), transparent); transform:scaleX(0); transition:transform .5s; }
.stat:hover, .step:hover, .card:hover { transform:translateY(-6px); border-color:var(--neon); box-shadow:0 18px 40px rgba(74,222,128,.2); }
.stat:hover::before, .step:hover::before, .card:hover::before { transform:scaleX(1); }
.stat b { display:block; font-family:var(--mono); font-size:2.1rem; font-weight:600; color:var(--neon) !important; text-shadow:0 0 18px rgba(74,222,128,.4); }
.stat span { color:var(--dim); font-size:.92rem; }
.stat:nth-child(2){animation-delay:.1s} .stat:nth-child(3){animation-delay:.2s} .stat:nth-child(4){animation-delay:.3s}
.sec { font-size:1.6rem; font-weight:600; margin:36px 0 14px; color:var(--mint); }
.sec::before { content:"> "; font-family:var(--mono); color:var(--neon); }
.steps { display:grid; grid-template-columns:repeat(3,1fr); gap:18px; }
.step .n { width:42px; height:42px; border-radius:8px; background:var(--neon); color:#032b17; font-family:var(--mono); display:flex; align-items:center; justify-content:center; font-weight:700; margin-bottom:12px; transition:transform .4s; }
.step:hover .n { transform:rotate(90deg) scale(1.1); }
.step h4 { margin:0 0 6px; font-size:1.1rem; color:var(--mint); } .step p { margin:0; color:var(--dim); font-size:.94rem; line-height:1.6; }
.chips { display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:12px; }
.chip { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 10px; text-align:center; font-weight:600; transition:transform .25s, border-color .25s; animation:popIn .6s both; }
.chip:hover { transform:translateY(-5px) scale(1.05); border-color:var(--neon); }
.chip i { display:block; font-style:normal; font-size:2.1rem; margin-bottom:4px; }
.chip.hot { background:rgba(74,222,128,.16); border:2px solid var(--neon); box-shadow:0 0 24px rgba(74,222,128,.3); }

/* ---------- result ---------- */
.result { display:flex; align-items:center; gap:22px; border-radius:16px; padding:28px 32px; margin:18px 0; animation:popIn .6s both; border:1px solid var(--line); }
.result .big { font-size:3.8rem; } .result .body { flex:1; }
.result h2 { margin:0 0 4px; font-size:1.7rem; font-weight:700; color:inherit; } .result small { font-family:var(--mono); opacity:.85; }
.result.plastic { background:linear-gradient(120deg, #15803d, #4ade80); color:#032b17; box-shadow:0 0 44px rgba(74,222,128,.4); }
.result.other { background:var(--panel); border-left:6px solid var(--neon); }
.result.warn { background:rgba(251,146,60,.12); border-color:rgba(251,146,60,.4); border-left:6px solid var(--orange); }
.bar { height:12px; border-radius:3px; background:rgba(120,160,140,.2); overflow:hidden; margin-top:12px; }
.bar i { display:block; height:100%; width:var(--w); background:repeating-linear-gradient(90deg, var(--neon) 0 8px, rgba(74,222,128,.55) 8px 10px); animation:grow 1.2s cubic-bezier(.2,.8,.2,1) both; }
.result.plastic .bar { background:rgba(3,43,23,.25); } .result.plastic .bar i { background:repeating-linear-gradient(90deg, #032b17 0 8px, rgba(3,43,23,.6) 8px 10px); }
.result.warn .bar i { background:repeating-linear-gradient(90deg, var(--orange) 0 8px, rgba(251,146,60,.55) 8px 10px); }
.t3 { display:grid; grid-template-columns:130px 1fr 64px; gap:12px; align-items:center; margin:10px 0; font-weight:500; }
.t3 .bar { margin:0; height:14px; } .t3 em { font-family:var(--mono); font-style:normal; text-align:right; color:var(--dim); }
.tips ul { margin:8px 0 0; padding:0; list-style:none; } .tips li { padding:7px 0 7px 28px; position:relative; line-height:1.6; }
.tips li::before { content:"›"; position:absolute; left:4px; color:var(--neon); font-weight:700; font-family:var(--mono); }
.group { display:inline-block; font-family:var(--mono); background:rgba(74,222,128,.15); color:var(--neon); border:1px solid var(--line); border-radius:4px; padding:3px 12px; font-size:.78rem; }

/* ---------- streamlit widgets ---------- */
div[data-testid="stFileUploaderDropzone"] { border:2px dashed var(--neon); border-radius:16px; padding:28px 20px; background:rgba(74,222,128,.06); transition:all .25s; animation:pulseBorder 2.8s infinite; }
div[data-testid="stFileUploaderDropzone"]:hover { background:rgba(74,222,128,.14); transform:scale(1.01); }
div[data-testid="stMetric"] { background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:16px 20px; animation:fadeUp .6s both; transition:transform .25s; }
div[data-testid="stMetric"]:hover { transform:translateY(-4px); }
div[data-testid="stImage"] img { border-radius:16px; border:1px solid var(--line); box-shadow:0 14px 34px rgba(0,0,0,.5); }
div[data-testid="stCameraInput"] > div { border-radius:16px; overflow:hidden; }
.stButton > button, .stDownloadButton > button, div[data-testid="stFileUploaderDropzone"] button { position:relative; overflow:hidden; border-radius:10px; padding:12px 30px; font-size:1rem; font-weight:600;
  border:none; background:var(--neon); color:#032b17; transition:transform .2s, box-shadow .2s; }
.stButton > button::after, .stDownloadButton > button::after { content:""; position:absolute; top:0; bottom:0; left:0; width:40%; background:linear-gradient(90deg, transparent, rgba(255,255,255,.5), transparent); transform:translateX(-120%) skewX(-20deg); }
.stButton > button:hover, .stDownloadButton > button:hover { transform:translateY(-3px); box-shadow:0 12px 28px rgba(74,222,128,.45); color:#032b17; }
.stButton > button:hover::after, .stDownloadButton > button:hover::after { animation:shine .9s ease; }
.stButton > button:active { transform:scale(.97); }
.foot { text-align:center; color:var(--dim); font-family:var(--mono); font-size:.78rem; margin-top:44px; }

/* ---------- side log streams (wide screens only) ---------- */
.side { position:fixed; top:0; bottom:0; width:calc((100vw - 1100px) / 2 - 30px); z-index:1; pointer-events:none; overflow:hidden; display:none;
  -webkit-mask-image:linear-gradient(180deg, transparent, #000 18%, #000 82%, transparent); mask-image:linear-gradient(180deg, transparent, #000 18%, #000 82%, transparent); }
.side.l { left:0; text-align:right; padding-right:14px; } .side.r { right:0; padding-left:14px; }
.side .stream { font-family:var(--mono); font-size:.72rem; line-height:2.2; color:rgba(134,239,172,.38); animation:streamUp 40s linear infinite; }
.side.r .stream { animation-duration:55s; }
.side .stream b { color:var(--neon); font-weight:500; } .side .stream u { text-decoration:none; color:var(--orange); }
.side .vline { position:absolute; top:0; bottom:0; width:1px; background:linear-gradient(180deg, transparent, var(--line), transparent); }
.side.l .vline { right:0; } .side.r .vline { left:0; }
@media (min-width:1400px) { .side { display:block; } }

label[data-baseweb="radio"]:focus-within, .stButton > button:focus-visible { outline:3px solid rgba(74,222,128,.6); outline-offset:2px; }
@media (prefers-reduced-motion: reduce) { * { animation:none !important; transition:none !important; } .boot { display:none; } .console .ln { width:auto; } }

@media (max-width:800px) {
  .hero2 { padding:34px 22px; flex-direction:column; } .hl { font-size:2.3rem; } .console { display:none; } .dtag { display:none; }
  .stats { grid-template-columns:repeat(2,1fr); } .steps { grid-template-columns:1fr; }
  div[data-testid="stHorizontalBlock"]:has(.brand) div[data-testid="stRadio"] { max-width:94vw; overflow-x:auto; }
  div[data-testid="stHorizontalBlock"]:has(.brand) label[data-baseweb="radio"], div[data-testid="stHorizontalBlock"]:has(.brand) label[data-testid="stRadioOption"] { padding:10px 16px; }
}
</style>
"""

BOOT = ('<div class="boot"><div class="in">'
        '<div>LOAD  model     // mobilenetv2</div><div>LOAD  classes   // 10 waste types</div><div>LOAD  dataset   // 12,259 images</div>'
        '<div class="pbar"><i></i></div><div>Boot complete. Exit code 0</div><div><span class="ok">WELCOME TO PLASTICWISE</span></div></div></div>')

_LOG_L = ["LOAD plastic // <b>0.94</b>", "scan --class glass", "ok  cardboard", "LOAD battery // 0.88", "scan --class metal",
          "ok  paper", "<u>found</u> plastic bottle", "<b>recycle()</b> done", "scan --class shoes", "ok  clothes", "LOAD biological // 0.91", "scan --class trash"]
_LOG_R = ["0x1F model.predict(img)", "<b>top3</b> = [plastic, glass, metal]", "conf = 0.94", "<u>warn</u> low light", "tip = recycle(cls)",
          "ok  camera.capture()", "LOAD weights // <b>ready</b>", "scan --class paper", "ok  history.save()", "<b>status</b>: online", "img.resize(224,224)", "ok  normalize()"]


def _stream(lines):
    body = "".join(f"<div>{ln}</div>" for ln in lines)
    return f'<div class="stream">{body}{body}</div>'


SIDES = (f'<div class="side l"><div class="vline"></div>{_stream(_LOG_L)}</div>'
         f'<div class="side r"><div class="vline"></div>{_stream(_LOG_R)}</div>')


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(SIDES, unsafe_allow_html=True)
    st.markdown(BOOT, unsafe_allow_html=True)


def e(text):
    return html.escape(str(text))


def hero():
    return ('<div class="hero2"><div class="scan-grid"></div><div class="scanline"></div>'
            '<span class="dtag a"><i>PLASTIC · 94%</i><b>RECYCLE ✓</b></span>'
            '<span class="dtag b"><i>GLASS · 88%</i><b>SORTED ✓</b></span>'
            '<span class="dtag c"><i>METAL · 91%</i><b>SORTED ✓</b></span>'
            '<div class="hero-main"><div class="hl">Sort waste.<br>Find plastic.<br>Instantly.<span class="cur"></span></div>'
            '<p>Take a photo of any waste item. The AI tells you what it is and how to recycle it, '
            'with a special focus on finding plastic waste.</p>'
            '<div class="badges"><span>MobileNetV2</span><span>10 waste classes</span><span>Transfer learning</span></div></div>'
            '<div class="console"><div class="ctab">console.log</div>'
            '<div class="ln d" style="--c:24;animation-delay:3.4s">LOAD model // mobilenet</div>'
            '<div class="ln d" style="--c:22;animation-delay:4.2s">LOAD classes // 10</div>'
            '<div class="ln" style="--c:20;animation-delay:5s">img = camera.get();</div>'
            '<div class="ln" style="--c:26;animation-delay:5.8s">pred = model.predict(img)</div>'
            '<div class="ln o" style="--c:20;animation-delay:6.6s">if (pred == "plastic")</div>'
            '<div class="ln" style="--c:18;animation-delay:7.4s">&nbsp;&nbsp;tip = recycle();</div>'
            '<div class="ln d" style="--c:14;animation-delay:8.2s">status: ready</div></div></div>')


def stats(items):
    return '<div class="stats">' + "".join(f'<div class="stat"><b>{e(v)}</b><span>{e(l)}</span></div>' for v, l in items) + '</div>'


def steps():
    data = [("1", "Add a photo", "Upload a picture or take one with your camera."),
            ("2", "AI looks at it", "The model compares your photo with what it learned from 12,259 images."),
            ("3", "Get a tip", "See the top-3 guesses and a short recycling tip.")]
    return '<div class="steps">' + "".join(
        f'<div class="step"><div class="n">{n}</div><h4>{e(t)}</h4><p>{e(d)}</p></div>' for n, t, d in data) + '</div>'


def chips(class_names):
    return '<div class="chips">' + "".join(
        f'<div class="chip{" hot" if c == "plastic" else ""}" style="animation-delay:{i*0.05:.2f}s"><i>{EMOJI.get(c, "🗂️")}</i>{e(c.capitalize())}</div>'
        for i, c in enumerate(class_names)) + '</div>'


def result_card(kind, cls, conf, headline):
    pct = conf * 100
    return (f'<div class="result {kind}"><div class="big">{EMOJI.get(cls, "🗂️")}</div><div class="body">'
            f'<h2>{e(headline)}</h2><small>Confidence: {pct:.1f}%</small>'
            f'<div class="bar"><i style="--w:{pct:.1f}%"></i></div></div></div>')


def top3(rows):
    return "".join(
        f'<div class="t3"><span>{EMOJI.get(c, "")} {e(c.capitalize())}</span>'
        f'<div class="bar"><i style="--w:{p:.1f}%;animation-delay:{i*0.15:.2f}s"></i></div><em>{p:.1f}%</em></div>'
        for i, (c, p) in enumerate(rows))


def tips_card(g):
    return (f'<div class="card tips"><h4 style="margin:0 0 8px;color:var(--mint)">{e(g["title"])}</h4>'
            f'<span class="group">{e(g["group"])}</span><ul>' + "".join(f"<li>{e(t)}</li>" for t in g["tips"]) + '</ul></div>')


def card(title, body_html):
    return f'<div class="card"><h4 style="margin:0 0 8px;color:var(--mint)">{e(title)}</h4>{body_html}</div>'


def footer():
    return ('<div class="foot">PlasticWise AI is an educational prototype. Recycling rules differ from city to city, '
            'so please check your local rules.</div>')
