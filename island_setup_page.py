"""island_setup_page.py - the Island Setup window's page (island_setup.py shows it). Plain HTML/CSS/JS, nothing loaded from the internet."""
PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Island Setup</title>
<style>
:root{
  --bg:#0a0b0f;--bg2:#0f1117;--card:#151820;--card2:#1b1f2a;--in:#0d0f15;--line:rgba(255,255,255,.075);--line2:rgba(255,255,255,.14);
  --fg:#f0f2f8;--mut:#9199af;--dim:#5b6379;--acc:#a78bfa;--acc2:#c4b5fd;--ok:#4ade80;--warn:#fbbf24;--bad:#fb7185;
  --U:#ffd166;--T:#9aa5c4;--E:#f59e0b;--W:#ff7a4d;--M:#4fe0a0;--V:#c48bff;--H:#5aa2ff;--K:#5fd4c4;
  --soft:cubic-bezier(.22,1,.36,1);--mono:"Geist Mono",Consolas,ui-monospace,monospace;
}
@font-face{font-family:"Geist";src:url("fonts/Geist-Variable.woff2") format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"Geist Mono";src:url("fonts/GeistMono-Variable.woff2") format("woff2");font-weight:100 900;font-display:swap}
*{box-sizing:border-box;margin:0}
html,body{height:100%;overflow:hidden}
body{background:var(--bg);color:var(--fg);font:14px/1.45 "Geist","Segoe UI Variable Text","Segoe UI",system-ui,sans-serif;letter-spacing:-.006em;
  -webkit-font-smoothing:antialiased;overflow:hidden;user-select:none}
input,textarea,select,button{font:inherit;color:inherit;letter-spacing:inherit}
::selection{background:rgba(167,139,250,.35)}
::-webkit-scrollbar{width:10px}::-webkit-scrollbar-thumb{background:rgba(255,255,255,.08);border-radius:9px;border:3px solid var(--bg)}
::-webkit-scrollbar-thumb:hover{background:rgba(255,255,255,.16)}
svg.i{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex:none}

#app{display:grid;grid-template-columns:236px 1fr;grid-template-rows:100%;height:100%}
/* rail */
#rail{background:var(--bg2);border-right:1px solid var(--line);display:flex;flex-direction:column;padding:22px 14px 16px}
.brand{display:flex;align-items:center;gap:11px;padding:2px 8px 22px}
.mark{width:36px;height:36px;flex:none;filter:drop-shadow(0 6px 14px rgba(124,58,237,.35))}
.mark svg{width:100%;height:100%;display:block}
.brand b{display:block;font-size:15px;font-weight:650;letter-spacing:-.02em}
.brand small{display:block;color:var(--mut);font-size:12px;margin-top:-1px}
#steps{display:flex;flex-direction:column;gap:2px}
.st{display:flex;align-items:center;gap:11px;padding:9px 10px;border-radius:11px;color:var(--mut);cursor:pointer;border:0;background:none;text-align:left;
  transition:background .2s,color .2s}
