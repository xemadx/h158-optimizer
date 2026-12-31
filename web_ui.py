"""Self-contained RTL Persian dark-mode Web Dashboard (v2 — Vazirmatn + Graphical 4G/5G Antennas)."""

HTML_PAGE = r"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>H158-381 Optimizer — بهینه‌ساز حرفه‌ای 5G CPE Pro 5</title>
<style>
@font-face{
  font-family:"Vazirmatn";
  src:url("/fonts/Vazirmatn.woff2") format("woff2");
  font-weight:100 900;
  font-style:normal;
  font-display:swap;
}
:root{
  --bg:#060b16;
  --panel:#0e1629;
  --panel-solid:#0e1629;
  --panel2:#15203a;
  --border:rgba(99,130,196,.20);
  --border-hi:rgba(56,189,248,.48);
  --text:#f1f5ff;
  --muted:#8fa1c4;
  --accent:#3b82f6;
  --accent2:#22d3ee;
  --good:#10b981;
  --ok:#38bdf8;
  --warn:#f59e0b;
  --bad:#ef4444;
  --radius:16px;
  --shadow:0 8px 24px rgba(0,0,0,.32);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;min-height:100vh;scroll-behavior:auto}
body{
  background-color:var(--bg);
  background-image:linear-gradient(160deg,#081226 0%,#060b16 48%,#07111e 100%);
  color:var(--text);
  font-family:"Vazirmatn",Tahoma,"Segoe UI",system-ui,sans-serif;
  line-height:1.6;
  -webkit-font-smoothing:antialiased;
}
button,input,select{font-family:inherit;font-size:.92rem}
.num{font-variant-numeric:tabular-nums;direction:ltr;display:inline-block}
.ltr{direction:ltr;display:inline-block}
.hidden{display:none!important}
.container{max-width:1320px;margin:0 auto;padding:18px 18px 40px}

/* Top header */
.topbar{
  display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between;
  background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);
  padding:14px 20px;margin-bottom:16px;box-shadow:var(--shadow);contain:layout style;
}
.brand{display:flex;align-items:center;gap:13px}
.brand-logo{
  width:46px;height:46px;border-radius:14px;display:flex;align-items:center;justify-content:center;
  background:linear-gradient(135deg,#10b981 0%,#06b6d4 52%,#3b82f6 100%);
  color:#04101d;font-weight:900;font-size:.95rem;letter-spacing:.4px;
  box-shadow:0 8px 22px rgba(16,185,129,.28);
}
.brand h1{margin:0;font-size:1.12rem;font-weight:800;letter-spacing:-.2px}
.brand small{color:var(--muted);display:block;font-size:.79rem;font-weight:500}

.top-right{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.mini-antenna{
  display:inline-flex;align-items:center;gap:7px;padding:6px 12px;border-radius:12px;
  background:rgba(12,19,36,.9);border:1px solid var(--border);font-size:.82rem;font-weight:800;
}
.mini-bars{display:inline-flex;align-items:flex-end;gap:2.5px;height:15px}
.mini-bars i{display:block;width:3.5px;border-radius:2px;background:rgba(148,163,184,.2);transition:.25s}
.mini-bars i:nth-child(1){height:28%}.mini-bars i:nth-child(2){height:46%}.mini-bars i:nth-child(3){height:64%}.mini-bars i:nth-child(4){height:82%}.mini-bars i:nth-child(5){height:100%}
.mini-bars.on-5g i.on{background:#10b981;box-shadow:0 0 8px rgba(16,185,129,.65)}
.mini-bars.on-4g i.on{background:#38bdf8;box-shadow:0 0 7px rgba(56,189,248,.55)}
.mini-bars.on-warn i.on{background:#f59e0b}
.mini-bars.on-bad i.on{background:#ef4444}

.pill{
  padding:6px 12px;border-radius:999px;font-size:.8rem;font-weight:700;
  background:var(--panel2);border:1px solid var(--border);color:var(--text);
  display:inline-flex;align-items:center;gap:6px;
}
.pill.g5{background:rgba(16,185,129,.15);border-color:rgba(16,185,129,.45);color:#6ee7b7}
.pill.g4{background:rgba(245,158,11,.13);border-color:rgba(245,158,11,.42);color:#fcd34d}
.pill.bad{background:rgba(239,68,68,.15);border-color:rgba(239,68,68,.45);color:#fca5a5}
.pill.ok{background:rgba(56,189,248,.13);border-color:rgba(56,189,248,.42);color:#7dd3fc}
.dot{width:8px;height:8px;border-radius:50%;background:var(--muted);display:inline-block}
.dot.live{background:var(--good);box-shadow:0 0 0 0 rgba(16,185,129,.6);animation:pulse 1.8s infinite}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(16,185,129,.6)}70%{box-shadow:0 0 0 7px rgba(16,185,129,0)}100%{box-shadow:0 0 0 0 rgba(16,185,129,0)}}

/* Tabs */
.tabs{
  display:flex;flex-wrap:wrap;gap:6px;padding:6px;margin-bottom:16px;
  background:var(--panel);border:1px solid var(--border);border-radius:16px;
  box-shadow:var(--shadow);contain:layout style;
}
.tab{
  flex:1;min-width:130px;background:transparent;border:1px solid transparent;color:var(--muted);
  padding:10px 14px;border-radius:12px;cursor:pointer;font-weight:700;font-size:.89rem;
  transition:.18s;display:inline-flex;align-items:center;justify-content:center;gap:7px;
}
.tab:hover{color:var(--text);background:rgba(255,255,255,.04)}
.tab.active{
  background:linear-gradient(135deg,rgba(16,185,129,.22),rgba(59,130,246,.28));
  border-color:rgba(56,189,248,.45);color:#fff;
  box-shadow:0 4px 16px rgba(14,165,233,.18);
}

/* Cards & layout */
.card{
  background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);
  padding:18px 20px;box-shadow:var(--shadow);margin-bottom:16px;contain:layout style;
}
.card h2,.card h3{margin:0 0 14px;font-size:1rem;font-weight:800;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px}
.grid{display:grid;gap:14px}
.hero-grid{display:grid;grid-template-columns:1.15fr 1fr 1fr;gap:14px;margin-bottom:16px}
.g2{grid-template-columns:repeat(2,minmax(0,1fr))}
.g3{grid-template-columns:repeat(3,minmax(0,1fr))}
.g4{grid-template-columns:repeat(4,minmax(0,1fr))}
@media(max-width:1024px){.hero-grid{grid-template-columns:1fr 1fr}.hero-score{grid-column:span 2}.g4{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:680px){.hero-grid,.g2,.g3,.g4{grid-template-columns:1fr}.hero-score{grid-column:span 1}.tab{min-width:calc(50% - 6px)}}

/* Graphical Antenna Tower Cards */
.antenna-card{
  background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);
  padding:18px 20px;box-shadow:var(--shadow);contain:layout style;
  display:flex;flex-direction:column;justify-content:space-between;position:relative;overflow:hidden;
}
.antenna-card::before{
  content:"";position:absolute;inset:0;opacity:.08;pointer-events:none;
  background:radial-gradient(circle at 18% 20%,var(--glow,#3b82f6),transparent 65%);
}
.antenna-card.nr-card{--glow:#10b981}
.antenna-card.lte-card{--glow:#38bdf8}
.antenna-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}
.ant-badge{
  padding:4px 11px;border-radius:10px;font-weight:900;font-size:.82rem;letter-spacing:.4px;direction:ltr;
}
.ant-badge.nr{background:rgba(16,185,129,.18);color:#6ee7b7;border:1px solid rgba(16,185,129,.45)}
.ant-badge.lte{background:rgba(56,189,248,.16);color:#7dd3fc;border:1px solid rgba(56,189,248,.42)}
.ant-badge.off{background:rgba(148,163,184,.12);color:var(--muted);border:1px solid rgba(148,163,184,.25)}

.tower-wrap{display:flex;align-items:flex-end;justify-content:space-between;gap:14px;padding:8px 0 4px}
.tower-bars{display:flex;align-items:flex-end;gap:7px;height:86px;padding:4px 2px}
.tower-bars .bar{
  width:15px;border-radius:6px 6px 3px 3px;
  background:rgba(148,163,184,.14);border:1px solid rgba(148,163,184,.18);
  transition:background-color .2s,border-color .2s;
}
.tower-bars .bar:nth-child(1){height:26%}
.tower-bars .bar:nth-child(2){height:44%}
.tower-bars .bar:nth-child(3){height:62%}
.tower-bars .bar:nth-child(4){height:81%}
.tower-bars .bar:nth-child(5){height:100%}
.tower-bars.nr .bar.active{
  background:linear-gradient(180deg,#34d399 0%,#059669 100%);
  border-color:rgba(110,231,183,.75);
}
.tower-bars.lte .bar.active{
  background:linear-gradient(180deg,#38bdf8 0%,#2563eb 100%);
  border-color:rgba(125,211,252,.72);
}
.tower-bars.warn .bar.active{
  background:linear-gradient(180deg,#fbbf24 0%,#d97706 100%);
  border-color:rgba(253,224,71,.7);
}
.tower-bars.bad .bar.active{
  background:linear-gradient(180deg,#f87171 0%,#dc2626 100%);
  border-color:rgba(252,165,165,.7);
}
.tower-stats{text-align:left;direction:ltr}
.tower-stats .big-db{font-size:2rem;font-weight:900;line-height:1.05;font-variant-numeric:tabular-nums}
.tower-stats .sinr-line{font-size:.9rem;font-weight:700;margin-top:4px;color:var(--muted)}
.tower-foot{
  display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center;
  border-top:1px solid var(--border);margin-top:10px;padding-top:9px;font-size:.78rem;color:var(--muted);
}

/* Radial Gauge */
.hero-score{
  background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);
  padding:16px 18px;box-shadow:var(--shadow);contain:layout style;
  display:flex;align-items:center;gap:16px;
}
.gauge-svg-wrap{position:relative;width:138px;height:138px;flex-shrink:0}
.gauge-svg-wrap svg{width:100%;height:100%;transform:rotate(-90deg)}
.gauge-center{
  position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;
}
.gauge-val{font-size:2.6rem;font-weight:900;line-height:1;font-variant-numeric:tabular-nums}
.gauge-sub{font-size:.72rem;color:var(--muted);margin-top:2px}
.score-meta h3{margin:0 0 6px;font-size:1.1rem;font-weight:800}
.score-meta p{margin:0;color:var(--muted);font-size:.82rem;line-height:1.55}

/* CA Visual Bar */
.ca-bar{display:flex;gap:6px;width:100%;height:38px;margin-bottom:12px}
.ca-seg{
  border-radius:10px;display:flex;align-items:center;justify-content:center;gap:6px;
  font-weight:800;font-size:.84rem;direction:ltr;padding:0 10px;min-width:74px;
  border:1px solid;transition:.3s;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
}
.ca-seg.nr{background:linear-gradient(135deg,rgba(16,185,129,.26),rgba(6,182,212,.22));border-color:rgba(16,185,129,.55);color:#d1fae5}
.ca-seg.lte{background:linear-gradient(135deg,rgba(59,130,246,.24),rgba(56,189,248,.18));border-color:rgba(56,189,248,.48);color:#dbeafe}

/* Metrics */
.metric{
  background:var(--panel2);border:1px solid var(--border);border-radius:14px;padding:12px 14px;
  transition:.16s;
}
.metric:hover{border-color:var(--border-hi)}
.metric .lbl{color:var(--muted);font-size:.77rem;display:flex;justify-content:space-between;gap:6px;margin-bottom:4px}
.metric .val{font-size:1.38rem;font-weight:800;direction:ltr;text-align:right;font-variant-numeric:tabular-nums}
.metric .sub{color:var(--muted);font-size:.75rem;direction:ltr;text-align:right;margin-top:2px}
.good{color:var(--good)!important}.ok{color:var(--ok)!important}.warn{color:var(--warn)!important}.bad{color:var(--bad)!important}

/* Buttons & inputs */
.btn{
  border:1px solid var(--border);background:var(--panel2);color:var(--text);
  padding:9px 15px;border-radius:11px;cursor:pointer;font-weight:700;font-size:.88rem;
  transition:.16s;display:inline-flex;align-items:center;justify-content:center;gap:6px;
}
.btn:hover{border-color:var(--accent2)}
.btn:active{transform:scale(.98)}
.btn:disabled{opacity:.45;cursor:not-allowed;transform:none}
.btn.primary{background:linear-gradient(135deg,#2563eb,#06b6d4);border-color:transparent;color:#fff;box-shadow:0 6px 18px rgba(37,99,235,.28)}
.btn.success{background:linear-gradient(135deg,#059669,#10b981);border-color:transparent;color:#fff;box-shadow:0 6px 18px rgba(16,185,129,.25)}
.btn.danger{background:linear-gradient(135deg,#b91c1c,#ef4444);border-color:transparent;color:#fff}
.btn.warn{background:linear-gradient(135deg,#d97706,#f59e0b);border-color:transparent;color:#0b1020}
.btn.sm{padding:6px 11px;font-size:.81rem;border-radius:9px}
.row{display:flex;flex-wrap:wrap;gap:9px;align-items:center}

input,select{
  background:rgba(7,12,24,.9);border:1px solid var(--border);color:var(--text);
  padding:9px 12px;border-radius:11px;outline:none;transition:.15s;
}
input:focus,select:focus{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(34,211,238,.12)}
label{font-size:.82rem;color:var(--muted);display:block;margin-bottom:5px;font-weight:600}

/* Alerts */
.alert{
  border-radius:14px;padding:12px 16px;margin-bottom:14px;font-weight:600;font-size:.89rem;
  border:1px solid;display:none;
}
.alert.show{display:block}
.alert.danger{background:rgba(239,68,68,.13);border-color:rgba(239,68,68,.48);color:#fecaca}
.alert.warn{background:rgba(245,158,11,.13);border-color:rgba(245,158,11,.48);color:#fde68a}
.alert.info{background:rgba(56,189,248,.12);border-color:rgba(56,189,248,.42);color:#bae6fd}
.alert.good{background:rgba(16,185,129,.13);border-color:rgba(16,185,129,.48);color:#a7f3d0}

/* Tables */
.table-wrap{overflow-x:auto;border-radius:12px;border:1px solid var(--border)}
table{width:100%;border-collapse:collapse;font-size:.85rem}
th,td{padding:10px 11px;border-bottom:1px solid rgba(99,130,196,.13);text-align:right;white-space:nowrap}
th{color:var(--muted);font-weight:700;background:rgba(9,14,28,.85);font-size:.8rem}
tr:last-child td{border-bottom:none}
tr:hover td{background:rgba(56,189,248,.05)}

/* Bands */
.band-grid{display:flex;flex-wrap:wrap;gap:8px}
.band-btn{
  padding:9px 14px;border-radius:11px;background:var(--panel2);border:1px solid var(--border);
  color:var(--muted);cursor:pointer;font-weight:800;direction:ltr;transition:.14s;
  display:inline-flex;align-items:center;gap:6px;
}
.band-btn:hover{border-color:var(--accent2);color:var(--text)}
.band-btn.on{
  background:linear-gradient(135deg,rgba(16,185,129,.22),rgba(34,211,238,.2));
  border-color:var(--accent2);color:#fff;box-shadow:0 4px 12px rgba(34,211,238,.16);
}

/* Position Finder */
.finder-hero{
  display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px;
}
@media(max-width:720px){.finder-hero{grid-template-columns:1fr}}
.finder-card{
  background:var(--panel2);border:1px solid var(--border);border-radius:16px;padding:18px;text-align:center;
}
.finder-card .lbl{color:var(--muted);font-size:.86rem;font-weight:600;margin-bottom:4px}
.finder-big{font-size:2.7rem;font-weight:900;direction:ltr;line-height:1.1;font-variant-numeric:tabular-nums}
.finder-card .peak{font-size:.79rem;color:var(--accent2);margin-top:6px;direction:ltr;font-weight:700}

/* Logs & Sparklines & Progress */
.log-box{
  background:#050913;border:1px solid var(--border);border-radius:12px;padding:12px 14px;
  font-family:Consolas,"JetBrains Mono",monospace;font-size:.81rem;direction:ltr;text-align:left;
  max-height:250px;overflow-y:auto;white-space:pre-wrap;color:#b8c7eb;line-height:1.5;
}
.progress{height:11px;background:#080e1d;border-radius:999px;overflow:hidden;border:1px solid var(--border);margin:10px 0}
.progress>div{height:100%;background:linear-gradient(90deg,#3b82f6,#22d3ee,#10b981);width:0%;transition:width .38s}
.score-mini{display:inline-flex;align-items:center;gap:7px;direction:ltr}
.score-bar{width:54px;height:6px;border-radius:99px;background:rgba(148,163,184,.18);overflow:hidden}
.score-bar>i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#3b82f6,#10b981)}
svg.spark{width:100%;height:78px;background:#080e1c;border:1px solid var(--border);border-radius:12px}

/* Login */
.login-wrap{max-width:460px;margin:8vh auto;padding:18px}
.login-card{
  background:var(--panel);border:1px solid var(--border);border-radius:22px;padding:28px;
  box-shadow:0 20px 50px rgba(0,0,0,.48);
}
.toast{
  position:fixed;bottom:20px;left:20px;background:#0d162b;border:1px solid var(--accent2);
  color:#fff;padding:12px 18px;border-radius:13px;box-shadow:var(--shadow);z-index:999;
  font-weight:700;font-size:.88rem;display:none;max-width:440px;
}
.toast.show{display:block;animation:slideUp .2s ease}
.toast.err{border-color:var(--bad);background:#281017}
@keyframes slideUp{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.hint-link{color:var(--accent2);text-decoration:none;font-weight:700}
.hint-link:hover{text-decoration:underline}
</style>
</head>
<body>

<div id="toast" class="toast"></div>

<!-- LOGIN -->
<div id="loginView" class="login-wrap">
  <div class="login-card">
    <div class="brand" style="margin-bottom:20px">
      <div class="brand-logo">5G+</div>
      <div>
        <h1 style="font-size:1.22rem">بهینه‌ساز مودم H158-381</h1>
        <small>نسخه ۲ — فونت وزیرمتن، آنتن گرافیکی 4G/5G و مکان‌یاب زنده</small>
      </div>
    </div>
    <div id="loginErr" class="alert danger"></div>
    <div style="margin-bottom:13px">
      <label>آدرس پنل مودم</label>
      <div class="row">
        <input id="hostInput" style="flex:1;direction:ltr" value="https://192.168.70.1" placeholder="https://192.168.70.1"/>
        <button class="btn" onclick="autoDetect()">تشخیص خودکار</button>
      </div>
    </div>
    <div style="margin-bottom:13px">
      <label>نام کاربری پنل مودم</label>
      <input id="userInput" style="width:100%;direction:ltr" value="Admin"/>
    </div>
    <div style="margin-bottom:18px">
      <label>رمز عبور پنل مودم</label>
      <input id="passInput" type="password" style="width:100%;direction:ltr" placeholder="Password"/>
    </div>
    <button id="loginBtn" class="btn primary" style="width:100%;padding:12px;font-size:.98rem" onclick="doLogin()">ورود به مودم</button>
    <p style="font-size:.77rem;color:var(--muted);margin:14px 0 0;text-align:center">
      هیچ رمزی ذخیره نمی‌شود • کاملاً آفلاین و محلی روی <span class="ltr">127.0.0.1</span> • بدون دست‌کاری فریمور/آنلاک
    </p>
  </div>
</div>

<!-- MAIN APP -->
<div id="appView" class="container hidden">
  <header class="topbar">
    <div class="brand">
      <div class="brand-logo">5G</div>
      <div>
        <h1 id="devTitle">H158-381 — 5G CPE Pro 5</h1>
        <small id="devSub">در حال اتصال...</small>
      </div>
    </div>
    <div class="top-right">
      <div class="mini-antenna" title="آنتن 4G LTE">
        <span style="color:#7dd3fc">4G</span>
        <div id="topBars4" class="mini-bars on-4g"><i></i><i></i><i></i><i></i><i></i></div>
      </div>
      <div class="mini-antenna" title="آنتن 5G NR">
        <span id="topLbl5" style="color:#6ee7b7">5G</span>
        <div id="topBars5" class="mini-bars on-5g"><i></i><i></i><i></i><i></i><i></i></div>
      </div>
      <span id="pillBw" class="pill ok num">0 MHz</span>
      <span id="pillRrc" class="pill"><span id="rrcDot" class="dot"></span><span id="rrcTxt">RRC</span></span>
      <button class="btn sm success" onclick="wake5G()">بیدار کردن 5G</button>
      <button class="btn sm" onclick="doLogout()">خروج</button>
    </div>
  </header>

  <nav class="tabs">
    <button class="tab active" data-tab="dash" onclick="showTab('dash')">📊 داشبورد زنده</button>
    <button class="tab" data-tab="finder" onclick="showTab('finder')">📍 مکان‌یاب زنده</button>
    <button class="tab" data-tab="opt" onclick="showTab('opt')">⚡ بهینه‌ساز خودکار</button>
    <button class="tab" data-tab="lock" onclick="showTab('lock')">🔒 قفل باند و دکل</button>
    <button class="tab" data-tab="lab" onclick="showTab('lab')">🛠️ تنظیمات و API</button>
  </nav>

  <div id="globalAlert" class="alert"></div>

  <!-- TAB 1: DASHBOARD -->
  <section id="tab-dash">
    <!-- Hero Row: Radial Gauge + 5G Tower + 4G Tower -->
    <div class="hero-grid">
      <div class="hero-score">
        <div class="gauge-svg-wrap">
          <svg viewBox="0 0 120 120">
            <defs>
              <linearGradient id="gGrad" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#3b82f6"/>
                <stop offset="55%" stop-color="#22d3ee"/>
                <stop offset="100%" stop-color="#10b981"/>
              </linearGradient>
            </defs>
            <circle cx="60" cy="60" r="50" fill="none" stroke="rgba(148,163,184,.15)" stroke-width="11"/>
            <circle id="gaugeArc" cx="60" cy="60" r="50" fill="none" stroke="url(#gGrad)" stroke-width="11"
              stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="314.16" style="transition:stroke-dashoffset .5s ease"/>
          </svg>
          <div class="gauge-center">
            <div id="dashScore" class="gauge-val">--</div>
            <div class="gauge-sub">از ۱۰۰</div>
          </div>
        </div>
        <div class="score-meta">
          <h3 id="dashGrade">در حال بررسی...</h3>
          <p id="dashOp">اپراتور: -</p>
          <p id="dashCellMeta" class="ltr" style="font-size:.78rem;margin-top:4px">eNB: - | PCI: -</p>
          <p id="dashTraffic" style="font-size:.78rem;margin-top:4px">ترافیک: -</p>
        </div>
      </div>

      <!-- 5G NR Graphical Antenna -->
      <div class="antenna-card nr-card">
        <div class="antenna-head">
          <span style="font-weight:800;font-size:.95rem">آنتن 5G NR</span>
          <span id="nrBadge" class="ant-badge off">5G OFF</span>
        </div>
        <div class="tower-wrap">
          <div id="bars5g" class="tower-bars nr">
            <div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div>
          </div>
          <div class="tower-stats">
            <div id="nrRsrpHero" class="big-db">--</div>
            <div id="nrSinrHero" class="sinr-line">SINR: --</div>
            <div id="nrBarsTxt" style="font-size:.76rem;color:var(--muted);margin-top:2px">0 / 5 bars</div>
          </div>
        </div>
        <div class="tower-foot">
          <span>PCI: <b id="nrPciFoot" class="num">-</b></span>
          <span>RSRQ: <b id="nrRsrqFoot" class="num">-</b></span>
          <span>Rank: <b id="nrRankFoot" class="num">-</b></span>
          <span>CQI: <b id="nrCqiFoot" class="num">-</b></span>
        </div>
      </div>

      <!-- 4G LTE Graphical Antenna -->
      <div class="antenna-card lte-card">
        <div class="antenna-head">
          <span style="font-weight:800;font-size:.95rem">آنتن 4G LTE (لنگر)</span>
          <span id="lteBadge" class="ant-badge lte">LTE</span>
        </div>
        <div class="tower-wrap">
          <div id="bars4g" class="tower-bars lte">
            <div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div>
          </div>
          <div class="tower-stats">
            <div id="lteRsrpHero" class="big-db">--</div>
            <div id="lteSinrHero" class="sinr-line">SINR: --</div>
            <div id="lteBarsTxt" style="font-size:.76rem;color:var(--muted);margin-top:2px">0 / 5 bars</div>
          </div>
        </div>
        <div class="tower-foot">
          <span>PCI: <b id="ltePciFoot" class="num">-</b></span>
          <span>RSRQ: <b id="lteRsrqFoot" class="num">-</b></span>
          <span>RSSI: <b id="lteRssiFoot" class="num">-</b></span>
          <span>CQI: <b id="lteCqiFoot" class="num">-</b></span>
        </div>
      </div>
    </div>

    <!-- Carrier Aggregation Visual Bar + Detailed Cards -->
    <div class="card">
      <h3>
        <span>تجمیع فرکانس فعال (Carrier Aggregation)</span>
        <span id="caSummary" class="pill ok num">0 MHz • 0 CA</span>
      </h3>
      <div id="caBar" class="ca-bar"></div>
      <div class="grid g4">
        <div class="metric"><div class="lbl"><span>NR Bandwidth / ARFCN</span><span>5G</span></div><div id="mNrBw" class="val">-</div><div id="mNrEarfcn" class="sub">-</div></div>
        <div class="metric"><div class="lbl"><span>NR MCS / BLER</span><span>مدولاسیون</span></div><div id="mNrMcs" class="val">-</div><div id="mNrBler" class="sub">-</div></div>
        <div class="metric"><div class="lbl"><span>LTE EARFCN / BW</span><span>لنگر</span></div><div id="mLteBw" class="val">-</div><div id="mLteEarfcn" class="sub">-</div></div>
        <div class="metric"><div class="lbl"><span>LTE MCS / MIMO</span><span>مدولاسیون</span></div><div id="mLteMcs" class="val">-</div><div id="mLteTm" class="sub">-</div></div>
      </div>
    </div>

    <!-- Live Sparklines -->
    <div class="card">
      <h3>نمودار زنده‌ی کیفیت و پهنای باند (۶۰ ثانیه اخیر)</h3>
      <div class="grid g3">
        <div><label>NR SINR (هدف: بالای +10 dB)</label><svg id="spNrSinr" class="spark" viewBox="0 0 300 78"></svg></div>
        <div><label>LTE SINR (هدف: بالای +5 dB)</label><svg id="spLteSinr" class="spark" viewBox="0 0 300 78"></svg></div>
        <div><label>پهنای باند کل تجمیع‌شده (MHz)</label><svg id="spBw" class="spark" viewBox="0 0 300 78"></svg></div>
      </div>
    </div>

    <div class="grid g2">
      <div class="card">
        <h3>دکل‌های همسایه (تشخیص تداخل هم‌فرکانس)</h3>
        <div class="table-wrap">
          <table>
            <thead><tr><th>باند</th><th>EARFCN</th><th>PCI</th><th>RSRP</th><th>RSRQ</th><th>RSSI</th></tr></thead>
            <tbody id="nbrBody"><tr><td colspan="6" style="color:var(--muted)">در حال دریافت...</td></tr></tbody>
          </table>
        </div>
      </div>
      <div class="card">
        <h3>تحلیل هوشمند + مشخصات اتصال</h3>
        <ul id="tipsList" style="margin:0;padding-right:18px;font-size:.89rem"></ul>
        <hr style="border:none;border-top:1px solid var(--border);margin:14px 0"/>
        <div id="infoMini" class="grid g2" style="font-size:.84rem;gap:8px"></div>
      </div>
    </div>
  </section>

  <!-- TAB 2: POSITION FINDER -->
  <section id="tab-finder" class="hidden">
    <div class="card">
      <h2>
        <span>مکان‌یاب زنده مودم (یافتن بهترین پنجره و زاویه)</span>
        <span class="row">
          <button class="btn sm primary" onclick="openArFinder()">📡 جهت‌یاب AR 3D (دوربین)</button>
          <button class="btn sm" id="beepBtn" onclick="toggleBeep()">🔊 صدای راهنما: خاموش</button>
          <button class="btn sm success" id="keepAliveBtn" onclick="keepAliveLoopToggle()">بیدار نگه داشتن 5G: خاموش</button>
          <button class="btn sm" onclick="resetPeaks()">ریست رکوردها</button>
        </span>
      </h2>
      <div class="finder-hero">
        <div class="antenna-card nr-card">
          <div class="antenna-head"><span style="font-weight:800">قدرت و کیفیت 5G NR</span><span id="fNrBadge" class="ant-badge off">5G</span></div>
          <div class="tower-wrap">
            <div id="fbars5g" class="tower-bars nr"><div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div></div>
            <div class="tower-stats">
              <div id="fNrSinr" class="big-db">--</div>
              <div id="fNrRsrp" class="sinr-line">RSRP: --</div>
              <div id="fNrSinrPeak" style="font-size:.78rem;color:var(--accent2);font-weight:700">Best SINR: --</div>
            </div>
          </div>
        </div>
        <div class="antenna-card lte-card">
          <div class="antenna-head"><span style="font-weight:800">قدرت و کیفیت 4G LTE</span><span id="fLteBadge" class="ant-badge lte">LTE</span></div>
          <div class="tower-wrap">
            <div id="fbars4g" class="tower-bars lte"><div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div></div>
            <div class="tower-stats">
              <div id="fLteSinr" class="big-db">--</div>
              <div id="fLteRsrp" class="sinr-line">RSRP: --</div>
              <div id="fLteSinrPeak" style="font-size:.78rem;color:var(--accent2);font-weight:700">Best SINR: --</div>
            </div>
          </div>
        </div>
      </div>

      <div class="grid g3" style="margin-bottom:14px">
        <div class="finder-card"><div class="lbl">امتیاز کل (۰ تا ۱۰۰)</div><div id="fScore" class="finder-big">--</div><div id="fScorePeak" class="peak">Best: --</div></div>
        <div class="finder-card"><div class="lbl">پهنای باند فعال</div><div id="fBwVal" class="finder-big">--</div><div id="fCaTxt" class="peak">--</div></div>
        <div class="finder-card"><div class="lbl">دکل فعال (LTE / NR)</div><div id="fPciVal" class="finder-big" style="font-size:2rem">--</div><div id="fRankTxt" class="peak">Rank: --</div></div>
      </div>

      <div class="row">
        <input id="spotName" placeholder="نام این نقطه (مثلاً: پنجره جنوبی، زاویه ۴۵ درجه)" style="flex:1;min-width:220px"/>
        <button class="btn primary" onclick="recordSpot()">ثبت این نقطه در جدول مقایسه</button>
      </div>
    </div>

    <div class="card">
      <h3>
        <span>نقاط ثبت‌شده (مرتب‌شده از بهترین به ضعیف‌ترین — ذخیره خودکار)</span>
        <button class="btn sm danger" onclick="clearSpots()">پاک کردن همه</button>
      </h3>
      <div class="table-wrap">
        <table>
          <thead><tr><th>نام نقطه</th><th>امتیاز</th><th>باند فعال</th><th>PCI / NR</th><th>NR RSRP</th><th>NR SINR</th><th>LTE SINR</th></tr></thead>
          <tbody id="spotsBody"><tr><td colspan="7" style="color:var(--muted)">هنوز نقطه‌ای ثبت نشده است.</td></tr></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 3: AUTO OPTIMIZER -->
  <section id="tab-opt" class="hidden">
    <div class="card">
      <h2>
        <span>بهینه‌ساز خودکار باند و حالت شبکه (ضدپرش 5G + تست پینگ واقعی)</span>
        <span class="row">
          <button class="btn sm" onclick="saveBaseline()">ذخیره بکاپ الان</button>
          <button class="btn sm warn" onclick="revertBaseline()">بازگردانی بکاپ اولیه</button>
        </span>
      </h2>
      <div class="grid g4" style="margin-bottom:12px">
        <div>
          <label>نوع اسکن</label>
          <select id="optType" style="width:100%">
            <option value="5g_stability">ضدپرش 5G (پیشنهادی — ~۱.۵ دقیقه)</option>
            <option value="quick">سریع (۷ ترکیب اصلی — ~۱.۵ دقیقه)</option>
            <option value="full">کامل (همه باندهای FDD/TDD/4G — ~۴ دقیقه)</option>
          </select>
        </div>
        <div>
          <label>نمونه زنده برای هر ترکیب</label>
          <select id="optSamples" style="width:100%">
            <option value="3">۳ نمونه (سریع)</option>
            <option value="4" selected>۴ نمونه (متعادل)</option>
            <option value="6">۶ نمونه (دقیق / ضدپرش)</option>
          </select>
        </div>
        <div>
          <label>سرور پینگ</label>
          <input id="optPingHost" value="1.1.1.1" style="width:100%;direction:ltr"/>
        </div>
        <div style="display:flex;align-items:flex-end;gap:8px">
          <button id="optStartBtn" class="btn primary" style="flex:1" onclick="startOpt()">شروع بهینه‌سازی</button>
          <button id="optStopBtn" class="btn danger hidden" onclick="stopOpt()">توقف</button>
        </div>
      </div>
      <div class="row" style="justify-content:space-between;font-size:.86rem;color:var(--muted)">
        <span id="optStatus">آماده</span>
        <span id="optPct" class="num">0%</span>
      </div>
      <div class="progress"><div id="optBar"></div></div>
      <div id="optLogs" class="log-box">منتظر شروع اسکن...</div>
    </div>

    <div class="card">
      <h3>
        <span>جدول رتبه‌بندی ترکیب‌ها</span>
        <span class="row">
          <button class="btn sm" onclick="stepRank(-1)">قبلی</button>
          <button class="btn sm" onclick="stepRank(1)">بعدی</button>
        </span>
      </h3>
      <div class="table-wrap">
        <table>
          <thead><tr><th>رتبه</th><th>امتیاز</th><th>ترکیب</th><th>5G</th><th>پهنای باند</th><th>NR RSRP / SINR</th><th>LTE SINR</th><th>پینگ / جیتر</th><th>PCI / NR</th><th>وضعیت</th><th>اعمال</th></tr></thead>
          <tbody id="optBody"><tr><td colspan="11" style="color:var(--muted)">هنوز اسکنی انجام نشده است.</td></tr></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 4: BAND & CELL LOCK -->
  <section id="tab-lock" class="hidden">
    <div class="card">
      <h2>حالت شبکه و قفل باند LTE (لنگر 5G)</h2>
      <div class="grid g2" style="margin-bottom:14px">
        <div>
          <label>حالت شبکه (Network Mode)</label>
          <select id="modeSelect" style="width:100%">
            <option value="nsa">5G NSA فقط (سریع‌ترین اتصال برای همراه اول)</option>
            <option value="sa_nsa">5G SA + NSA (خودکار)</option>
            <option value="sa">5G SA فقط</option>
            <option value="4g">4G LTE فقط</option>
            <option value="4g_fdd">4G FDD فقط</option>
            <option value="4g_tdd">4G TDD فقط</option>
          </select>
        </div>
        <div style="display:flex;align-items:flex-end;gap:8px;flex-wrap:wrap">
          <button class="btn primary" onclick="applyBands()">اعمال حالت و باندها</button>
          <button class="btn sm" onclick="selectPresetBands([7])">فقط B7</button>
          <button class="btn sm" onclick="selectPresetBands([3,7])">B3+B7</button>
          <button class="btn sm" onclick="selectPresetBands([1,3,7])">B1+B3+B7</button>
          <button class="btn sm" onclick="selectPresetBands([1,3,7,40])">B1+B3+B7+B40</button>
        </div>
      </div>
      <label>باندهای مجاز LTE (روی هر باند کلیک کنید)</label>
      <div id="bandGrid" class="band-grid"></div>
    </div>

    <div class="alert info show">
      💡 <b>نکته مهم فریمورهای du (`C1636`):</b> در این فریمور، قفل باند <b>4G + 5G (مثل `N78` و تفکیک `Pcell+Scell` / `Scell`)</b> از طریق صفحه توسعه‌دهنده مودم نیز در دسترس است:
      <a id="devLockLink" class="hint-link ltr" href="https://192.168.70.1/?origin=xxx#/developermode/lockband" target="_blank">/?origin=xxx#/developermode/lockband</a>
      — اگر API دستی قفل دکل خطای `100011` یا `100002` داد، از همین صفحه مودم برای قفل `B7` (`Pcell+Scell`) و `N78` (`Pcell+Scell`) استفاده کنید.
    </div>

    <div class="card">
      <h2>
        <span>قفل دکل (Cell Lock — لیست اعتماد)</span>
        <span class="row">
          <button class="btn sm success" onclick="lockCurrentLteCell()">قفل روی دکل فعلی LTE</button>
          <button class="btn sm danger" onclick="unlockAllCells()">باز کردن قفل</button>
        </span>
      </h2>
      <div id="clStatus" class="row" style="margin-bottom:12px"></div>
      <div class="grid g4" style="margin-bottom:12px">
        <div><label>نوع</label><select id="clType" style="width:100%"><option value="2">LTE (4G)</option><option value="3">NR (5G)</option></select></div>
        <div><label>باند</label><input id="clBand" type="number" style="width:100%;direction:ltr" placeholder="7"/></div>
        <div><label>PCI</label><input id="clPci" type="number" style="width:100%;direction:ltr" placeholder="178"/></div>
        <div><label>TAC</label><input id="clTac" type="number" style="width:100%;direction:ltr" placeholder="47210"/></div>
      </div>
      <div class="row" style="margin-bottom:14px">
        <div style="flex:1"><label>Cell ID (عددی)</label><input id="clCid" type="number" style="width:100%;direction:ltr" placeholder="23610420"/></div>
        <button class="btn primary" style="margin-top:22px" onclick="addManualCell()">افزودن و فعال‌سازی قفل</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>نوع</th><th>باند</th><th>PCI</th><th>TAC</th><th>Cell ID</th><th>حذف</th></tr></thead>
          <tbody id="clBody"><tr><td colspan="6" style="color:var(--muted)">لیست اعتماد خالی است.</td></tr></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 5: LAB & INSPECTOR -->
  <section id="tab-lab" class="hidden">
    <div class="grid g2">
      <div class="card">
        <h3>پروفایل‌های APN</h3>
        <div class="table-wrap" style="margin-bottom:12px">
          <table>
            <thead><tr><th>#</th><th>نام</th><th>APN</th><th>نوع IP</th><th>وضعیت</th></tr></thead>
            <tbody id="apnBody"></tbody>
          </table>
        </div>
        <div class="row">
          <input id="apnName" placeholder="نام (مثلاً MCI-5G)" style="flex:1"/>
          <input id="apnVal" placeholder="APN (مثلاً mcinet)" style="flex:1;direction:ltr"/>
          <button class="btn primary" onclick="addApn()">ایجاد و فعال‌سازی</button>
        </div>
      </div>

      <div class="card">
        <h3>تنظیمات وای‌فای و CWMP (TR-069)</h3>
        <div class="grid g2" style="margin-bottom:10px">
          <div><label>کانال 2.4GHz (پیشنهاد: 1 / 6 / 11)</label><select id="wCh2" style="width:100%"><option>1</option><option>6</option><option>11</option><option>0</option></select></div>
          <div><label>پهنای باند 2.4GHz</label><select id="wBw2" style="width:100%"><option value="20">20 MHz</option><option value="40">40 MHz</option></select></div>
          <div><label>کانال 5GHz (غیر-DFS = بوت فوری)</label><select id="wCh5" style="width:100%"><option value="36">36 (فوری / غیر-DFS)</option><option value="40">40 (فوری / غیر-DFS)</option><option value="44">44 (فوری / غیر-DFS)</option><option value="48">48 (فوری / غیر-DFS)</option><option value="52">52 (DFS)</option><option value="100">100 (DFS)</option></select></div>
          <div><label>پهنای باند 5GHz</label><select id="wBw5" style="width:100%"><option value="80">80 MHz</option><option value="40">40 MHz</option><option value="160">160 MHz</option></select></div>
        </div>
        <div class="row" style="justify-content:space-between">
          <button class="btn primary" onclick="saveWifi()">ذخیره وای‌فای</button>
          <button class="btn sm" id="cwmpBtn" onclick="toggleCwmp()">CWMP: -</button>
        </div>
        <div id="wifiHosts" style="margin-top:12px;font-size:.82rem;color:var(--muted)"></div>
      </div>
    </div>

    <div class="card">
      <h3>تست پینگ مستقیم از خود مودم</h3>
      <div class="row" style="margin-bottom:10px">
        <input id="pingHost" value="1.1.1.1" style="direction:ltr;min-width:190px"/>
        <button class="btn primary" onclick="runPing()">اجرای پینگ</button>
        <button class="btn sm" onclick="$('pingHost').value='1.1.1.1';runPing()">Cloudflare</button>
        <button class="btn sm" onclick="$('pingHost').value='178.22.122.100';runPing()">Shecan</button>
        <button class="btn sm" onclick="$('pingHost').value='8.8.8.8';runPing()">Google</button>
        <button class="btn sm" onclick="$('pingHost').value='2606:4700:4700::1111';runPing()">IPv6 CF</button>
      </div>
      <div id="pingOut" class="log-box" style="max-height:110px">برای شروع تست پینگ دکمه را بزنید...</div>
    </div>

    <div class="card">
      <h3>
        <span>بازرس زنده API مودم (Read-Only Inspector)</span>
        <button class="btn sm" onclick="copyApiOut()">کپی پاسخ</button>
      </h3>
      <div class="row" style="margin-bottom:10px">
        <select id="apiSelect" style="flex:1;direction:ltr"></select>
        <button class="btn primary" onclick="inspectApi()">دریافت پاسخ خام</button>
      </div>
      <div id="apiOut" class="log-box" style="max-height:300px">یک اندپوینت انتخاب کنید...</div>
    </div>
  </section>
</div>

<script>
const $ = id => document.getElementById(id);
let liveTimer = null, optTimer = null, keepAliveTimer = null;
let liveInFlight = false, loggedIn = false;
let lockLoadedAt = 0, labLoadedAt = 0, lastLogCount = 0;
let _htmlCache = Object.create(null);
let _textCache = Object.create(null);
function setHtml(id, html){
  if(_htmlCache[id] === html) return;
  _htmlCache[id] = html;
  const el = $(id); if(el) el.innerHTML = html;
}
function setText(id, txt){
  const s = String(txt);
  if(_textCache[id] === s) return;
  _textCache[id] = s;
  const el = $(id); if(el) el.textContent = s;
}
function setCls(id, cls){
  const el = $(id); if(el && el.className !== cls) el.className = cls;
}
let lastSnap = null, supportedBands = [], selectedBands = new Set(), activeTab = 'dash';
let hist = {nrSinr:[], lteSinr:[], bw:[]};
let peaks = {score:null, nrSinr:null, lteSinr:null, nrRsrp:null};
let spots = [];
try{ spots = JSON.parse(localStorage.getItem('h158_spots')||'[]'); }catch(e){}
let beepOn = false, audioCtx = null, cwmpEnabled = false;
let optResults = [], optActiveRank = null;
const BAND_DESC = {1:'2100',3:'1800',5:'850',7:'2600',8:'900',18:'850',19:'850',20:'800',26:'850',28:'700',32:'1500',34:'2000',38:'2600T',39:'1900T',40:'2300T',41:'2500T',42:'3500T',43:'3700T'};

function toast(msg, err=false){
  const t=$('toast'); t.textContent=msg; t.className='toast show'+(err?' err':'');
  clearTimeout(t._tm); t._tm=setTimeout(()=>t.className='toast',3800);
}
async function api(path, body=null){
  const opt = body ? {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)} : {};
  const r = await fetch(path, opt);
  const j = await r.json();
  if(!r.ok || j.error) throw new Error(j.error || ('HTTP '+r.status));
  return j;
}

function setTowerBars(elId, count, themeClass){
  const el = $(elId); if(!el) return;
  el.className = 'tower-bars ' + themeClass;
  const kids = el.children;
  for(let i=0;i<kids.length;i++) kids[i].classList.toggle('active', i < count);
}
function setMiniBars(elId, count, themeClass){
  const el = $(elId); if(!el) return;
  el.className = 'mini-bars ' + themeClass;
  const kids = el.children;
  for(let i=0;i<kids.length;i++) kids[i].classList.toggle('on', i < count);
}
function colorForSinr(v, isNr){
  if(v==null) return '';
  if(isNr) return v>=12?'good':(v>=5?'ok':(v>=0?'warn':'bad'));
  return v>=10?'good':(v>=3?'ok':(v>=-5?'warn':'bad'));
}
function colorForRsrp(v){
  if(v==null) return '';
  return v>=-80?'good':(v>=-92?'ok':(v>=-104?'warn':'bad'));
}
function barThemeFromScore(bars, isNr){
  if(bars<=0) return '';
  if(bars>=4) return isNr?'nr':'lte';
  if(bars===3) return isNr?'nr':'lte';
  if(bars===2) return 'warn';
  return 'bad';
}

function drawSpark(elId, data, minV, maxV, stroke){
  const el = $(elId); if(!el) return;
  if(!data.length){ el.innerHTML=''; return; }
  const w=300, h=78, pad=8;
  const rng = Math.max(1, maxV - minV);
  const pts = data.map((v,i)=>{
    const x = data.length===1 ? w/2 : pad + (i/(data.length-1))*(w-2*pad);
    const y = h - pad - ((Math.max(minV,Math.min(maxV,v))-minV)/rng)*(h-2*pad);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  });
  const last = pts[pts.length-1].split(',');
  const area = `${pad},${h-pad} ${pts.join(' ')} ${last[0]},${h-pad}`;
  el.innerHTML =
    `<line x1="${pad}" y1="${h/2}" x2="${w-pad}" y2="${h/2}" stroke="rgba(148,163,184,.12)" stroke-dasharray="4 4"/>`+
    `<polygon fill="${stroke}" fill-opacity="0.13" points="${area}"/>`+
    `<polyline fill="none" stroke="${stroke}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" points="${pts.join(' ')}"/>`+
    `<circle cx="${last[0]}" cy="${last[1]}" r="4" fill="${stroke}"/>`;
}

async function autoDetect(){
  try{
    const j = await api('/api/detect');
    if(j.url){ $('hostInput').value = j.url; toast('مودم پیدا شد: '+j.url); }
    else toast('مودم به‌صورت خودکار پیدا نشد.', true);
  }catch(e){ toast(e.message, true); }
}

async function doLogin(){
  $('loginBtn').disabled=true; $('loginErr').className='alert danger';
  try{
    const res = await api('/api/login',{
      host:$('hostInput').value.trim(),
      username:$('userInput').value.trim(),
      password:$('passInput').value
    });
    const baseUrl = res.base_url || $('hostInput').value.trim();
    $('devTitle').textContent = (res.device_name||'H158-381')+' — '+(res.spread_name||'5G CPE Pro 5');
    $('devSub').textContent = 'فریمور: '+(res.info.SoftwareVersion||'-')+' • اپراتور: '+(res.info.operator_name||'-')+' • WAN: '+(res.info.WanIPAddress||'-');
    $('devLockLink').href = baseUrl + '/?origin=xxx#/developermode/lockband';
    $('devLockLink').textContent = baseUrl + '/?origin=xxx#/developermode/lockband';
    $('loginView').classList.add('hidden');
    $('appView').classList.remove('hidden');
    renderSpots();
    await initAfterLogin();
  }catch(e){
    $('loginErr').textContent = e.message;
    $('loginErr').className='alert danger show';
  }finally{ $('loginBtn').disabled=false; }
}

async function doLogout(){
  loggedIn = false;
  clearTimeout(liveTimer); clearInterval(optTimer); clearInterval(keepAliveTimer);
  liveTimer=null; optTimer=null; keepAliveTimer=null;
  _htmlCache = Object.create(null); _textCache = Object.create(null);
  try{ await api('/api/logout',{}); }catch(e){}
  $('appView').classList.add('hidden');
  $('loginView').classList.remove('hidden');
}

function scheduleNextLive(ms){
  clearTimeout(liveTimer);
  if(!loggedIn) return;
  liveTimer = setTimeout(()=>{ if(!document.hidden && loggedIn) refreshLive(); else scheduleNextLive(2000); }, ms);
}

async function initAfterLogin(){
  loggedIn = true;
  try{
    const meta = await api('/api/meta');
    supportedBands = meta.supported_bands || [1,3,7,8,40,41,42];
    const sel = $('apiSelect'); sel.innerHTML='';
    (meta.endpoints||[]).forEach(ep=>{ const o=document.createElement('option'); o.value=ep; o.textContent=ep; sel.appendChild(o); });
    renderBandButtons();
    await refreshLive();
    loadLockState(); loadOptState(); loadLab();
  }catch(e){ toast(e.message, true); }
}

function showTab(name){
  if(activeTab === name) return;
  activeTab = name;
  document.querySelectorAll('.tab').forEach(b=>b.classList.toggle('active', b.dataset.tab===name));
  ['dash','finder','opt','lock','lab'].forEach(t=>$('tab-'+t).classList.toggle('hidden', t!==name));
  if(lastSnap && (name==='dash' || name==='finder')) renderLiveUI(lastSnap);
  const now = Date.now();
  if(name==='lock' && now-lockLoadedAt>15000) loadLockState();
  if(name==='lab' && now-labLoadedAt>15000) loadLab();
  if(name==='opt') loadOptState();
}

document.addEventListener('visibilitychange', ()=>{ if(!document.hidden && loggedIn && !liveInFlight) refreshLive(); });

function playBeep(score){
  if(!beepOn) return;
  try{
    if(!audioCtx) audioCtx = new (window.AudioContext||window.webkitAudioContext)();
    const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
    osc.frequency.value = 280 + score*6.5; g.gain.value = 0.04;
    osc.connect(g); g.connect(audioCtx.destination);
    osc.start(); osc.stop(audioCtx.currentTime+0.09);
  }catch(e){}
}
function toggleBeep(){ beepOn=!beepOn; $('beepBtn').textContent=(beepOn?'🔊 صدای راهنما: روشن':'🔊 صدای راهنما: خاموش'); }
async function openArFinder(){
  if(window.AndroidBridge){
    try{ await api('/api/ar/open', {}); }
    catch(e){ toast(e.message, true); }
  }else{
    toast('جهت‌یاب AR 3D با دوربین و قطب‌نما مخصوص اپلیکیشن اندروید (APK) است!');
  }
}
function keepAliveLoopToggle(){
  if(keepAliveTimer){ clearInterval(keepAliveTimer); keepAliveTimer=null; $('keepAliveBtn').textContent='بیدار نگه داشتن 5G: خاموش'; }
  else{ wake5G(); keepAliveTimer=setInterval(()=>api('/api/wake',{}).catch(()=>{}), 4000); $('keepAliveBtn').textContent='بیدار نگه داشتن 5G: روشن'; }
}
async function wake5G(){
  try{ await api('/api/wake',{}); toast('پینگ ارسال شد؛ پایه‌ی 5G در حال فعال‌سازی است.'); setTimeout(refreshLive, 1500); }
  catch(e){ toast(e.message, true); }
}

async function refreshLive(){
  if(liveInFlight || !loggedIn) return;
  liveInFlight = true;
  try{
    const d = await api('/api/live');
    lastSnap = d;
    if(d.nr.sinr_num!=null){ hist.nrSinr.push(d.nr.sinr_num); if(hist.nrSinr.length>24) hist.nrSinr.shift(); }
    if(d.lte.sinr_num!=null){ hist.lteSinr.push(d.lte.sinr_num); if(hist.lteSinr.length>24) hist.lteSinr.shift(); }
    hist.bw.push(d.total_bw_mhz||0); if(hist.bw.length>24) hist.bw.shift();
    const sc = d.score;
    if(peaks.score===null || sc.score>peaks.score) peaks.score = sc.score;
    if(d.nr.sinr_num!=null && (peaks.nrSinr===null || d.nr.sinr_num>peaks.nrSinr)) peaks.nrSinr = d.nr.sinr_num;
    if(d.lte.sinr_num!=null && (peaks.lteSinr===null || d.lte.sinr_num>peaks.lteSinr)) peaks.lteSinr = d.lte.sinr_num;
    if(d.nr.rsrp_num!=null && (peaks.nrRsrp===null || d.nr.rsrp_num>peaks.nrRsrp)) peaks.nrRsrp = d.nr.rsrp_num;
    renderLiveUI(d);
    if(activeTab==='finder') playBeep(sc.score);
  }catch(e){ console.warn(e); }
  finally{
    liveInFlight = false;
    scheduleNextLive(activeTab==='finder' ? 1800 : 2800);
  }
}

function renderLiveUI(d){
  const sc = d.score;
  const bars4 = d.signal_icon || 0;
  const bars5 = d.is_5g_active ? (d.signal_icon_nr || 0) : 0;

  // Always update tiny topbar status (cheap!)
  setMiniBars('topBars4', bars4, bars4>=3?'on-4g':(bars4===2?'on-warn':'on-bad'));
  setMiniBars('topBars5', bars5, bars5>=3?'on-5g':(bars5>=1?'on-warn':''));
  $('topLbl5').style.color = bars5>0 ? '#6ee7b7' : '#64748b';
  setText('pillBw', (d.total_bw_mhz||0)+' MHz');
  const rrcActive = d.rrc_status==='1';
  setCls('rrcDot', 'dot'+(rrcActive?' live':''));
  setText('rrcTxt', rrcActive ? 'متصل فعال' : 'بیکار (Idle)');

  // Interference alert banner
  if(d.interference_alert){
    setText('globalAlert', '⚠️ '+d.interference_alert.message);
    setCls('globalAlert', 'alert show '+d.interference_alert.level);
  }else{
    setCls('globalAlert', 'alert');
  }

  // Only update DOM of the VISIBLE tab — zero offscreen repaints!
  if(activeTab==='dash'){
    const circ = 314.16;
    const off = (circ - (circ * Math.max(0,Math.min(100,sc.score))/100)).toFixed(2);
    if($('gaugeArc').style.strokeDashoffset !== off) $('gaugeArc').style.strokeDashoffset = off;
    setText('dashScore', sc.score);
    setCls('dashScore', 'gauge-val '+sc.color);
    setText('dashGrade', sc.grade);
    setText('dashOp', 'اپراتور: '+(d.operator||d.plmn||'-'));
    setText('dashCellMeta', 'eNB: '+(d.enb_id||'-')+' | PCI: '+(d.pci||'-'));
    setText('dashTraffic', `کل مصرف: ↓${d.traffic.dl_total_mb}MB ↑${d.traffic.ul_total_mb}MB`);

    setTowerBars('bars5g', bars5, barThemeFromScore(bars5, true));
    setText('nrBadge', d.is_5g_active ? '5G NSA' : '5G OFF');
    setCls('nrBadge', 'ant-badge '+(d.is_5g_active?'nr':'off'));
    setText('nrRsrpHero', d.nr.rsrp || '—');
    setCls('nrRsrpHero', 'big-db '+colorForRsrp(d.nr.rsrp_num));
    setHtml('nrSinrHero', 'SINR: <b class="'+colorForSinr(d.nr.sinr_num,true)+'">'+(d.nr.sinr||'—')+'</b>');
    setText('nrBarsTxt', bars5+' / 5 خط آنتن');
    setText('nrPciFoot', d.nr.pci || '-');
    setText('nrRsrqFoot', d.nr.rsrq || '-');
    setText('nrRankFoot', d.nr.rank || '-');
    setText('nrCqiFoot', d.nr.cqi || '-');

    setTowerBars('bars4g', bars4, barThemeFromScore(bars4, false));
    setText('lteBadge', d.band_info || 'LTE');
    setText('lteRsrpHero', d.lte.rsrp || '—');
    setCls('lteRsrpHero', 'big-db '+colorForRsrp(d.lte.rsrp_num));
    setHtml('lteSinrHero', 'SINR: <b class="'+colorForSinr(d.lte.sinr_num,false)+'">'+(d.lte.sinr||'—')+'</b>');
    setText('lteBarsTxt', bars4+' / 5 خط آنتن');
    setText('ltePciFoot', d.pci || '-');
    setText('lteRsrqFoot', d.lte.rsrq || '-');
    setText('lteRssiFoot', d.lte.rssi || '-');
    setText('lteCqiFoot', (d.lte.cqi0||'-')+(d.lte.cqi1?'/'+d.lte.cqi1:''));

    setText('caSummary', (d.total_bw_mhz||0)+' MHz • '+(d.ca_count||0)+' CA');
    let caHtml = '';
    if((d.carriers||[]).length){
      const tot = Math.max(1, d.total_bw_mhz || d.carriers.length*20);
      caHtml = d.carriers.map(c=>{
        const m = parseFloat(c.bw)||20;
        const flex = Math.max(0.8, m/tot*10);
        return `<div class="ca-seg ${c.is_nr?'nr':'lte'}" style="flex:${flex.toFixed(2)}">${c.band} ${c.bw} ${c.earfcn?'@'+c.earfcn:''}</div>`;
      }).join('');
    }else{
      caHtml = '<div style="color:var(--muted);font-size:.86rem">اطلاعات تجمیع فرکانس در دسترس نیست.</div>';
    }
    setHtml('caBar', caHtml);

    setText('mNrBw', d.nr.dl_bw || '—');
    setText('mNrEarfcn', 'ARFCN: '+(d.nr.earfcn||'—'));
    setText('mNrMcs', (d.nr.dl_mcs||'—').replace(/NRmcsDownCarrier1Code0:/,'DL ').replace(/\s*NRmcsDownCarrier1Code1:NA/,''));
    setText('mNrBler', 'UL: '+(d.nr.ul_mcs||'—').replace(/NRmcsUpCarrier1:/,'')+' | BLER: '+(d.nr.bler||'—'));
    setText('mLteBw', d.lte.dl_bw || '—');
    setText('mLteEarfcn', 'EARFCN: '+(d.earfcn_dl||'—'));
    setText('mLteMcs', (d.lte.dl_mcs||'—').replace(/mcsDownCarrier1Code0:/,'C0:').replace(/mcsDownCarrier1Code1:/,'C1:'));
    setText('mLteTm', 'TM: '+(d.lte.transmode||'—')+' | TAC: '+(d.tac||'—'));

    drawSpark('spNrSinr', hist.nrSinr, -10, 30, '#10b981');
    drawSpark('spLteSinr', hist.lteSinr, -18, 25, '#38bdf8');
    drawSpark('spBw', hist.bw, 0, 180, '#22d3ee');

    const nbrHtml = (d.nbr_lte||[]).length
      ? d.nbr_lte.map(n=>`<tr><td><b>${n.band}</b></td><td class="num">${n.earfcn}</td><td class="num">${n.pci}</td><td class="num">${n.rsrp}</td><td class="num">${n.rsrq}</td><td class="num">${n.rssi}</td></tr>`).join('')
      : '<tr><td colspan="6" style="color:var(--muted)">دکل همسایه‌ای گزارش نشده است.</td></tr>';
    setHtml('nbrBody', nbrHtml);
    setHtml('tipsList', (sc.tips||[]).map(t=>`<li style="margin-bottom:6px">${t}</li>`).join(''));
    setHtml('infoMini', `
      <div><b>Cell ID:</b> <span class="num">${d.cell_id||'-'}</span></div>
      <div><b>TAC:</b> <span class="num">${d.tac||'-'}</span></div>
      <div><b>DNS v4:</b> <span class="num">${(d.dns.ipv4||[]).join(', ')||'-'}</span></div>
      <div><b>قفل دکل:</b> ${d.celllock.status==='2'?'قفل‌شده':'آزاد'}</div>
    `);
  }else if(activeTab==='finder'){
    setTowerBars('fbars5g', bars5, barThemeFromScore(bars5, true));
    setTowerBars('fbars4g', bars4, barThemeFromScore(bars4, false));
    setText('fNrBadge', d.is_5g_active ? (bars5+'/5') : 'OFF');
    setCls('fNrBadge', 'ant-badge '+(d.is_5g_active?'nr':'off'));
    setText('fLteBadge', bars4+'/5');
    setText('fNrSinr', d.nr.sinr || '—'); setCls('fNrSinr', 'big-db '+colorForSinr(d.nr.sinr_num,true));
    setText('fNrRsrp', 'RSRP: '+(d.nr.rsrp||'—'));
    setText('fNrSinrPeak', 'Best SINR: '+(peaks.nrSinr!=null?peaks.nrSinr+' dB':'—'));
    setText('fLteSinr', d.lte.sinr || '—'); setCls('fLteSinr', 'big-db '+colorForSinr(d.lte.sinr_num,false));
    setText('fLteRsrp', 'RSRP: '+(d.lte.rsrp||'—'));
    setText('fLteSinrPeak', 'Best SINR: '+(peaks.lteSinr!=null?peaks.lteSinr+' dB':'—'));
    setText('fScore', sc.score); setCls('fScore', 'finder-big '+sc.color);
    setText('fScorePeak', 'Best: '+peaks.score);
    setText('fBwVal', (d.total_bw_mhz||0)+' MHz');
    setText('fCaTxt', (d.ca_count||0)+' Carriers Active');
    setText('fPciVal', (d.pci||'—')+' / '+(d.nr.pci||'—'));
    setText('fRankTxt', 'NR Rank: '+(d.nr.rank||'—'));
  }
}

function resetPeaks(){ peaks={score:null,nrSinr:null,lteSinr:null,nrRsrp:null}; toast('رکوردهای مکان‌یاب ریست شد.'); }
function renderSpots(){
  const tb = $('spotsBody');
  if(!spots.length){ tb.innerHTML='<tr><td colspan="7" style="color:var(--muted)">هنوز نقطه‌ای ثبت نشده است.</td></tr>'; return; }
  tb.innerHTML = spots.map(s=>`<tr><td><b>${s.name}</b></td><td><span class="score-mini"><span class="score-bar"><i style="width:${s.score}%"></i></span><b>${s.score}</b></span></td><td class="num">${s.band}</td><td class="num">${s.pci}</td><td class="num">${s.nrRsrp}</td><td class="num">${s.nrSinr}</td><td class="num">${s.lteSinr}</td></tr>`).join('');
}
function recordSpot(){
  if(!lastSnap) return;
  const name = $('spotName').value.trim() || ('نقطه #'+(spots.length+1));
  spots.push({name,score:lastSnap.score.score,band:lastSnap.band_str||'-',pci:(lastSnap.pci||'-')+' / '+(lastSnap.nr.pci||'-'),nrRsrp:lastSnap.nr.rsrp||'-',nrSinr:lastSnap.nr.sinr||'-',lteSinr:lastSnap.lte.sinr||'-'});
  spots.sort((a,b)=>b.score-a.score);
  try{ localStorage.setItem('h158_spots', JSON.stringify(spots)); }catch(e){}
  $('spotName').value=''; renderSpots(); toast('نقطه ثبت شد: '+name);
}
function clearSpots(){ spots=[]; try{ localStorage.removeItem('h158_spots'); }catch(e){} renderSpots(); toast('جدول نقاط پاک شد.'); }

// --- Optimizer ---
async function startOpt(){
  try{
    await api('/api/opt/start',{scan_type:$('optType').value,samples:parseInt($('optSamples').value,10),ping_host:$('optPingHost').value.trim()||'1.1.1.1',auto_apply:true});
    toast('بهینه‌سازی خودکار شروع شد!');
    clearInterval(optTimer); optTimer=setInterval(loadOptState,1800); loadOptState();
  }catch(e){ toast(e.message, true); }
}
async function stopOpt(){ try{ await api('/api/opt/stop',{}); toast('درخواست توقف ثبت شد.'); }catch(e){ toast(e.message, true); } }
async function loadOptState(){
  try{
    const s = await api('/api/opt/state');
    $('optStatus').textContent = s.status_text;
    $('optPct').textContent = s.progress_pct+'%';
    $('optBar').style.width = s.progress_pct+'%';
    $('optStartBtn').classList.toggle('hidden', s.running);
    $('optStopBtn').classList.toggle('hidden', !s.running);
    const logs = s.logs||[];
    if(logs.length !== lastLogCount){
      lastLogCount = logs.length;
      $('optLogs').textContent = logs.join('\n') || 'منتظر شروع اسکن...';
      $('optLogs').scrollTop = $('optLogs').scrollHeight;
    }
    optResults = s.results || []; optActiveRank = s.active_rank; renderOptTable();
    if(!s.running && optTimer){ clearInterval(optTimer); optTimer=null; }
  }catch(e){}
}
function renderOptTable(){
  const tb = $('optBody');
  if(!optResults.length){ tb.innerHTML='<tr><td colspan="11" style="color:var(--muted)">هنوز اسکنی انجام نشده است.</td></tr>'; return; }
  tb.innerHTML = optResults.map(r=>`
    <tr style="${optActiveRank===r.rank?'background:rgba(16,185,129,.11)':''}">
      <td><b>#${r.rank}</b></td>
      <td><span class="score-mini"><span class="score-bar"><i style="width:${r.score}%"></i></span><b style="color:var(--accent2)">${r.score}</b></span></td>
      <td class="num">${r.label}</td>
      <td class="num">${r.fiveg_ratio}</td>
      <td class="num">${r.avg_bw_mhz} MHz</td>
      <td class="num">${r.avg_nr_rsrp??'-'} / ${r.avg_nr_sinr??'-'}</td>
      <td class="num">${r.avg_lte_sinr??'-'}</td>
      <td class="num">${r.ping_avg_ms??'-'}ms / ${r.ping_jitter_ms??'-'}</td>
      <td class="num">${(r.lte_pcis||[]).join(',')} | ${(r.nr_pcis||[]).join(',')}</td>
      <td>${r.stability_note}</td>
      <td><button class="btn sm ${optActiveRank===r.rank?'success':'primary'}" onclick="applyRank(${r.rank})">${optActiveRank===r.rank?'فعال':'اعمال'}</button></td>
    </tr>`).join('');
}
async function applyRank(rank){
  try{ await api('/api/opt/apply',{rank}); optActiveRank=rank; renderOptTable(); toast('ترکیب #'+rank+' اعمال شد!'); }
  catch(e){ toast(e.message, true); }
}
async function stepRank(delta){
  if(!optResults.length) return;
  const nxt = Math.max(1, Math.min(optResults.length, (optActiveRank||1)+delta));
  await applyRank(nxt);
}
async function saveBaseline(){ try{ await api('/api/baseline/save',{}); toast('بکاپ تنظیمات فعلی ذخیره شد.'); }catch(e){ toast(e.message, true); } }
async function revertBaseline(){
  if(!confirm('تنظیمات حالت شبکه و قفل باند به بکاپ اولیه برگردانده شود؟')) return;
  try{ await api('/api/baseline/restore',{}); toast('بکاپ اولیه با موفقیت بازگردانی شد!'); loadLockState(); }catch(e){ toast(e.message, true); }
}

// --- Lock ---
function renderBandButtons(){
  const g = $('bandGrid'); g.innerHTML='';
  supportedBands.forEach(b=>{
    const btn=document.createElement('button');
    btn.className='band-btn'+(selectedBands.has(b)?' on':'');
    btn.innerHTML=`B${b} <span style="opacity:.6;font-size:.72rem;font-weight:600">${BAND_DESC[b]||''}</span>`;
    btn.onclick=()=>{ selectedBands.has(b)?selectedBands.delete(b):selectedBands.add(b); renderBandButtons(); };
    g.appendChild(btn);
  });
}
function selectPresetBands(arr){ selectedBands = new Set(arr.filter(b=>supportedBands.includes(b))); renderBandButtons(); }
async function loadLockState(){
  try{
    const j = await api('/api/lock/state');
    lockLoadedAt = Date.now();
    $('modeSelect').value = j.net_mode.mode_key;
    selectedBands = new Set(j.net_mode.lte_bands || []);
    renderBandButtons();
    const cl = j.celllock;
    $('clStatus').innerHTML = `<span class="pill ${cl.status==='2'?'g5':'ok'}">وضعیت: ${cl.status_label}</span><span class="pill">کلید: ${cl.enabled?'روشن':'خاموش'}</span>`;
    $('clBody').innerHTML = (cl.trust_list||[]).length
      ? cl.trust_list.map(x=>`<tr><td>${x.type_label}</td><td>B${x.band}</td><td class="num">${x.pci}</td><td class="num">${x.tac}</td><td class="num">${x.cid}</td><td><button class="btn sm danger" onclick="rmCell('${x.cid}')">حذف</button></td></tr>`).join('')
      : '<tr><td colspan="6" style="color:var(--muted)">لیست اعتماد خالی است (بدون قفل دکل).</td></tr>';
  }catch(e){ toast(e.message, true); }
}
async function applyBands(){
  if(!selectedBands.size){ toast('حداقل یک باند انتخاب کنید.', true); return; }
  try{ await api('/api/lock/bands',{mode_key:$('modeSelect').value, bands:Array.from(selectedBands)}); toast('حالت شبکه و باندها اعمال شد!'); setTimeout(refreshLive, 2500); }
  catch(e){ toast(e.message, true); }
}
async function lockCurrentLteCell(){
  if(!lastSnap || !lastSnap.pci || !lastSnap.cell_id || !lastSnap.tac || !lastSnap.band_num){ toast('اطلاعات کامل سلول فعلی دریافت نشده است.', true); return; }
  if(!confirm(`قفل دکل روی LTE B${lastSnap.band_num} / PCI ${lastSnap.pci} / TAC ${lastSnap.tac} / CID ${lastSnap.cell_id} فعال شود؟`)) return;
  try{ await api('/api/lock/cell/add',{type:'2',band:lastSnap.band_num,pci:parseInt(lastSnap.pci,10),tac:parseInt(lastSnap.tac,10),cid:parseInt(lastSnap.cell_id,10),activate:true}); toast('قفل دکل فعال شد!'); loadLockState(); }
  catch(e){ toast(e.message, true); }
}
async function addManualCell(){
  try{ await api('/api/lock/cell/add',{type:$('clType').value,band:parseInt($('clBand').value,10),pci:parseInt($('clPci').value,10),tac:parseInt($('clTac').value,10),cid:parseInt($('clCid').value,10),activate:true}); toast('سلول اضافه و قفل فعال شد!'); loadLockState(); }
  catch(e){ toast(e.message, true); }
}
async function rmCell(cid){ try{ await api('/api/lock/cell/remove',{cids:[cid]}); toast('سلول حذف شد.'); loadLockState(); }catch(e){ toast(e.message, true); } }
async function unlockAllCells(){ try{ await api('/api/lock/cell/unlock',{}); toast('قفل دکل باز شد.'); loadLockState(); }catch(e){ toast(e.message, true); } }

// --- Lab ---
async function loadLab(){
  try{
    const j = await api('/api/lab/state');
    labLoadedAt = Date.now();
    $('apnBody').innerHTML = (j.profiles.profiles||[]).map(p=>`<tr><td>${p.index}</td><td>${p.name}</td><td class="num">${p.apn||'(خالی)'}</td><td>${p.iptype==='2'?'v4+v6':p.iptype}</td><td>${p.is_active?'<span class="pill g5">فعال</span>':`<button class="btn sm" onclick="useApn('${p.index}')">فعال‌سازی</button>`}</td></tr>`).join('');
    const r2=(j.wifi.radios||[]).find(x=>x.index==='0'), r5=(j.wifi.radios||[]).find(x=>x.index==='5');
    if(r2){ $('wCh2').value=r2.channel; $('wBw2').value=r2.bandwidth; }
    if(r5){ $('wCh5').value=r5.channel; $('wBw5').value=r5.bandwidth; }
    $('wifiHosts').innerHTML = '<b>دستگاه‌های متصل:</b> '+((j.wifi.hosts||[]).map(h=>`<span class="num">${h.name} (${h.ip}, ${h.freq})</span>`).join(' • ')||'هیچ');
    cwmpEnabled = j.cwmp.enable==='1';
    $('cwmpBtn').textContent = 'CWMP (TR-069): '+(cwmpEnabled?'روشن':'خاموش');
  }catch(e){ toast(e.message, true); }
}
async function addApn(){ try{ await api('/api/lab/apn/add',{name:$('apnName').value.trim(),apn:$('apnVal').value.trim()}); toast('پروفایل APN ساخته و فعال شد!'); loadLab(); }catch(e){ toast(e.message, true); } }
async function useApn(idx){ try{ await api('/api/lab/apn/set',{index:idx}); toast('پروفایل فعال تغییر کرد.'); loadLab(); }catch(e){ toast(e.message, true); } }
async function saveWifi(){ try{ await api('/api/lab/wifi',{ch2:$('wCh2').value,bw2:$('wBw2').value,ch5:$('wCh5').value,bw5:$('wBw5').value}); toast('تنظیمات وای‌فای ذخیره شد!'); loadLab(); }catch(e){ toast(e.message, true); } }
async function toggleCwmp(){ try{ await api('/api/lab/cwmp',{enabled:!cwmpEnabled}); toast('وضعیت CWMP تغییر کرد.'); loadLab(); }catch(e){ toast(e.message, true); } }
async function runPing(){
  $('pingOut').textContent='در حال اجرای پینگ مستقیم از مودم...';
  try{
    const r = await api('/api/ping',{host:$('pingHost').value.trim()});
    $('pingOut').textContent = r.ok
      ? `Host: ${r.host} | OK: ${r.success} | Fail: ${r.fail}\nMin: ${r.min_ms} ms | Avg: ${r.avg_ms} ms | Max: ${r.max_ms} ms | Jitter: ${r.jitter_ms} ms`
      : `خطا: ${r.state||''} ${r.error||''}`;
  }catch(e){ $('pingOut').textContent='خطا: '+e.message; }
}
async function inspectApi(){
  const ep = $('apiSelect').value; $('apiOut').textContent='در حال خواندن '+ep+' ...';
  try{ const r = await api('/api/inspect?path='+encodeURIComponent(ep)); $('apiOut').textContent=r.body; }
  catch(e){ $('apiOut').textContent='خطا: '+e.message; }
}
function copyApiOut(){
  navigator.clipboard.writeText($('apiOut').textContent||'').then(()=>toast('پاسخ کپی شد!')).catch(()=>{});
}

$('passInput').addEventListener('keydown', e=>{ if(e.key==='Enter') doLogin(); });
</script>
</body>
</html>
"""