.st:hover{background:rgba(255,255,255,.035);color:var(--fg)}
.st .n{width:26px;height:26px;border-radius:8px;display:grid;place-items:center;background:rgba(255,255,255,.04);border:1px solid var(--line);flex:none;transition:.25s var(--soft)}
.st .n svg.i{width:15px;height:15px}
.st.on{background:rgba(167,139,250,.1);color:var(--fg)}
.st.on .n{background:var(--acc);border-color:transparent;color:#0b0a12}
.st.saved .n{color:var(--ok);border-color:rgba(74,222,128,.28);background:rgba(74,222,128,.07)}
.st.on.saved .n{color:#0b0a12;background:var(--acc)}
.st span{flex:1;font-weight:500}
.st i{font-style:normal;font-size:11px;color:var(--ok);opacity:0;transition:opacity .3s}
.st.saved i{opacity:1}
.railfoot{margin-top:auto;padding:12px 10px 0;border-top:1px solid var(--line);font-size:12px;color:var(--mut);display:flex;align-items:center;gap:8px}
.dot{width:7px;height:7px;border-radius:50%;background:var(--dim);flex:none}
.dot.live{background:var(--ok);box-shadow:0 0 8px rgba(74,222,128,.6)}

/* main */
main{display:flex;flex-direction:column;min-width:0;min-height:0;height:100%;overflow:hidden}
header{padding:34px 44px 18px}
.eyebrow{font:500 11.5px var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--acc2);margin-bottom:9px}
h1{font-size:27px;line-height:1.15;font-weight:650;letter-spacing:-.03em}
header p{color:var(--mut);margin-top:8px;max-width:620px;font-size:14px}
#body{flex:1;min-height:0;overflow-y:auto;padding:6px 44px 28px;user-select:text}
#body.in>*{animation:rise .42s var(--soft) both}
#body.in>*:nth-child(2){animation-delay:.04s}#body.in>*:nth-child(3){animation-delay:.08s}#body.in>*:nth-child(4){animation-delay:.12s}
#body.in>*:nth-child(n+5){animation-delay:.16s}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
footer{display:flex;align-items:center;gap:10px;padding:14px 44px 18px;border-top:1px solid var(--line);background:linear-gradient(180deg,transparent,rgba(0,0,0,.18))}
#msg{font-size:13px;color:var(--bad);min-height:18px;display:flex;align-items:center;gap:8px;max-width:520px}
#msg.ok{color:var(--ok)}
.sp{flex:1}
button{cursor:pointer}
.btn{border:1px solid var(--line2);background:rgba(255,255,255,.03);border-radius:11px;padding:9px 16px;font-weight:550;display:inline-flex;align-items:center;gap:8px;
  transition:background .2s,border-color .2s,transform .15s,opacity .2s}
.btn:hover{background:rgba(255,255,255,.07)}
.btn:active{transform:scale(.97)}
.btn.pri{background:var(--acc);border-color:transparent;color:#0d0b16;padding:9px 20px}
.btn.pri:hover{background:var(--acc2)}
.btn.ghost{border-color:transparent;background:none;color:var(--mut)}
.btn.ghost:hover{color:var(--fg);background:rgba(255,255,255,.05)}
.btn[disabled]{opacity:.45;pointer-events:none}
.btn.sm{padding:6px 11px;font-size:13px;border-radius:9px}
.btn.add{border-style:dashed;color:var(--mut);width:100%;justify-content:center;padding:11px;border-radius:13px}
.btn.add:hover{color:var(--fg);border-color:rgba(167,139,250,.5);background:rgba(167,139,250,.06)}
.x{border:0;background:none;color:var(--dim);width:30px;height:30px;border-radius:9px;display:grid;place-items:center;flex:none}
.x:hover{color:var(--bad);background:rgba(251,113,133,.1)}

/* blocks */
.sec{margin:0 0 22px}
.sec>h3{font-size:12px;font-weight:600;color:var(--mut);text-transform:uppercase;letter-spacing:.07em;margin:0 0 10px;display:flex;align-items:center;gap:8px}
.sec>h3 em{font-style:normal;text-transform:none;letter-spacing:0;color:var(--dim);font-weight:500}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px}
.card+.card,.card+.btn.add{margin-top:10px}
.rows>.card+.card{margin-top:0}
.rows{display:flex;flex-direction:column;gap:10px}
.rows+.btn.add{margin-top:10px}
.line{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.line+.line{margin-top:12px}
.grow{flex:1;min-width:140px}
label.f{display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--mut);font-weight:500}
.inp,select.inp,textarea.inp{background:var(--in);border:1px solid var(--line2);border-radius:10px;padding:9px 12px;outline:none;min-width:0;width:100%;
  transition:border-color .2s,box-shadow .2s}
.inp::placeholder{color:var(--dim)}
.inp:focus{border-color:rgba(167,139,250,.7);box-shadow:0 0 0 3px rgba(167,139,250,.16)}
.inp.bad{border-color:rgba(251,113,133,.75);box-shadow:0 0 0 3px rgba(251,113,133,.12)}
input[type=time].inp,input[type=date].inp{font-family:var(--mono);font-size:13px;color-scheme:dark;width:auto}
input[type=time].inp{width:118px}
input[type=date].inp{width:160px}
select.inp{appearance:none;padding-right:30px;cursor:pointer;color-scheme:dark;width:auto;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%239199af' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E");
  background-repeat:no-repeat;background-position:right 10px center}
textarea.inp{resize:vertical;min-height:110px;font-family:var(--mono);font-size:12.5px;line-height:1.6}
.hint{font-size:12.5px;color:var(--dim);margin-top:8px}
.hint b{color:var(--mut);font-weight:550}
.mono{font-family:var(--mono)}
.dash{color:var(--dim)}

/* day chips */
.days{display:inline-flex;gap:4px;flex-wrap:wrap}
.day{width:40px;height:32px;border-radius:9px;border:1px solid var(--line2);background:transparent;color:var(--mut);font-size:12px;font-weight:600;transition:.18s var(--soft)}
.day:hover{color:var(--fg);border-color:rgba(255,255,255,.28)}
.day.on{background:var(--c,var(--acc));border-color:transparent;color:#0c0b10}
.days.bad .day{border-color:rgba(251,113,133,.6)}
/* segmented type */
.seg{display:inline-flex;background:var(--in);border:1px solid var(--line2);border-radius:11px;padding:3px;gap:2px}
.seg button{border:0;background:none;color:var(--dim);border-radius:8px;height:30px;padding:0 10px;display:flex;align-items:center;gap:6px;font-size:12.5px;font-weight:550;transition:.18s}
.seg button:hover{color:var(--fg)}
.seg button.on{background:color-mix(in srgb,var(--c) 18%,transparent);color:var(--c)}
.seg button svg.i{width:16px;height:16px}
.seg button span{display:none}
.seg button.on span{display:inline}
/* toggle */
.tg{display:inline-flex;align-items:center;gap:10px;cursor:pointer;color:var(--fg);font-weight:500}
.tg input{display:none}
.tg .sw{width:40px;height:23px;border-radius:99px;background:rgba(255,255,255,.12);position:relative;transition:background .25s;flex:none}
.tg .sw:after{content:"";position:absolute;left:3px;top:3px;width:17px;height:17px;border-radius:50%;background:#fff;transition:transform .3s var(--soft);box-shadow:0 1px 3px rgba(0,0,0,.4)}
.tg input:checked+.sw{background:var(--acc)}
.tg input:checked+.sw:after{transform:translateX(17px)}
.bell{border:1px solid var(--line2);background:none;color:var(--dim);width:34px;height:34px;border-radius:10px;display:grid;place-items:center}
.bell.on{color:var(--warn);border-color:rgba(251,191,36,.35);background:rgba(251,191,36,.08)}
.bell svg.i{width:16px;height:16px}
.big-toggle{display:flex;align-items:center;gap:14px;padding:16px 18px;margin-bottom:22px}
.big-toggle .ico{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;background:color-mix(in srgb,var(--c) 15%,transparent);color:var(--c);flex:none}
.big-toggle .ico svg.i{width:21px;height:21px}
.big-toggle b{display:block;font-weight:600}
.big-toggle small{display:block;color:var(--mut);font-size:12.5px}
.big-toggle .tg{margin-left:auto}

/* welcome */
.hero{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:4px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px}
.tile .ico{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:color-mix(in srgb,var(--c) 14%,transparent);color:var(--c);margin-bottom:12px}
.tile b{display:block;font-weight:600;margin-bottom:3px}
.tile small{color:var(--mut);font-size:12.5px;display:block}
.note{display:flex;gap:12px;align-items:flex-start;margin-top:16px;padding:14px 16px;border-radius:14px;background:rgba(167,139,250,.07);border:1px solid rgba(167,139,250,.16);color:var(--mut);font-size:13px}
.note svg.i{color:var(--acc2);margin-top:1px}
.note b{color:var(--fg);font-weight:550}
.note.warn{background:rgba(251,191,36,.06);border-color:rgba(251,191,36,.18)}
.note.warn svg.i{color:var(--warn)}

/* city */
.searchbar{display:flex;gap:8px}
.results{display:flex;flex-direction:column;gap:6px;margin-top:10px}
.res{display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:12px;border:1px solid var(--line);background:var(--card);text-align:left;transition:.18s}
.res:hover{border-color:rgba(167,139,250,.45);background:var(--card2)}
.res b{font-weight:600}
.res small{color:var(--mut);font-size:12.5px}
.res .cc{margin-left:auto;font:600 11px var(--mono);color:var(--dim)}
.city{display:flex;align-items:center;gap:14px}
.city .ico{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;background:rgba(167,139,250,.12);color:var(--acc2);flex:none}
.city b{font-size:17px;font-weight:650;letter-spacing:-.02em;display:block}
.city small{color:var(--mut);font:12px var(--mono)}
.link{border:0;background:none;color:var(--acc2);padding:0;font-size:12.5px;text-decoration:underline;text-underline-offset:3px;text-decoration-color:rgba(196,181,253,.35)}
.link:hover{color:#fff}

/* rows */
.row{padding:14px}
.row .top{display:flex;gap:8px;align-items:center}
.row .bot{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:10px}
.lbl{font-size:12px;color:var(--dim);font-weight:500}
.empty{text-align:center;padding:26px 16px;color:var(--mut);border:1px dashed var(--line2);border-radius:16px}
.empty svg.i{width:26px;height:26px;color:var(--dim);margin-bottom:8px}
.empty b{display:block;color:var(--fg);font-weight:600;margin-bottom:3px}

/* water */
.water{display:grid;grid-template-columns:150px 1fr;gap:22px;align-items:center}
.wbig{font:600 40px/1 var(--mono);letter-spacing:-.04em;color:var(--H)}
.wbig small{font-size:16px;color:var(--mut);margin-left:4px;letter-spacing:0}
.wglass{display:flex;gap:4px;margin-top:10px}
.wglass i{width:9px;height:20px;border-radius:3px;background:rgba(90,162,255,.14)}
.wglass i.f{background:var(--H)}
input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:6px;border-radius:9px;background:rgba(255,255,255,.08);outline:none}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 0 0 5px rgba(90,162,255,.25);cursor:pointer}

/* gym */
.wk{display:flex;gap:14px;align-items:flex-start}
.badge{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;font:700 14px var(--mono);background:rgba(255,122,77,.14);color:var(--W);flex:none}
.wk .body{flex:1;min-width:0;display:flex;flex-direction:column;gap:8px}

/* study */
.subj{border-left:3px solid var(--c)}
.subj .head{display:flex;gap:10px;align-items:center}
.sdot{width:10px;height:10px;border-radius:50%;background:var(--c);flex:none;box-shadow:0 0 10px color-mix(in srgb,var(--c) 55%,transparent)}
.pace{font-size:12.5px;margin-top:8px;color:var(--mut);display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.pace .ok{color:var(--ok)}.pace .warn{color:var(--warn)}
.plan{display:flex;flex-direction:column;gap:0;padding:6px 16px}
.pday{display:flex;gap:12px;align-items:center;padding:9px 0;border-bottom:1px solid var(--line);min-height:52px}
.pday:last-child{border-bottom:0}
.pday>b{width:44px;font-size:12.5px;color:var(--mut);font-weight:600;flex:none}
.slots{display:flex;gap:6px;flex-wrap:wrap;flex:1;align-items:center}
.slot{display:flex;align-items:center;gap:4px;padding:3px 3px 3px 8px;border-radius:10px;background:color-mix(in srgb,var(--c) 12%,var(--in));border:1px solid color-mix(in srgb,var(--c) 30%,transparent)}
.slot select,.slot input{border:0;background:transparent;outline:none;padding:3px 2px}
.slot select{appearance:none;color:var(--c);font-weight:600;font-size:12.5px;cursor:pointer;color-scheme:dark}
.slot input[type=time]{font:12px var(--mono);color:var(--fg);color-scheme:dark;width:96px}
.slot .x{width:24px;height:24px}
.slot .x svg.i{width:13px;height:13px}
.plus{width:30px;height:30px;border-radius:9px;border:1px dashed var(--line2);background:none;color:var(--dim);display:grid;place-items:center}
.plus:hover{color:var(--acc2);border-color:rgba(167,139,250,.55)}
.plus svg.i{width:15px;height:15px}

/* speed & RAM */
.presets{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:22px}
.pre{border:1px solid var(--line2);background:var(--card);border-radius:16px;padding:16px;text-align:left;display:flex;flex-direction:column;gap:6px;
  transition:border-color .2s,background .2s,transform .15s}
.pre:hover{border-color:rgba(167,139,250,.45)}
.pre:active{transform:scale(.985)}
.pre.on{border-color:var(--acc);background:color-mix(in srgb,var(--acc) 10%,var(--card));box-shadow:0 0 0 3px rgba(167,139,250,.15)}
.pre b{font-size:15px;font-weight:650;display:flex;align-items:center;gap:8px}
.pre b i{font:600 10.5px var(--mono);font-style:normal;color:#0d0b16;background:var(--acc2);border-radius:99px;padding:2px 7px;letter-spacing:.02em}
.pre small{color:var(--mut);font-size:12.5px;line-height:1.4}
.pre .gb{font:600 20px var(--mono);letter-spacing:-.03em;margin-top:4px}
.pre .gb span{font-size:12px;color:var(--mut);margin-left:3px;letter-spacing:0}
.feat{display:flex;align-items:center;gap:14px;padding:13px 16px}
.feat .ico{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:color-mix(in srgb,var(--c) 14%,transparent);color:var(--c);flex:none}
.feat b{display:block;font-weight:600}
.feat small{display:block;color:var(--mut);font-size:12.5px}
.feat .mb{margin-left:auto;font:500 12.5px var(--mono);color:var(--mut);white-space:nowrap}
.feat .tg{margin-left:14px}
.feat.off .mb{opacity:.45;text-decoration:line-through}
.total{display:flex;align-items:center;gap:18px}
.total .big2{font:650 34px var(--mono);letter-spacing:-.04em}
.total .big2 span{font-size:15px;color:var(--mut);margin-left:4px;letter-spacing:0}
.meter{flex:1;height:10px;border-radius:99px;background:rgba(255,255,255,.07);overflow:hidden;position:relative}
.meter i{position:absolute;left:0;top:0;bottom:0;border-radius:99px;background:linear-gradient(90deg,var(--ok),var(--acc));transition:width .5s var(--soft)}
/* done */
.sum{display:flex;flex-direction:column;gap:8px}
.si{display:flex;align-items:center;gap:14px;padding:13px 16px;border-radius:14px;background:var(--card);border:1px solid var(--line)}
.si .ico{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:color-mix(in srgb,var(--c) 14%,transparent);color:var(--c);flex:none}
.si b{display:block;font-weight:600}
.si small{display:block;color:var(--mut);font-size:12.5px}
.si .st2{margin-left:auto;font:500 11.5px var(--mono);color:var(--dim)}
.si .st2.ok{color:var(--ok)}
.si .go{margin-left:6px}

#toast{position:fixed;right:22px;top:18px;background:#1c2130;border:1px solid var(--line2);border-radius:12px;padding:10px 14px;font-size:13px;display:flex;gap:8px;align-items:center;
  box-shadow:0 12px 30px rgba(0,0,0,.4);opacity:0;transform:translateY(-8px);transition:.35s var(--soft);pointer-events:none}
#toast.on{opacity:1;transform:none}
#toast svg.i{color:var(--ok);width:16px;height:16px}
.spin{width:15px;height:15px;border-radius:50%;border:2px solid rgba(255,255,255,.2);border-top-color:#fff;animation:sp .7s linear infinite;flex:none}
@keyframes sp{to{transform:rotate(360deg)}}
#boot{position:fixed;inset:0;display:grid;place-items:center;background:var(--bg);z-index:9;transition:opacity .4s}
#boot.gone{opacity:0;pointer-events:none}
@media (max-width:860px){#app{grid-template-columns:72px 1fr}.st span,.st i,.brand div,.railfoot span{display:none}.hero{grid-template-columns:1fr 1fr}}
</style>
</head>
<body>
<div id="boot"><div class="spin"></div></div>
<div id="app">
  <aside id="rail">
    <div class="brand"><div class="mark"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"> <defs> <linearGradient id="msky" x1="0" y1="0" x2=".55" y2="1"><stop offset="0" stop-color="#e4dcff"/><stop offset=".42" stop-color="#a78bfa"/><stop offset="1" stop-color="#7c3aed"/></linearGradient> <linearGradient id="msea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4f46e5"/><stop offset="1" stop-color="#2e2486"/></linearGradient> <radialGradient id="msun" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffffff"/><stop offset=".22" stop-color="#fdf4ff" stop-opacity=".95"/><stop offset=".5" stop-color="#f0abfc" stop-opacity=".55"/><stop offset="1" stop-color="#c084fc" stop-opacity="0"/></radialGradient> <radialGradient id="mhi" cx="28%" cy="10%" r="70%"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient> <clipPath id="mc"><path d="M250.0 128.0 L249.9 165.5 L249.7 177.4 L249.4 186.1 L248.9 193.1 L248.3 199.0 L247.6 204.3 L246.7 208.9 L245.7 213.1 L244.5 217.0 L243.2 220.5 L241.7 223.7 L240.1 226.6 L238.3 229.4 L236.3 231.9 L234.2 234.2 L231.9 236.3 L229.4 238.3 L226.6 240.1 L223.7 241.7 L220.5 243.2 L217.0 244.5 L213.1 245.7 L208.9 246.7 L204.3 247.6 L199.0 248.3 L193.1 248.9 L186.1 249.4 L177.4 249.7 L165.5 249.9 L128.0 250.0 L90.5 249.9 L78.6 249.7 L69.9 249.4 L62.9 248.9 L57.0 248.3 L51.7 247.6 L47.1 246.7 L42.9 245.7 L39.0 244.5 L35.5 243.2 L32.3 241.7 L29.4 240.1 L26.6 238.3 L24.1 236.3 L21.8 234.2 L19.7 231.9 L17.7 229.4 L15.9 226.6 L14.3 223.7 L12.8 220.5 L11.5 217.0 L10.3 213.1 L9.3 208.9 L8.4 204.3 L7.7 199.0 L7.1 193.1 L6.6 186.1 L6.3 177.4 L6.1 165.5 L6.0 128.0 L6.1 90.5 L6.3 78.6 L6.6 69.9 L7.1 62.9 L7.7 57.0 L8.4 51.7 L9.3 47.1 L10.3 42.9 L11.5 39.0 L12.8 35.5 L14.3 32.3 L15.9 29.4 L17.7 26.6 L19.7 24.1 L21.8 21.8 L24.1 19.7 L26.6 17.7 L29.4 15.9 L32.3 14.3 L35.5 12.8 L39.0 11.5 L42.9 10.3 L47.1 9.3 L51.7 8.4 L57.0 7.7 L62.9 7.1 L69.9 6.6 L78.6 6.3 L90.5 6.1 L128.0 6.0 L165.5 6.1 L177.4 6.3 L186.1 6.6 L193.1 7.1 L199.0 7.7 L204.3 8.4 L208.9 9.3 L213.1 10.3 L217.0 11.5 L220.5 12.8 L223.7 14.3 L226.6 15.9 L229.4 17.7 L231.9 19.7 L234.2 21.8 L236.3 24.1 L238.3 26.6 L240.1 29.4 L241.7 32.3 L243.2 35.5 L244.5 39.0 L245.7 42.9 L246.7 47.1 L247.6 51.7 L248.3 57.0 L248.9 62.9 L249.4 69.9 L249.7 78.6 L249.9 90.5 L250.0 128.0Z"/></clipPath> <filter id="mb" x="-10%" y="-200%" width="120%" height="500%"><feGaussianBlur stdDeviation="2.20"/></filter> <filter id="md" x="-20%" y="-50%" width="140%" height="220%"><feDropShadow dx="0" dy="9.00" stdDeviation="9.00" flood-color="#1e1048" flood-opacity=".5"/></filter> </defs> <g clip-path="url(#mc)"> <rect width="256" height="256" fill="url(#msky)"/> <rect width="256" height="256" fill="url(#mhi)"/> <ellipse cx="128.0" cy="178" rx="151.04" ry="82.0" fill="url(#msun)"/> <rect x="0" y="178" width="256" height="80" fill="url(#msea)"/> <rect x="0" y="176.5" width="256" height="3.0" fill="#fff" filter="url(#mb)"/> <rect x="0" y="177.0" width="256" height="1.6" fill="#fff"/> <rect x="74.0" y="191.0" width="108.0" height="5.0" rx="2.5" fill="#fff" opacity=".45"/> <rect x="94.0" y="204.0" width="68.0" height="4.0" rx="2.0" fill="#fff" opacity=".28"/> <rect x="110.0" y="215.0" width="36.0" height="3.0" rx="1.5" fill="#fff" opacity=".16"/> </g> <rect x="38.0" y="92" width="180" height="62.0" rx="31.0" fill="#09090d" filter="url(#md)"/> <rect x="38.75" y="92.75" width="178.5" height="60.5" rx="30.25" fill="none" stroke="#fff" stroke-opacity=".1" stroke-width="1.5"/> <circle cx="70.0" cy="123.0" r="14.0" fill="#fff"/> <rect x="100.0" y="117.0" width="60.0" height="12.0" rx="6.0" fill="#fff" opacity=".2"/> <circle cx="189.0" cy="123.0" r="7.5" fill="#4ade80"/> <path d="M250.0 128.0 L249.9 165.5 L249.7 177.4 L249.4 186.1 L248.9 193.1 L248.3 199.0 L247.6 204.3 L246.7 208.9 L245.7 213.1 L244.5 217.0 L243.2 220.5 L241.7 223.7 L240.1 226.6 L238.3 229.4 L236.3 231.9 L234.2 234.2 L231.9 236.3 L229.4 238.3 L226.6 240.1 L223.7 241.7 L220.5 243.2 L217.0 244.5 L213.1 245.7 L208.9 246.7 L204.3 247.6 L199.0 248.3 L193.1 248.9 L186.1 249.4 L177.4 249.7 L165.5 249.9 L128.0 250.0 L90.5 249.9 L78.6 249.7 L69.9 249.4 L62.9 248.9 L57.0 248.3 L51.7 247.6 L47.1 246.7 L42.9 245.7 L39.0 244.5 L35.5 243.2 L32.3 241.7 L29.4 240.1 L26.6 238.3 L24.1 236.3 L21.8 234.2 L19.7 231.9 L17.7 229.4 L15.9 226.6 L14.3 223.7 L12.8 220.5 L11.5 217.0 L10.3 213.1 L9.3 208.9 L8.4 204.3 L7.7 199.0 L7.1 193.1 L6.6 186.1 L6.3 177.4 L6.1 165.5 L6.0 128.0 L6.1 90.5 L6.3 78.6 L6.6 69.9 L7.1 62.9 L7.7 57.0 L8.4 51.7 L9.3 47.1 L10.3 42.9 L11.5 39.0 L12.8 35.5 L14.3 32.3 L15.9 29.4 L17.7 26.6 L19.7 24.1 L21.8 21.8 L24.1 19.7 L26.6 17.7 L29.4 15.9 L32.3 14.3 L35.5 12.8 L39.0 11.5 L42.9 10.3 L47.1 9.3 L51.7 8.4 L57.0 7.7 L62.9 7.1 L69.9 6.6 L78.6 6.3 L90.5 6.1 L128.0 6.0 L165.5 6.1 L177.4 6.3 L186.1 6.6 L193.1 7.1 L199.0 7.7 L204.3 8.4 L208.9 9.3 L213.1 10.3 L217.0 11.5 L220.5 12.8 L223.7 14.3 L226.6 15.9 L229.4 17.7 L231.9 19.7 L234.2 21.8 L236.3 24.1 L238.3 26.6 L240.1 29.4 L241.7 32.3 L243.2 35.5 L244.5 39.0 L245.7 42.9 L246.7 47.1 L247.6 51.7 L248.3 57.0 L248.9 62.9 L249.4 69.9 L249.7 78.6 L249.9 90.5 L250.0 128.0Z" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width="2"/> </svg></div><div><b>Island</b><small>Setup</small></div></div>
    <nav id="steps"></nav>
    <div class="railfoot"><i class="dot" id="isdot"></i><span id="isl">…</span></div>
  </aside>
  <main>
    <header><div class="eyebrow" id="eyebrow"></div><h1 id="title"></h1><p id="sub"></p></header>
    <section id="body"></section>
    <footer>
      <div id="msg"></div><div class="sp"></div>
      <button class="btn ghost" id="back">Back</button>
      <button class="btn ghost" id="skip">Skip</button>
      <button class="btn pri" id="next">Next</button>
    </footer>
  </main>
</div>
<div id="toast"></div>
<script>
"use strict";
// ------------------------------------------------------------------ icons (all drawn here, nothing loaded)
const IC = {
  spark:'<path d="M12 3.5l1.9 5.1 5.1 1.9-5.1 1.9L12 17.5l-1.9-5.1L5 10.5l5.1-1.9z"/><path d="M18.5 15.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z"/>',
  pin:'<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
  cal:'<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
  drop:'<path d="M12 3.2s6.2 6.6 6.2 11.1a6.2 6.2 0 0 1-12.4 0C5.8 9.8 12 3.2 12 3.2z"/>',
  fork:'<path d="M7 3v7.5a2 2 0 0 0 4 0V3M9 12.5V21M17 21V3c-2.2 1.3-3.2 4-3.2 7.2 0 2.3 1.2 3.3 3.2 3.3"/>',
  pill:'<rect x="2.8" y="8.8" width="18.4" height="6.4" rx="3.2" transform="rotate(-38 12 12)"/><path d="M9.2 8.4l5.6 7.2"/>',
  gym:'<path d="M6.5 7.5v9M17.5 7.5v9M3.5 10v4M20.5 10v4M6.5 12h11"/>',
  book:'<path d="M5 4.5h10.5a3 3 0 0 1 3 3V20H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h10.5"/>',
  flag:'<path d="M5.5 21V4M5.5 4.5H17l-2.2 4 2.2 4H5.5"/>',
  check:'<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  plus:'<path d="M12 5v14M5 12h14"/>',
  x:'<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
  bell:'<path d="M6.2 16.2V11a5.8 5.8 0 0 1 11.6 0v5.2l1.6 2H4.6z"/><path d="M10 20.6a2.1 2.1 0 0 0 4 0"/>',
  cls:'<path d="M2.8 9.2L12 4.5l9.2 4.7L12 14z"/><path d="M6.8 11.4v4.4c2.6 2.2 7.8 2.2 10.4 0v-4.4M21.2 9.2v5"/>',
  online:'<rect x="3" y="4.5" width="18" height="12" rx="2.2"/><path d="M8.5 20h7M12 16.5V20"/>',
  work:'<rect x="3" y="7.2" width="18" height="12.8" rx="2.6"/><path d="M9 7.2V5.6A1.6 1.6 0 0 1 10.6 4h2.8A1.6 1.6 0 0 1 15 5.6v1.6M3 12.5h18"/>',
  trip:'<rect x="5" y="3.5" width="14" height="14" rx="3"/><path d="M5 10.5h14M8.5 17.5V20.5M15.5 17.5V20.5"/><circle cx="8.6" cy="14" r=".8" fill="currentColor"/><circle cx="15.4" cy="14" r=".8" fill="currentColor"/>',
  brk:'<path d="M5 9h11v4.5a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5zM16 10h1.4a2.6 2.6 0 0 1 0 5.2H16M8.5 3.5V6M12 3.5V6"/>',
  search:'<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
  moon:'<path d="M19.5 14.6A7.6 7.6 0 0 1 9.4 4.5a7.6 7.6 0 1 0 10.1 10.1z"/>',
  sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.4 5.4l1.5 1.5M17.1 17.1l1.5 1.5M5.4 18.6l1.5-1.5M17.1 6.9l1.5-1.5"/>',
  walk:'<circle cx="13.5" cy="4.5" r="1.9"/><path d="M9.5 21l2.4-6.2 3 3V21M8 11.5l3.4-3.4 3 2.9 3.3.8M11.4 8.1l-.9 6.7"/>',
  info:'<circle cx="12" cy="12" r="8.6"/><path d="M12 11v5.2M12 7.8v.2"/>',
  warn:'<path d="M12 4l9 16H3z"/><path d="M12 10v4.2M12 17v.2"/>',
  isl:'<rect x="3" y="8.5" width="18" height="7" rx="3.5"/><circle cx="16.8" cy="12" r="1.3" fill="currentColor"/>',
  bolt:'<path d="M13.2 2.8 5 13.4h6.3l-1 7.8 8.4-10.8h-6.3z"/>',
  chip:'<rect x="6" y="6" width="12" height="12" rx="2.5"/><path d="M9.5 6V3.5M14.5 6V3.5M9.5 20.5V18M14.5 20.5V18M6 9.5H3.5M6 14.5H3.5M20.5 9.5H18M20.5 14.5H18"/>',
  copy:'<rect x="8.5" y="8.5" width="11.5" height="11.5" rx="2.5"/><path d="M15.5 8.5V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v7.5a2 2 0 0 0 2 2h2.5"/>',
};
function ic(n){const s=document.createElementNS("http://www.w3.org/2000/svg","svg");s.setAttribute("viewBox","0 0 24 24");s.setAttribute("class","i");s.innerHTML=IC[n]||"";return s}
function h(tag,a,...kids){
  const el=document.createElement(tag);
  for(const [k,v] of Object.entries(a||{})){
    if(v==null||v===false)continue;
    if(k==="class")el.className=v;
    else if(k==="style")el.style.cssText=v;
    else if(k.startsWith("on"))el.addEventListener(k.slice(2),v);
    else if(k==="value"||k==="checked")el[k]=v;
    else el.setAttribute(k,v===true?"":v);
  }
  for(const c of kids.flat(9)){if(c==null||c===false)continue;el.append(c instanceof Node?c:document.createTextNode(String(c)))}
  return el;
}
const $=s=>document.querySelector(s);
const clone=o=>JSON.parse(JSON.stringify(o));
const DAYS=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
const TYPES=[["class","Class","cls","--U"],["online","Online","online","--U"],["work","Work","work","--U"],["trip","Trip","trip","--T"],["break","Break","brk","--E"]];
const pad=n=>String(n).padStart(2,"0");
const m2t=m=>pad(Math.floor(((m%1440)+1440)%1440/60))+":"+pad(((m%60)+60)%60);
const t2m=t=>{const m=/^(\d{1,2}):(\d{2})$/.exec(t||"");return m?+m[1]*60+ +m[2]:null};
const todayISO=()=>{const d=new Date();return d.getFullYear()+"-"+pad(d.getMonth()+1)+"-"+pad(d.getDate())};
const daysUntil=iso=>{if(!iso)return null;const a=new Date(todayISO()+"T00:00"),b=new Date(iso+"T00:00");return Math.round((b-a)/864e5)};
const fmtDate=iso=>{const d=new Date(iso+"T00:00");return d.toLocaleDateString("en-GB",{weekday:"short",day:"numeric",month:"short",year:"numeric"})};

// ------------------------------------------------------------------ python bridge (QWebChannel), or a preview without it
let py=null,seq=0,booted=false;const waits={};
function api(fn,...args){
  if(!py)return mock(fn,...args);
  return new Promise(res=>{const id=++seq;waits[id]=res;py.call(JSON.stringify({id,fn,args}))});
}
window.__connect=()=>{
  if(py)return "ok";
  if(!(window.qt&&qt.webChannelTransport&&window.QWebChannel))return "no channel";
  new QWebChannel(qt.webChannelTransport,ch=>{
    py=ch.objects.bridge;
    py.reply.connect(s=>{const j=JSON.parse(s);const w=waits[j.id];if(w){delete waits[j.id];w(j.result)}});
    py.event.connect(s=>onEvent(JSON.parse(s)));
    boot();
  });
  return "ok";
};
setTimeout(()=>{if(!py&&!window.qt)boot()},700);         // opened in a normal browser: preview with sample data
function onEvent(e){
  if(e.kind==="island"){D.running=e.running;railFoot()}
}

// ------------------------------------------------------------------ state
let D=null,S=null,BASE=null,step=0,busy=false;const saved=new Set();const savedFiles=new Set();
async function boot(){
  if(booted)return;booted=true;
  D=await api("data");
  S={place:clone(D.place),week:clone(D.week),food:clone(D.food),gym:clone(D.gym),study:clone(D.study),extras:clone(D.extras),
     speed:{edition:D.perf.edition||"full",mode:D.perf.mode,on:clone(D.perf.on)}};
  BASE=clone(S);
  $("#back").onclick=()=>go(nextShown(step,-1),false);
  $("#skip").onclick=()=>skip();
  $("#next").onclick=()=>next();
  document.addEventListener("keydown",e=>{if(e.key==="Enter"&&e.ctrlKey){e.preventDefault();next()}});
  render();
  $("#boot").classList.add("gone");
}
const dirty=sec=>sec in S&&JSON.stringify(S[sec])!==JSON.stringify(BASE[sec]);

// ------------------------------------------------------------------ steps
const STEPS=[
  {id:"welcome",nav:"Welcome",icon:"spark",title:"Make the island yours",
   sub:"A few quick questions and the island knows your day: your classes, meals, water, gym and study. About three minutes. Skip anything you don't need."},
  {id:"place",nav:"Your city",icon:"pin",title:"Where are you?",
   sub:"For prayer times and the weather. Only the city search goes online; everything else stays on this PC."},
  {id:"week",nav:"Your week",icon:"cal",title:"What happens every week?",
   sub:"Classes, work, the trip there: anything at a fixed time. They go on your timeline and the island reminds you before they start."},
  {id:"food",nav:"Food & water",icon:"drop",title:"Meals, water, vitamins",
   sub:"The island lines these up through your day and you tick them off. Water fills up with one tap."},
  {id:"gym",nav:"Gym",icon:"gym",title:"Training",
   sub:"Pick your days, write your workouts. The island takes turns through them (A, B, A, B…) and lets you tick each exercise."},
  {id:"study",nav:"Study",icon:"book",title:"Study plan",
   sub:"List your lessons in order and pick when you study. Each session the island hands you the next lesson; tick it and the next one moves up."},
  {id:"extras",nav:"Countdown",icon:"flag",title:"The big day",
   sub:"One date the island counts down to: an exam, a trip, a launch. It sits on the dashboard and the island's pill."},
  {id:"speed",nav:"Speed & RAM",icon:"bolt",title:"How light should it be?",
   sub:"Island draws itself with a small web engine, and every extra on screen costs some RAM. On a 16 GB laptop, Lite keeps it small. Change it any time."},
  {id:"done",nav:"Done",icon:"check",title:"You're set",sub:""},
];

const TERY_HIDE=["week","food","gym","study","extras"];
const tery=()=>S&&S.speed&&S.speed.edition==="tery";
const shown=i=>i>=0&&i<STEPS.length&&!(tery()&&TERY_HIDE.includes(STEPS[i].id));
const nextShown=(i,d)=>{do{i+=d}while(i>0&&i<STEPS.length-1&&!shown(i));return i};
function render(){
  if(!shown(step))step=nextShown(step,1);
  const s=STEPS[step];
  $("#steps").replaceChildren(...STEPS.map((x,i)=>shown(i)?h("button",{class:"st"+(i===step?" on":"")+(saved.has(x.id)?" saved":""),onclick:()=>go(i,true)},
    h("div",{class:"n"},ic(x.icon)),h("span",null,x.nav),h("i",null,"saved")):null).filter(Boolean));
  const mid=STEPS.map((x,i)=>i).filter(i=>shown(i)&&i>0&&i<STEPS.length-1);
  $("#eyebrow").textContent=step===0?(tery()?"Island Setup · Tery":"Island Setup"):step===STEPS.length-1?"All done":`Step ${mid.indexOf(step)+1} of ${mid.length}`;
  $("#title").textContent=s.title;
  $("#sub").textContent=s.id==="done"?doneSub():s.id==="welcome"&&tery()?"Tery: the music player, a big clock, timers and the dashboard. Two quick questions and you're done.":s.sub;
  const b=$("#body");b.classList.remove("in");void b.offsetWidth;b.classList.add("in");
  b.replaceChildren(...[].concat(VIEWS[s.id]()).filter(Boolean));
  b.scrollTop=0;
  $("#back").style.display=step===0?"none":"";
  $("#skip").style.display=step===0||s.id==="done"?"none":"";
  if(s.id==="done"){$("#next").replaceChildren(ic("isl"),D.running?"Open Island":"Start Island")}
  else $("#next").replaceChildren(step===0?"Start":(dirty(s.id)?"Save & next":"Next"));
  msg("");railFoot();
}
function railFoot(){
  $("#isdot").className="dot"+(D.running?" live":"");
  $("#isl").textContent=D.running?"Island is running":"Island isn't running";
}
function refreshNext(){const s=STEPS[step];if(s.id!=="done"&&step>0)$("#next").textContent=dirty(s.id)?"Save & next":"Next"}
function msg(t,ok){const m=$("#msg");m.className=ok?"ok":"";m.replaceChildren(...(t?[ic(ok?"check":"warn"),h("span",null,t)]:[]))}
let toastT=0;function toast(t){const e=$("#toast");e.replaceChildren(ic("check"),h("span",null,t));e.classList.add("on");clearTimeout(toastT);toastT=setTimeout(()=>e.classList.remove("on"),2200)}

async function saveStep(){
  const id=STEPS[step].id;
  if(!(id in S))return true;
  const v=VALID[id]?VALID[id]():"";
  if(v){msg(v);return false}
  if(!dirty(id))return true;
  busy=true;$("#next").disabled=true;
  const r=await api("save",id,S[id]);
  busy=false;$("#next").disabled=false;
  if(!r||!r.ok){msg("Couldn't save: "+((r&&r.msg)||"unknown error"));return false}
  BASE[id]=clone(S[id]);saved.add(id);(r.files||[]).forEach(f=>savedFiles.add(f));
  toast(r.files&&r.files.length?"Saved":"Saved to the island");
  return true;
}
async function go(i,save){
  if(busy||i<0||i>=STEPS.length||i===step)return;
  if(save&&!(await saveStep()))return;
  if(!save){const id=STEPS[step].id;if(id in S&&dirty(id)){S[id]=clone(BASE[id])}}  // Back = leave without saving
  step=shown(i)?i:nextShown(i,i<step?-1:1);render();
}
async function next(){
  if(busy)return;
  if(STEPS[step].id==="done"){busy=true;await api("finish","open");busy=false;return}
  if(await saveStep()){step=Math.min(nextShown(step,1),STEPS.length-1);render()}
}
function skip(){const id=STEPS[step].id;if(id in S)S[id]=clone(BASE[id]);step=nextShown(step,1);render()}
function changed(){refreshNext();msg("")}

// ------------------------------------------------------------------ small controls
function inp(obj,key,attrs){
  return h("input",Object.assign({class:"inp",value:obj[key]??"",oninput:e=>{obj[key]=e.target.value;e.target.classList.remove("bad");changed()}},attrs||{}));
}
function timeIn(obj,key,attrs){return inp(obj,key,Object.assign({type:"time"},attrs||{}))}
function dayChips(obj,key,color){
  const wrap=h("div",{class:"days",style:color?`--c:var(${color})`:null});
  const draw=()=>wrap.replaceChildren(...DAYS.map((d,i)=>h("button",{class:"day"+(obj[key].includes(String(i))?" on":""),title:d,
    onclick:()=>{const k=String(i);obj[key]=obj[key].includes(k)?obj[key].filter(x=>x!==k):[...obj[key],k].sort();wrap.classList.remove("bad");draw();changed()}},d.slice(0,2))));
  draw();return wrap;
}
function toggle(obj,key,label,after){
  return h("label",{class:"tg"},h("input",{type:"checkbox",checked:!!obj[key],onchange:e=>{obj[key]=e.target.checked;changed();after&&after()}}),h("span",{class:"sw"}),label?h("span",null,label):null);
}
function sel(obj,key,opts,attrs){
  const num=typeof opts[0][0]==="number";
  if(obj[key]!=null&&obj[key]!==""&&!opts.some(o=>String(o[0])===String(obj[key])))opts=opts.concat([[obj[key],String(obj[key])]]);
  const s=h("select",Object.assign({class:"inp",onchange:e=>{obj[key]=num?+e.target.value:e.target.value;changed()}},attrs||{}),
    ...opts.map(([v,t])=>h("option",{value:v},t)));
  s.value=String(obj[key]);return s;
}
function bigToggle(obj,key,icon,color,title,small,after){
  return h("div",{class:"card big-toggle",style:`--c:var(${color})`},h("div",{class:"ico"},ic(icon)),h("div",null,h("b",null,title),h("small",null,small)),toggle(obj,key,"",after));
}
function sec(title,em,...kids){return h("div",{class:"sec"},h("h3",null,title,em?h("em",null,em):null),...kids)}
function rm(list,item,redraw){return h("button",{class:"x",title:"Remove",onclick:()=>{list.splice(list.indexOf(item),1);redraw();changed()}},ic("x"))}

// ------------------------------------------------------------------ views
const VIEWS={};
VIEWS.welcome=()=>{
  const t=(icon,c,b,s)=>h("div",{class:"tile",style:`--c:var(${c})`},h("div",{class:"ico"},ic(icon)),h("b",null,b),h("small",null,s));
  if(tery())return [h("div",{class:"hero"},t("pin","--acc","Your city","Weather (and prayer times if you want)"),t("bolt","--E","Speed & RAM","How light it should be")),
    h("div",{class:"note"},ic("info"),h("div",null,h("b",null,"Want the planner too? "),"Switch the edition to Everything on the Speed & RAM step."))];
  return [
    h("div",{class:"hero"},
      t("pin","--acc","Your city","Prayer times and weather"),
      t("cal","--U","Your week","Classes, work, trips"),
      t("drop","--H","Food & water","Meals, water, vitamins"),
      t("gym","--W","Gym","Your days and workouts"),
      t("book","--M","Study","Lessons in order, on your days"),
      t("flag","--E","Countdown","The one date that matters")),
    h("div",{class:"note"},ic("info"),h("div",null,
      h("b",null,"Nothing is lost. "),"Before Setup changes a file it keeps a copy in the island's ",h("span",{class:"mono"},"backups"),
      " folder. Run it again any time: right-click the island → ",h("b",null,"Set up"),", or Start menu → ",h("b",null,"Island Setup"),".")),
    D.template?null:h("div",{class:"note warn"},ic("warn"),h("div",null,h("b",null,"Your plans are already filled in. "),
      "Setup starts from what's there. Steps you skip aren't touched.")),
  ];
};

VIEWS.place=()=>{
  const P=S.place;const out=[];
  const results=h("div",{class:"results"});
  const q=h("input",{class:"inp",placeholder:"Search your city…",onkeydown:e=>{if(e.key==="Enter")find()}});
  const btn=h("button",{class:"btn",onclick:()=>find()},ic("search"),"Search");
  async function find(){
    const v=q.value.trim();if(v.length<2){q.focus();return}
    btn.disabled=true;results.replaceChildren(h("div",{class:"hint",style:"display:flex;gap:8px;align-items:center"},h("div",{class:"spin"}),"Looking…"));
    const r=await api("geocode",v);btn.disabled=false;
    if(!r||r.error){results.replaceChildren(h("div",{class:"note warn"},ic("warn"),h("div",null,h("b",null,"Couldn't search. "),(r&&r.error)||"","  Check your internet, or type the coordinates (link below).")));return}
    if(!r.length){results.replaceChildren(h("div",{class:"hint"},"No city by that name. Try the English spelling."));return}
    results.replaceChildren(...r.map(c=>h("button",{class:"res",onclick:()=>{P.city={name:c.name,lat:c.lat,lon:c.lon};P.method=c.method;P.country=c.cc;changed();redraw()}},
      ic("pin"),h("div",null,h("b",null,c.name),h("small",null," "+[c.area,c.country].filter(Boolean).join(", "))),h("span",{class:"cc"},c.cc))));
  }
  const cityCard=()=>{
    const c=P.city;
    if(!c)return h("div",{class:"card city"},h("div",{class:"ico"},ic("pin")),h("div",null,h("b",null,"Not set"),h("small",{style:"font-family:inherit"},"The island uses "+D.place.default_city+" until you pick yours")));
    return h("div",{class:"card city"},h("div",{class:"ico"},ic("pin")),h("div",null,h("b",null,c.name),h("small",null,(+c.lat).toFixed(3)+", "+(+c.lon).toFixed(3))));
  };
  let manual=false;
  const man=()=>{
    if(!manual)return h("div",{class:"hint"},"No internet? ",h("button",{class:"link",onclick:()=>{manual=true;redraw()}},"Type the coordinates instead"));
    const m={name:P.city?P.city.name:"",lat:P.city?P.city.lat:"",lon:P.city?P.city.lon:""};
    const apply=()=>{const la=parseFloat(m.lat),lo=parseFloat(m.lon);if(m.name.trim()&&isFinite(la)&&isFinite(lo)&&Math.abs(la)<=90&&Math.abs(lo)<=180){P.city={name:m.name.trim(),lat:la,lon:lo};changed()}};
    return h("div",{class:"card",style:"margin-top:10px"},h("div",{class:"line"},
      h("label",{class:"f grow"},"City name",inp(m,"name",{oninput:e=>{m.name=e.target.value;apply()}})),
      h("label",{class:"f"},"Latitude",inp(m,"lat",{style:"width:120px",class:"inp mono",oninput:e=>{m.lat=e.target.value;apply()}})),
      h("label",{class:"f"},"Longitude",inp(m,"lon",{style:"width:120px",class:"inp mono",oninput:e=>{m.lon=e.target.value;apply()}}))),
      h("div",{class:"hint"},"Find them on Google Maps: right-click your city → the first line is latitude, longitude."));
  };
  const methodRow=()=>P.prayer?h("div",{class:"line",style:"margin-top:12px"},h("label",{class:"f grow"},"Prayer time calculation",
    sel(P,"method",D.methods.map(m=>[m.id,m.name]),{style:"width:100%"})),
  ):null;
  const wrap=h("div");
  function redraw(){
    wrap.replaceChildren(
      sec("City",null,h("div",{class:"searchbar"},q,btn),results,h("div",{style:"margin-top:12px"},cityCard()),man()),
      sec("On the island",null,
        h("div",{class:"card"},
          h("div",{class:"line"},h("div",{style:"display:flex;gap:10px;align-items:center;flex:1"},ic("moon"),h("div",null,h("b",{style:"font-weight:600"},"Prayer times"),h("div",{class:"hint",style:"margin:0"},"Next prayer on the pill, a heads-up before each one"))),toggle(P,"prayer","",redraw)),
          methodRow()),
        h("div",{class:"card"},
          h("div",{class:"line"},h("div",{style:"display:flex;gap:10px;align-items:center;flex:1"},ic("sun"),h("div",null,h("b",{style:"font-weight:600"},"Weather"),h("div",{class:"hint",style:"margin:0"},"Temperature and rain for your city (free, no account)"))),toggle(P,"weather","")))));
  }
  redraw();out.push(wrap);return out;
};

VIEWS.week=()=>{
  const W=S.week;const list=h("div",{class:"rows"});
  const add=(preset)=>{W.push(Object.assign({id:"",type:"class",title:"",where:"",days:[],start:"",end:"",remind:true},preset||{}));draw();changed();
    setTimeout(()=>{const t=list.querySelectorAll("input.title");t.length&&t[t.length-1].focus()},30)};
  function row(r){
    const ty=TYPES.find(t=>t[0]===r.type)||TYPES[0];
    const seg=h("div",{class:"seg"},...TYPES.map(([k,label,icon,col])=>h("button",{class:k===r.type?"on":"",title:label,style:`--c:var(${col})`,
      onclick:()=>{r.type=k;draw();changed()}},ic(icon),h("span",null,label))));
    const bell=h("button",{class:"bell"+(r.remind?" on":""),title:"Remind me before it starts",onclick:()=>{r.remind=!r.remind;bell.classList.toggle("on",r.remind);changed()}},ic("bell"));
    return h("div",{class:"card row","data-i":W.indexOf(r)},
      h("div",{class:"top"},seg,inp(r,"title",{class:"inp title grow",placeholder:{class:"Physics lecture",online:"Online class",work:"Shift at work",trip:"Bus to uni",break:"Lunch break"}[r.type]}),
        inp(r,"where",{placeholder:"Where (optional)",style:"width:170px"}),rm(W,r,draw)),
      h("div",{class:"bot"},dayChips(r,"days",ty[3]),h("span",{class:"sp"}),timeIn(r,"start"),h("span",{class:"dash"},"–"),timeIn(r,"end"),bell));
  }
  function draw(){
    list.replaceChildren(...(W.length?W.map(row):[h("div",{class:"empty"},ic("cal"),h("b",null,"Nothing yet"),"Add your first class, shift or trip. Empty is fine too.")]));
  }
  draw();
  const quick=h("div",{class:"line",style:"margin-top:10px"},h("span",{class:"lbl"},"Quick add:"),
    ...TYPES.map(([k,label,icon,col])=>h("button",{class:"btn sm",style:`color:var(${col})`,onclick:()=>add({type:k,title:k==="break"?"Break":k==="trip"?"Trip":""})},ic(icon),label)));
  return [list,quick,h("div",{class:"hint"},"Same thing at different times on different days? Add it twice. ",h("b",null,"The bell")," = a reminder before it starts.")];
};

VIEWS.food=()=>{
  const F=S.food;
  const ml=()=>Math.round((+F.water.goal_l||0)*1000);
  const big=h("div",{class:"wbig"});const glass=h("div",{class:"wglass"});
  const drawW=()=>{big.replaceChildren(String(Math.round((+F.water.goal_l||0)*100)/100),h("small",null,"L"));
    glass.replaceChildren(...Array.from({length:12},(_,i)=>h("i",{class:i<Math.round(ml()/500)?"f":""})))};
  drawW();
  const range=h("input",{type:"range",min:"1",max:"6",step:"0.25",value:F.water.goal_l,oninput:e=>{F.water.goal_l=+e.target.value;drawW();changed()}});
  const water=h("div",{class:"card water",style:"--c:var(--H)"},
    h("div",null,big,glass),
    h("div",null,range,
      h("div",{class:"line",style:"margin-top:16px"},h("span",{class:"lbl"},"Remind me every"),
        sel(F.water,"every",[[0,"never"],[30,"30 min"],[45,"45 min"],[60,"hour"],[90,"1.5 hours"],[120,"2 hours"]]),
        h("span",{class:"lbl"},"between"),timeIn(F.water,"start"),h("span",{class:"dash"},"and"),timeIn(F.water,"end"))));
  const meals=h("div",{class:"rows"});
  const drawM=()=>meals.replaceChildren(...(F.meals.length?F.meals.map(m=>h("div",{class:"card row"},h("div",{class:"top"},
    h("span",{style:"color:var(--M);display:grid"},ic("fork")),inp(m,"name",{placeholder:"Breakfast",style:"width:180px"}),timeIn(m,"time"),
    inp(m,"text",{class:"inp grow",placeholder:"What you eat (optional): eggs, oats, banana"}),rm(F.meals,m,drawM)))):
    [h("div",{class:"empty"},ic("fork"),h("b",null,"No meals"),"Add the meals you want the island to line up.")]));
  drawM();
  const vits=h("div",{class:"rows"});
  const drawV=()=>vits.replaceChildren(...F.vitamins.map(v=>h("div",{class:"card row"},h("div",{class:"top"},
    h("span",{style:"color:var(--V);display:grid"},ic("pill")),inp(v,"name",{class:"inp grow",placeholder:"Vitamin D"}),
    inp(v,"dose",{placeholder:"Dose (optional)",style:"width:150px"}),timeIn(v,"time"),rm(F.vitamins,v,drawV)))));
  drawV();
  return [
    sec("Water",null,water),
    sec("Meals",null,meals,h("button",{class:"btn add",onclick:()=>{const last=F.meals[F.meals.length-1];
      F.meals.push({id:"",name:"",time:last&&t2m(last.time)!=null?m2t(Math.min(t2m(last.time)+240,23*60)):"09:00",text:""});drawM();changed()}},ic("plus"),"Add a meal")),
    sec("Vitamins & meds","optional",vits,h("button",{class:"btn add",onclick:()=>{F.vitamins.push({id:"",name:"",dose:"",time:"10:00"});drawV();changed()}},ic("plus"),"Add one")),
  ];
};

VIEWS.gym=()=>{
  const G=S.gym;const wrap=h("div");
  const letter=i=>String.fromCharCode(65+i);
  function draw(){
    const kids=[bigToggle(G,"on","gym","--W","I go to the gym","Workouts on your days, every exercise tickable",draw)];
    if(G.on){
      if(!G.sessions.length)G.sessions.push({id:"",name:"",exercises:""});
      kids.push(sec("When",null,h("div",{class:"card"},h("div",{class:"line"},dayChips(G,"days","--W"),h("span",{class:"sp"}),
        h("span",{class:"lbl"},"at"),timeIn(G,"time"),h("span",{class:"lbl"},"for"),
        sel(G,"length",[[30,"30 min"],[45,"45 min"],[60,"1 hour"],[75,"1h 15"],[90,"1.5 hours"],[120,"2 hours"]])))));
      kids.push(sec("Workouts",G.sessions.length>1?"the island takes turns: "+G.sessions.map((_,i)=>letter(i)).join(", ")+", then again":"add more to take turns",
        h("div",{class:"rows"},...G.sessions.map((s,i)=>h("div",{class:"card wk"},h("div",{class:"badge"},letter(i)),
          h("div",{class:"body"},inp(s,"name",{placeholder:["Push","Pull","Legs","Upper","Lower"][i]||"Workout "+letter(i)}),
            h("textarea",{class:"inp",rows:5,placeholder:"One exercise per line, sets × reps at the end:\nBench press 3x8-10\nIncline dumbbell press 3x10\nCable fly 3x12",
              value:s.exercises,oninput:e=>{s.exercises=e.target.value;e.target.classList.remove("bad");changed()}})),
          G.sessions.length>1?rm(G.sessions,s,draw):null))),
        G.sessions.length<7?h("button",{class:"btn add",style:"margin-top:10px",onclick:()=>{G.sessions.push({id:"",name:"",exercises:""});draw();changed()}},ic("plus"),"Add workout "+letter(G.sessions.length)):null));
    }
    kids.push(sec("Walks","optional",h("div",{class:"card"},h("div",{class:"line"},h("span",{style:"color:var(--K);display:grid"},ic("walk")),
      h("b",{style:"font-weight:600;flex:1"},"A walk on some days"),toggle(G.walk,"on","",draw)),
      G.walk.on?h("div",{class:"line"},inp(G.walk,"text",{class:"inp grow",placeholder:"Walk 30 min"}),dayChips(G.walk,"days","--K")):null)));
    wrap.replaceChildren(...kids);
  }
  draw();return [wrap];
};

VIEWS.study=()=>{
  const T=S.study;const wrap=h("div");
  const slotColor=k=>(D.slots.find(s=>s.key===k)||{}).color||"#94a3b8";
  const subjName=k=>{const s=T.subjects.find(x=>x.key===k);if(s)return s.name.trim()||"Subject";const e=(T.extra||[]).find(x=>x.key===k);return e?e.name:k};
  const freeKey=()=>D.slots.map(s=>s.key).find(k=>!T.subjects.some(x=>x.key===k));
  function lessons(s){return s.lessons.split("\n").map(x=>x.trim()).filter(Boolean)}
  function pace(s){
    const L=lessons(s);const done=(s.done||[]).filter(t=>L.includes(t)).length;const left=L.length-done;
    const per=Object.values(T.plan).reduce((n,slots)=>n+slots.filter(x=>x.key===s.key).length,0);
    const bits=[h("span",null,`${L.length} lesson${L.length===1?"":"s"}`+(done?` · ${done} done`:""))];
    if(!L.length)return h("div",{class:"pace"},h("span",null,"One lesson per line, in the order you'll study them."));
    if(!per){bits.push(h("span",{class:"warn"},"· not in your week yet (add it below)"));return h("div",{class:"pace"},...bits)}
    bits.push(h("span",null,`· ${per}× a week`));
    const weeks=left/per;const fin=new Date();fin.setDate(fin.getDate()+Math.ceil(weeks*7));
    const ex=daysUntil(T.exam_day);
    if(ex!=null&&ex>0){
      const avail=Math.floor(ex/7*per);
      if(left<=avail)bits.push(h("span",{class:"ok"},`· done ~${fin.toLocaleDateString("en-GB",{day:"numeric",month:"short"})}, before the exam ✓`));
      else{const need=Math.ceil(left/(ex/7))-per;bits.push(h("span",{class:"warn"},`· won't finish before the exam: add ${need} more session${need===1?"":"s"} a week`))}
    }else bits.push(h("span",null,`· done ~${fin.toLocaleDateString("en-GB",{day:"numeric",month:"short"})}`));
    return h("div",{class:"pace"},...bits);
  }
  function slotEl(day,sl){
    const s=h("div",{class:"slot",style:`--c:${slotColor(sl.key)}`},
      h("select",{onchange:e=>{sl.key=e.target.value;draw();changed()}},...T.subjects.map(x=>h("option",{value:x.key},subjName(x.key)))),
      h("input",{type:"time",value:sl.time,oninput:e=>{sl.time=e.target.value;changed()}}),
      h("button",{class:"x",title:"Remove",onclick:()=>{T.plan[day].splice(T.plan[day].indexOf(sl),1);draw();changed()}},ic("x")));
    s.querySelector("select").value=sl.key;return s;
  }
  const paces=[];
  function draw(){
    paces.length=0;
    const kids=[bigToggle(T,"on","book","--M","I'm studying for something","An exam, a course, finals: lessons handed to you one at a time",()=>{
      if(T.on&&!T.subjects.length)T.subjects.push({key:"P",name:"",hours:"1.5h",lessons:"",done:[]});draw()})];
    if(!T.on&&BASE.study.on)kids.push(h("div",{class:"note warn"},ic("warn"),h("div",null,h("b",null,"Saving with this off removes your study plan "),
      "from the island (your lessons and ticks). A copy stays in the backups folder.")));
    if(T.on){
      kids.push(sec("Exam",null,h("div",{class:"card"},h("div",{class:"line"},
        h("label",{class:"f grow"},"What for",inp(T,"exam_name",{placeholder:"Finals"})),
        h("label",{class:"f"},"Exam date",inp(T,"exam_day",{type:"date",min:todayISO(),oninput:e=>{T.exam_day=e.target.value;paces.forEach(f=>f());changed()}}))),
        h("div",{class:"hint"},"The date is also the island's countdown (unless you pick another one later)."))));
      const hrs=[["45m","45 min"],["1h","1 hour"],["1.5h","1.5 hours"],["2h","2 hours"],["2.5h","2.5 hours"],["3h","3 hours"]];
      kids.push(sec("Subjects",`up to ${D.slots.length}`,h("div",{class:"rows"},...T.subjects.map(s=>{
        const h2=hrs.some(x=>x[0]===s.hours)?hrs:hrs.concat([[s.hours,s.hours]]);
        const pc=h("div");const upd=()=>pc.replaceChildren(pace(s));upd();paces.push(upd);
        return h("div",{class:"card subj",style:`--c:${slotColor(s.key)}`},
          h("div",{class:"head"},h("span",{class:"sdot"}),inp(s,"name",{class:"inp grow",placeholder:["Physics","Maths","Biology","History"][D.slots.findIndex(x=>x.key===s.key)]||"Subject",
            oninput:e=>{s.name=e.target.value;e.target.classList.remove("bad");changed();wrap.querySelectorAll(".slot select option[value='"+s.key+"']").forEach(o=>o.textContent=subjName(s.key))}}),
            h("span",{class:"lbl"},"each session"),sel(s,"hours",h2),
            T.subjects.length>1&&!T.locked?h("button",{class:"x",title:"Remove",onclick:()=>{T.subjects.splice(T.subjects.indexOf(s),1);
              for(const d in T.plan)T.plan[d]=T.plan[d].filter(x=>x.key!==s.key);draw();changed()}},ic("x")):null),
          h("textarea",{class:"inp",style:"margin-top:10px",rows:6,placeholder:"One lesson per line, in order:\nUnit 1: Motion\nUnit 1: Forces\nUnit 2: Energy",value:s.lessons,
            oninput:e=>{s.lessons=e.target.value;e.target.classList.remove("bad");upd();changed()}}),pc);
      })),T.subjects.length<D.slots.length&&!T.locked?h("button",{class:"btn add",style:"margin-top:10px",onclick:()=>{T.subjects.push({key:freeKey(),name:"",hours:"1.5h",lessons:"",done:[]});draw();changed()}},ic("plus"),"Add a subject"):null));
      if(T.locked){
        const ro=h("div",{class:"card plan"},...DAYS.map((d,i)=>h("div",{class:"pday"},h("b",null,d),h("div",{class:"slots"},
          ...((T.plan[String(i)]||[]).length?T.plan[String(i)].map(sl=>h("div",{class:"slot",style:`--c:${slotColor(sl.key)};padding:5px 10px`},
            h("span",{style:"color:var(--c);font-weight:600;font-size:12.5px"},subjName(sl.key)),h("span",{class:"mono",style:"font-size:12px;margin-left:6px"},sl.time||""))):[h("span",{class:"lbl"},"–")])))));
        kids.push(sec("Your week","kept as it is",ro,h("div",{class:"note"},ic("info"),h("div",null,h("b",null,"Your study week was set up by hand "),
          "(mock-exam days or review blocks), so Setup leaves it exactly as it is. Names, lessons, session length and the exam date above still save."))));
        wrap.replaceChildren(...kids);return;
      }
      const plan=h("div",{class:"card plan"},...DAYS.map((d,i)=>{
        const k=String(i);T.plan[k]=T.plan[k]||[];
        return h("div",{class:"pday"},h("b",null,d),h("div",{class:"slots"},...T.plan[k].map(sl=>slotEl(k,sl)),
          h("button",{class:"plus",title:"Add a session on "+d,onclick:()=>{const last=T.plan[k][T.plan[k].length-1];
            const sub=T.subjects.find(x=>x.name.trim())||T.subjects[0];
            const dur={"45m":45,"1h":60,"1.5h":90,"2h":120,"2.5h":150,"3h":180}[(T.subjects.find(x=>last&&x.key===last.key)||{}).hours]||90;
            T.plan[k].push({key:(T.subjects[T.plan[k].length%T.subjects.length]||sub).key,time:last&&t2m(last.time)!=null?m2t(Math.min(t2m(last.time)+dur+15,23*60)):"17:00"});draw();changed()}},ic("plus"))),
          i<6&&T.plan[k].length?h("button",{class:"x",title:"Copy "+d+" to every day after it",onclick:()=>{for(let j=i+1;j<7;j++)T.plan[String(j)]=clone(T.plan[k]);draw();changed()}},ic("copy")):null);
      }));
      kids.push(sec("Your week",null,plan,h("div",{class:"hint"},"+ adds a session on that day. ",h("b",null,"⧉")," copies a day to every day after it.")));
    }
    wrap.replaceChildren(...kids);
  }
  draw();return [wrap];
};

VIEWS.extras=()=>{
  const B=S.extras.big;const prev=h("div");
  const upd=()=>{const n=daysUntil(B.date);
    prev.replaceChildren(...(B.date&&n!=null&&n>=0?[h("div",{class:"card",style:"display:flex;align-items:center;gap:18px;margin-top:12px"},
      h("div",{class:"wbig",style:"color:var(--acc2)"},String(n),h("small",null,n===1?"day":"days")),
      h("div",null,h("b",{style:"font-weight:600;display:block"},B.title.trim()||"The big day"),h("small",{style:"color:var(--mut)"},fmtDate(B.date))))]:[]))};
  const ti=inp(B,"title",{class:"inp",placeholder:"Finals, trip to Istanbul, launch…",oninput:e=>{B.title=e.target.value;changed();upd()}});
  const di=inp(B,"date",{type:"date",min:todayISO(),oninput:e=>{B.date=e.target.value;e.target.classList.remove("bad");changed();upd()}});
  const clr=h("button",{class:"btn ghost sm",style:"align-self:flex-end;margin-bottom:3px",onclick:()=>{B.title="";B.date="";ti.value="";di.value="";upd();changed()}},"Clear");
  const ex=S.study.on&&S.study.exam_day?h("div",{class:"hint"},"Leave it empty and the island counts down to your exam (",fmtDate(S.study.exam_day),")."):null;
  upd();
  return [sec("Count down to",null,h("div",{class:"card"},h("div",{class:"line"},h("label",{class:"f grow"},"What",ti),h("label",{class:"f"},"Date",di),clr)),ex,prev)];
};

VIEWS.speed=()=>{
  const P=S.speed,F=D.perf.features,gb=D.perf.ram_gb;
  const mbOf=(f,mode)=>mode==="lite"?f.mb_lite:f.mb;
  const est=(mode,on)=>D.perf.base[mode==="lite"?"lite":mode==="full"?"full":"auto"]+F.reduce((n,f)=>n+(on[f.id]?mbOf(f,mode):0),0);
  const gbs=mb=>(Math.round(mb/100)/10).toFixed(1);
  const presetOn=k=>{const o={};F.forEach(f=>o[f.id]=true);return Object.assign(o,D.perf.presets[k].set)};
  const rec=gb&&gb<=16?"lite":gb>=32?"full":"balanced";
  const cur=()=>Object.keys(D.perf.presets).find(k=>D.perf.presets[k].mode===P.mode);
  const ICONS={desk:["cal","--U"],viz:["spark","--acc"],artbg:["sun","--E"],lyrics:["book","--M"],look:["spark","--V"],buddy:["isl","--K"],
               screen:["chip","--H"],clips:["copy","--T"],devbat:["bolt","--W"],heatmap:["cal","--M"]};
  const wrap=h("div");
  function draw(){
    const c=cur(),mb=est(P.mode,P.on);
    const pre=(k,name,desc)=>h("button",{class:"pre"+(c===k?" on":""),onclick:()=>{P.mode=D.perf.presets[k].mode;
        for(const [id,v] of Object.entries(D.perf.presets[k].set))P.on[id]=v;            // Lite: desktop widgets off
        if(k!=="lite")P.on.desk=true;draw();changed()}},
      h("b",null,name,rec===k?h("i",null,"for this PC"):null),h("small",null,desc),h("div",{class:"gb"},"≈ "+gbs(est(D.perf.presets[k].mode,presetOn(k))),h("span",null,"GB")));
    const edc=(k,name,desc)=>h("button",{class:"pre"+(P.edition===k?" on":""),onclick:()=>{P.edition=k;changed();render()}},h("b",null,name),h("small",null,desc));
    wrap.replaceChildren(
      sec("Edition",null,h("div",{class:"presets",style:"grid-template-columns:1fr 1fr"},
        edc("full","Everything","Your day, classes, study, gym, meals, prayer times, plus the music player."),
        edc("tery","Tery","Just the music player, a big clock, timers and the dashboard. No planner, no reminders."))),
      gb?h("div",{class:"hint",style:"margin:0 0 12px"},"This PC has ",h("b",null,gb+" GB")," of RAM."):null,
      h("div",{class:"presets"},
        pre("lite","Lite","For 8–16 GB laptops. Lighter engine, no desktop widgets. The small stuff stays on."),
        pre("balanced","Balanced","Everything on, sized for your PC."),
        pre("full","Full","Everything, plus the player kept loaded so it pops out instantly.")),
      sec("Everything it does","RAM each one adds",h("div",{class:"rows"},...F.map(f=>{const [icon,col]=ICONS[f.id]||["spark","--acc"];
        return h("div",{class:"card feat"+(P.on[f.id]?"":" off"),style:`--c:var(${col})`},
          h("div",{class:"ico"},ic(icon)),h("div",null,h("b",null,f.t),h("small",null,f.d)),h("span",{class:"mb"},"+"+mbOf(f,P.mode)+" MB"),
          toggle(P.on,f.id,"",()=>draw()))}))),
      h("div",{class:"card total"},h("div",null,h("div",{class:"lbl"},"Island will use about"),h("div",{class:"big2"},gbs(mb),h("span",null,"GB"))),
        gb?h("div",{style:"flex:1"},h("div",{class:"meter"},h("i",{style:`width:${Math.min(100,mb/(gb*1024)*100*4).toFixed(1)}%`})),
          h("div",{class:"hint"},`${(mb/(gb*1024)*100).toFixed(1)} % of this PC's RAM`)):null),
      P.mode!==D.perf.mode?h("div",{class:"note"},ic("info"),h("div",null,h("b",null,"The island restarts once "),"when you finish, to switch its engine.")):null,
      h("div",{class:"hint"},"About, after a few hours of use. The island's page grows while music, lyrics and covers come and go, and gets reset when it's too big: Lite at 0.9 GB, Balanced on 16 GB at 1.5 GB. Voice and the AI brain (off unless you install them) add more."));
  }
  draw();return [wrap];
};

function doneSub(){return D.running?"Saved. The island has picked it up already.":"Saved. Start the island and it's all there."}
VIEWS.done=()=>{
  const st=id=>saved.has(id)?h("span",{class:"st2 ok"},"saved"):h("span",{class:"st2"},"unchanged");
  const P=S.place,W=S.week,F=S.food,G=S.gym,T=S.study,B=S.extras.big;
  const it=(id,icon,c,b,s)=>h("div",{class:"si",style:`--c:var(${c})`},h("div",{class:"ico"},ic(icon)),h("div",null,h("b",null,b),h("small",null,s)),st(id),
    h("button",{class:"btn ghost sm go",onclick:()=>{step=STEPS.findIndex(x=>x.id===id);render()}},"Edit"));
  const dn=ds=>ds.length===7?"every day":ds.map(d=>DAYS[+d]).join(" ");
  const lessonsN=T.subjects.reduce((n,s)=>n+s.lessons.split("\n").filter(x=>x.trim()).length,0);
  const rows=[
    it("place","pin","--acc",P.city?P.city.name:D.place.default_city+" (default)",[P.prayer?"prayer times":"",P.weather?"weather":""].filter(Boolean).join(" · ")||"no prayer times or weather"),
    it("week","cal","--U",W.length?`${W.length} thing${W.length===1?"":"s"} every week`:"Nothing fixed",W.slice(0,4).map(r=>r.title).join(" · ")+(W.length>4?" …":"")),
    it("food","drop","--H",`${F.meals.length} meal${F.meals.length===1?"":"s"} · ${(+F.water.goal_l).toFixed(1).replace(/\.0$/,"")} L water`,F.vitamins.length?`${F.vitamins.length} vitamin${F.vitamins.length===1?"":"s"} / meds`:"no vitamins"),
    it("gym","gym","--W",G.on?`Gym ${dn(G.days)} at ${G.time}`:"No gym",G.on?G.sessions.map((s,i)=>String.fromCharCode(65+i)+" "+(s.name||"")).join(" · "):(G.walk.on?"walks "+dn(G.walk.days):"")),
    it("study","book","--M",T.on?`${T.subjects.length} subject${T.subjects.length===1?"":"s"} · ${lessonsN} lessons`:"No study plan",T.on&&T.exam_day?`${T.exam_name||"exam"} on ${fmtDate(T.exam_day)}`:""),
    it("speed","bolt","--acc",{lite:"Lite",auto:"Balanced",full:"Full"}[S.speed.mode]||"Balanced",(()=>{const off=D.perf.features.filter(f=>!S.speed.on[f.id]).map(f=>f.t.toLowerCase());return off.length?"off: "+off.join(", "):"everything on"})()),
    it("extras","flag","--E",B.title&&B.date?`${daysUntil(B.date)} days to ${B.title}`:"No countdown",B.date?fmtDate(B.date):(T.on&&T.exam_day?"uses your exam date":""))];
  return [h("div",{class:"sum"},...rows.filter((r,i)=>!tery()||["place","speed"].includes(["place","week","food","gym","study","speed","extras"][i]))),
    h("div",{class:"note"},ic("isl"),h("div",null,h("b",null,"Using it: "),"hover the island to peek, click it for your day, right-click for the menu. ",
      "Change any of this later: right-click → ",h("b",null,"Set up"),"."))];
};

// ------------------------------------------------------------------ checks before saving (the page explains; python saves only what's valid)
const VALID={};
function mark(sel){const e=$("#body").querySelector(sel);if(e){e.classList.add("bad");e.scrollIntoView({block:"center",behavior:"smooth"});if(e.focus)e.focus()}}
VALID.place=()=>"";
VALID.week=()=>{
  for(const [i,r] of S.week.entries()){
    const card=`.row[data-i="${i}"]`;
    if(!r.title.trim()){mark(card+" input.title");return "Give it a name (or remove it)."}
    if(!r.days.length){mark(card+" .days");return `Pick the days for “${r.title.trim()}”.`}
    if(t2m(r.start)==null){mark(card+" input[type=time]");return `When does “${r.title.trim()}” start?`}
    if(t2m(r.end)==null){const t=$("#body").querySelectorAll(card+" input[type=time]");t[1]&&t[1].classList.add("bad");return `When does “${r.title.trim()}” end?`}
    if(t2m(r.end)<=t2m(r.start)){const t=$("#body").querySelectorAll(card+" input[type=time]");t[1]&&t[1].classList.add("bad");return `“${r.title.trim()}” ends before it starts.`}
  }
  return "";
};
VALID.food=()=>{
  const F=S.food;
  if(t2m(F.water.start)==null||t2m(F.water.end)==null)return "Set when the water reminders start and stop.";
  for(const m of F.meals){if(!m.name.trim())return "A meal has no name (or remove it).";if(t2m(m.time)==null)return `What time is ${m.name.trim()}?`}
  for(const v of F.vitamins){if(!v.name.trim())return "A vitamin has no name (or remove it).";if(t2m(v.time)==null)return `What time do you take ${v.name.trim()}?`}
  return "";
};
VALID.gym=()=>{
  const G=S.gym;
  if(G.walk.on&&!G.walk.days.length)return "Pick the days for your walk (or turn walks off).";
  if(!G.on)return "";
  if(!G.days.length){mark(".days");return "Pick your gym days."}
  if(t2m(G.time)==null)return "What time do you train?";
  const tx=[...$("#body").querySelectorAll("textarea")];
  for(const [i,s] of G.sessions.entries()){if(!s.exercises.trim()){tx[i]&&(tx[i].classList.add("bad"),tx[i].focus());return `Workout ${String.fromCharCode(65+i)} has no exercises (or remove it).`}}
  return "";
};
VALID.study=()=>{
  const T=S.study;if(!T.on)return "";
  const tx=[...$("#body").querySelectorAll(".subj textarea")],nm=[...$("#body").querySelectorAll(".subj input")];
  for(const [i,s] of T.subjects.entries()){
    if(!s.name.trim()){nm[i]&&(nm[i].classList.add("bad"),nm[i].focus());return "Name every subject (or remove it)."}
    if(!s.lessons.trim()){tx[i]&&(tx[i].classList.add("bad"),tx[i].focus());return `Add ${s.name.trim()}'s lessons, one per line.`}
  }
  const n=Object.values(T.plan).reduce((a,x)=>a+x.length,0);
  if(!n&&!T.locked)return "Add at least one study session in “Your week” (the + on a day).";
  for(const [d,x] of Object.entries(T.plan))for(const sl of x)if(t2m(sl.time)==null)return `A session on ${DAYS[+d]} has no time.`;
  return "";
};
VALID.extras=()=>{const B=S.extras.big;if(B.title.trim()&&!B.date)return "Pick the date (or clear it).";if(B.date&&daysUntil(B.date)<0)return "That date has passed.";if(B.date&&!B.title.trim())B.title="The big day";return ""};

// ------------------------------------------------------------------ preview data (no python: opened in a browser)
const MOCKD={running:false,template:true,place:{city:null,default_city:"Amman",method:23,weather:false,prayer:true},week:[],
  food:{water:{goal_l:3,every:60,start:"09:00",end:"23:00"},meals:[{id:"m1",name:"Breakfast",time:"09:00",text:""},{id:"m2",name:"Lunch",time:"15:00",text:""},{id:"m3",name:"Dinner",time:"21:00",text:""}],vitamins:[]},
  gym:{on:false,days:["0","2","4"],time:"19:00",length:60,sessions:[{id:"A",name:"Full body A",exercises:"Squat  3×6–8\nBench press  3×6–10"}],walk:{on:false,days:["1","3","5"],text:"Walk 30 min"}},
  study:{on:false,exam_name:"",exam_day:"",subjects:[],plan:{},locked:false,extra:[]},extras:{big:{title:"",date:""}},
  methods:[{id:23,name:"Jordan · Ministry of Awqaf"},{id:4,name:"Umm al-Qura · Makkah"},{id:3,name:"Muslim World League"}],
  slots:[{key:"P",color:"#60a5fa"},{key:"M",color:"#a78bfa"},{key:"B",color:"#a3e635"},{key:"H",color:"#f472b6"}],
  perf:{edition:"full",mode:"auto",on:{desk:true,viz:true,artbg:true,lyrics:true,look:true,buddy:true,screen:true,clips:true,devbat:true,heatmap:true},ram_gb:16,base:{lite:450,auto:550,full:800},
    features:[{id:"desk",t:"Desktop widgets",d:"clock, weather and music on your wallpaper",mb:250,mb_lite:100},{id:"viz",t:"Live music bars",d:"bars that move with your music",mb:25,mb_lite:25},
      {id:"artbg",t:"Album cover backdrop",d:"the song's cover, blurred behind the island",mb:25,mb_lite:25},{id:"lyrics",t:"Lyrics",d:"synced lyrics",mb:15,mb_lite:15}],
    presets:{lite:{mode:"lite",set:{desk:false}},balanced:{mode:"auto",set:{}},full:{mode:"full",set:{}}}}};
async function mock(fn,...a){
  await new Promise(r=>setTimeout(r,120));
  if(fn==="data")return clone(MOCKD);
  if(fn==="save")return {ok:true,files:["plans/x.json"]};
  if(fn==="geocode")return [{name:"Amman",area:"Amman",country:"Jordan",cc:"JO",lat:31.95,lon:35.93,method:23},{name:"Amman",area:"Sindh",country:"Pakistan",cc:"PK",lat:24.1,lon:67.4,method:1}];
  return null;
}

// ------------------------------------------------------------------ self-test: walk every step with sample answers (island_setup.py --selftest-ui)
window.__selftest=async()=>{
  const log=[];const ok=c=>{if(!c)throw new Error("check failed at step "+STEPS[step].id)};
  try{
    for(let i=0;i<STEPS.length;i++){step=i;render();ok($("#title").textContent.length>0)}
    step=1;render();
    S.place.city={name:"Testville",lat:31.95,lon:35.93};S.place.method=4;S.place.weather=true;
    ok(await saveStep());log.push("place");
    step=2;render();
    S.week.push({id:"",type:"class",title:"Physics lecture",where:"Room 5",days:["0","2"],start:"10:00",end:"11:30",remind:true},
                {id:"",type:"trip",title:"Bus",where:"",days:["0","2"],start:"09:00",end:"09:45",remind:false});
    render();ok(await saveStep());log.push("week");
    step=3;render();
    S.food.water.goal_l=3.5;S.food.vitamins.push({id:"",name:"Vitamin D",dose:"2000 IU",time:"10:00"});S.food.meals[0].text="Eggs";
    ok(await saveStep());log.push("food");
    step=4;render();
    S.gym.on=true;S.gym.days=["0","3"];S.gym.sessions=[{id:"",name:"Push",exercises:"Bench press 3x8-10\nDips 3x12"},{id:"",name:"Pull",exercises:"Rows 3x10\nPull-ups"}];
    S.gym.walk.on=true;render();ok(await saveStep());log.push("gym");
    step=5;render();
    const ex=new Date();ex.setDate(ex.getDate()+60);
    S.study.on=true;S.study.exam_name="Finals";S.study.exam_day=ex.toISOString().slice(0,10);
    S.study.subjects=[{key:"P",name:"Physics",hours:"2h",lessons:"Motion\nForces\nEnergy",done:[]},{key:"M",name:"Calculus",hours:"1.5h",lessons:"Limits\nDerivatives",done:[]}];
    S.study.plan={"0":[{key:"P",time:"17:00"}],"2":[{key:"M",time:"16:00"},{key:"P",time:"19:00"}]};
    render();ok(await saveStep());log.push("study");
    step=6;render();
    const b=new Date();b.setDate(b.getDate()+30);S.extras.big={title:"Trip",date:b.toISOString().slice(0,10)};
    ok(await saveStep());log.push("extras");
    step=7;render();P_lite:{const g=$("#body").querySelectorAll(".presets");ok(g.length===2);const b=[...g[1].querySelectorAll(".pre")];ok(b.length===3);b[0].click()}
    ok(S.speed.mode==="lite"&&!S.speed.on.desk&&S.speed.on.lyrics&&S.speed.on.viz);ok(await saveStep());log.push("speed");
    step=8;render();ok($("#body").querySelectorAll(".si").length===7);
    step=7;render();$("#body").querySelectorAll(".presets")[0].querySelectorAll(".pre")[1].click();
    ok(S.speed.edition==="tery"&&$("#steps").children.length===4);ok(await saveStep());log.push("tery");
    step=8;render();ok($("#body").querySelectorAll(".si").length===2);
    return JSON.stringify({ok:true,log});
  }catch(e){return JSON.stringify({ok:false,log,err:String(e&&e.stack||e)})}
};
</script>
</body>
</html>
"""
