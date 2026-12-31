"""Self-contained RTL Persian dark-mode Web Dashboard (zero external CDN dependencies)."""

HTML_PAGE = r"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>H158-381 Optimizer — بهینه‌ساز حرفه‌ای 5G CPE Pro 5</title>
<style>
:root{
  --bg:#0b1020;--panel:#121a30;--panel2:#182342;--border:#25335c;
  --text:#e9eefc;--muted:#94a3c7;--accent:#3b82f6;--accent2:#22d3ee;
  --good:#10b981;--ok:#38bdf8;--warn:#f59e0b;--bad:#ef4444;
  --radius:14px;--shadow:0 10px 30px rgba(0,0,0,.35);
}
*{box-sizing:border-box}
body{
  margin:0;background:radial-gradient(circle at 80% 0%,#162447 0%,var(--bg) 55%);
  color:var(--text);font-family:"Vazirmatn","Segoe UI",Tahoma,system-ui,sans-serif;
  min-height:100vh;line-height:1.55;
}
button,input,select{font-family:inherit;font-size:.95rem}
.container{max-width:1280px;margin:0 auto;padding:18px}
.topbar{
  display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;
  background:rgba(18,26,48,.92);border:1px solid var(--border);border-radius:var(--radius);
  padding:14px 20px;margin-bottom:16px;box-shadow:var(--shadow);backdrop-filter:blur(8px);
}
.brand{display:flex;align-items:center;gap:12px}
.brand-badge{
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  color:#041022;font-weight:900;padding:8px 12px;border-radius:10px;letter-spacing:.5px;
}
.brand h1{margin:0;font-size:1.15rem}
.brand small{color:var(--muted);display:block;font-size:.82rem}
.status-pills{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.pill{
  padding:5px 12px;border-radius:999px;font-size:.85rem;font-weight:700;
  background:var(--panel2);border:1px solid var(--border);color:var(--text);display:inline-flex;align-items:center;gap:6px;
}
.pill.g5{background:rgba(16,185,129,.18);border-color:rgba(16,185,129,.5);color:#6ee7b7}
.pill.g4{background:rgba(245,158,11,.15);border-color:rgba(245,158,11,.5);color:#fcd34d}
.pill.bad{background:rgba(239,68,68,.18);border-color:rgba(239,68,68,.5);color:#fca5a5}
.pill.ok{background:rgba(56,189,248,.16);border-color:rgba(56,189,248,.5);color:#7dd3fc}

.tabs{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}
.tab{
  background:var(--panel);border:1px solid var(--border);color:var(--muted);
  padding:10px 16px;border-radius:12px;cursor:pointer;font-weight:700;transition:.15s;
}
.tab:hover{color:var(--text);border-color:var(--accent)}
.tab.active{background:linear-gradient(135deg,#1d4ed8,#0284c7);color:#fff;border-color:transparent}

.card{
  background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);
  padding:18px;box-shadow:var(--shadow);margin-bottom:16px;
}
.card h2,.card h3{margin:0 0 12px;font-size:1.05rem;display:flex;align-items:center;justify-content:space-between;gap:8px}
.grid{display:grid;gap:14px}
.g2{grid-template-columns:repeat(2,minmax(0,1fr))}
.g3{grid-template-columns:repeat(3,minmax(0,1fr))}
.g4{grid-template-columns:repeat(4,minmax(0,1fr))}
@media(max-width:960px){.g4{grid-template-columns:repeat(2,minmax(0,1fr))}.g3{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){.g2,.g3,.g4{grid-template-columns:1fr}}

.metric{
  background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:12px 14px;
}
.metric .lbl{color:var(--muted);font-size:.8rem;margin-bottom:4px}
.metric .val{font-size:1.45rem;font-weight:800;direction:ltr;text-align:right}
.metric .sub{color:var(--muted);font-size:.78rem;direction:ltr;text-align:right;margin-top:2px}
.val.good{color:var(--good)}.val.ok{color:var(--ok)}.val.warn{color:var(--warn)}.val.bad{color:var(--bad)}

.btn{
  border:1px solid var(--border);background:var(--panel2);color:var(--text);
  padding:9px 15px;border-radius:10px;cursor:pointer;font-weight:700;transition:.15s;
}
.btn:hover{border-color:var(--accent);transform:translateY(-1px)}
.btn:disabled{opacity:.45;cursor:not-allowed;transform:none}
.btn.primary{background:linear-gradient(135deg,var(--accent),#0284c7);border-color:transparent;color:#fff}
.btn.success{background:linear-gradient(135deg,#059669,#10b981);border-color:transparent;color:#fff}
.btn.danger{background:linear-gradient(135deg,#b91c1c,#ef4444);border-color:transparent;color:#fff}
.btn.warn{background:linear-gradient(135deg,#b45309,#f59e0b);border-color:transparent;color:#111}
.btn.sm{padding:6px 11px;font-size:.84rem}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}

input,select{
  background:#0e1528;border:1px solid var(--border);color:var(--text);
  padding:9px 12px;border-radius:10px;outline:none;
}
input:focus,select:focus{border-color:var(--accent2)}
label{font-size:.86rem;color:var(--muted);display:block;margin-bottom:5px}

.alert{
  border-radius:12px;padding:12px 14px;margin-bottom:14px;font-weight:600;font-size:.92rem;
  border:1px solid;display:none;
}
.alert.show{display:block}
.alert.danger{background:rgba(239,68,68,.15);border-color:rgba(239,68,68,.55);color:#fecaca}
.alert.warn{background:rgba(245,158,11,.15);border-color:rgba(245,158,11,.55);color:#fde68a}
.alert.good{background:rgba(16,185,129,.15);border-color:rgba(16,185,129,.55);color:#a7f3d0}

table{width:100%;border-collapse:collapse;font-size:.88rem}
th,td{padding:9px 10px;border-bottom:1px solid var(--border);text-align:right;white-space:nowrap}
th{color:var(--muted);font-weight:700;background:#10172b}
tr:hover td{background:rgba(59,130,246,.07)}
.ltr{direction:ltr;display:inline-block}
.table-wrap{overflow-x:auto;border-radius:10px;border:1px solid var(--border)}

.band-grid{display:flex;flex-wrap:wrap;gap:8px}
.band-btn{
  padding:8px 13px;border-radius:10px;background:var(--panel2);border:1px solid var(--border);
  color:var(--muted);cursor:pointer;font-weight:700;direction:ltr;transition:.12s;
}
.band-btn.on{background:rgba(34,211,238,.18);border-color:var(--accent2);color:#e0f2fe}

.login-wrap{max-width:440px;margin:70px auto;padding:18px}
.hidden{display:none!important}

.gauge-box{
  display:flex;flex-direction:column;align-items:center;justify-content:center;
  padding:14px;background:var(--panel2);border:1px solid var(--border);border-radius:14px;
}
.big-score{font-size:4.2rem;font-weight:900;line-height:1;direction:ltr}
.finder-big{font-size:2.6rem;font-weight:900;direction:ltr;text-align:center}
.finder-card{
  background:var(--panel2);border:1px solid var(--border);border-radius:14px;padding:18px;text-align:center;
}
.finder-card .lbl{color:var(--muted);font-size:.9rem;margin-bottom:6px}
.finder-card .peak{font-size:.82rem;color:var(--accent2);margin-top:6px;direction:ltr}

.log-box{
  background:#070b16;border:1px solid var(--border);border-radius:10px;padding:12px;
  font-family:Consolas,monospace;font-size:.82rem;direction:ltr;text-align:left;
  max-height:240px;overflow-y:auto;white-space:pre-wrap;color:#b8c7eb;
}
.progress{height:10px;background:#0e1528;border-radius:999px;overflow:hidden;border:1px solid var(--border);margin:10px 0}
.progress>div{height:100%;background:linear-gradient(90deg,var(--accent),var(--accent2),var(--good));width:0%;transition:width .35s}
svg.spark{width:100%;height:70px;background:#0c1324;border:1px solid var(--border);border-radius:10px}
.toast{
  position:fixed;bottom:18px;left:18px;background:#111c36;border:1px solid var(--accent2);
  color:#fff;padding:11px 16px;border-radius:12px;box-shadow:var(--shadow);z-index:99;
  font-weight:700;display:none;max-width:420px;
}
.toast.show{display:block}
.toast.err{border-color:var(--bad);background:#2a121a}
.carrier-pill{
  display:inline-flex;align-items:center;gap:6px;padding:6px 11px;border-radius:10px;
  font-weight:800;font-size:.86rem;direction:ltr;border:1px solid var(--border);background:var(--panel2);
}
.carrier-pill.nr{background:rgba(16,185,129,.18);border-color:rgba(16,185,129,.55);color:#6ee7b7}
.carrier-pill.lte{background:rgba(59,130,246,.16);border-color:rgba(59,130,246,.45);color:#93c5fd}
</style>
</head>
<body>

<div id="toast" class="toast"></div>

<!-- LOGIN VIEW -->
<div id="loginView" class="login-wrap">
  <div class="card">
    <div class="brand" style="margin-bottom:18px">
      <div class="brand-badge">5G PRO</div>
      <div>
        <h1>بهینه‌ساز مودم H158-381</h1>
        <small>ابزار اختصاصی عیب‌یابی، مکان‌یابی، قفل باند و دکل</small>
      </div>
    </div>
    <div id="loginErr" class="alert danger"></div>
    <div style="margin-bottom:12px">
      <label>آدرس پنل مودم (پیش‌فرض با تشخیص خودکار)</label>
      <div class="row">
        <input id="hostInput" style="flex:1;direction:ltr" value="https://192.168.70.1" placeholder="https://192.168.70.1"/>
        <button class="btn" onclick="autoDetect()">تشخیص</button>
      </div>
    </div>
    <div style="margin-bottom:12px">
      <label>نام کاربری پنل مودم</label>
      <input id="userInput" style="width:100%;direction:ltr" value="Admin"/>
    </div>
    <div style="margin-bottom:16px">
      <label>رمز عبور پنل مودم (فقط در حافظه‌ی موقت همین نشست)</label>
      <input id="passInput" type="password" style="width:100%;direction:ltr" placeholder="Password"/>
    </div>
    <button id="loginBtn" class="btn primary" style="width:100%;padding:12px" onclick="doLogin()">ورود به مودم</button>
    <p style="font-size:.78rem;color:var(--muted);margin:12px 0 0">هیچ رمزی روی دیسک ذخیره نمی‌شود و این برنامه کاملاً محلی روی <span class="ltr">127.0.0.1</span> اجرا می‌شود.</p>
  </div>
</div>

<!-- MAIN APP -->
<div id="appView" class="container hidden">
  <div class="topbar">
    <div class="brand">
      <div class="brand-badge">5G</div>
      <div>
        <h1 id="devTitle">H158-381 — 5G CPE Pro 5</h1>
        <small id="devSub">در حال دریافت اطلاعات...</small>
      </div>
    </div>
    <div class="status-pills">
      <span id="pillNet" class="pill g4">...</span>
      <span id="pillBw" class="pill ok ltr">0 MHz</span>
      <span id="pillLock" class="pill">قفل دکل: -</span>
      <button class="btn sm" onclick="wake5G()">بیدار کردن 5G (پینگ)</button>
      <button class="btn sm" onclick="doLogout()">خروج</button>
    </div>
  </div>

  <div class="tabs">
    <button class="tab active" data-tab="dash" onclick="showTab('dash')">داشبورد زنده</button>
    <button class="tab" data-tab="finder" onclick="showTab('finder')">مکان‌یاب زنده (بهترین نقطه)</button>
    <button class="tab" data-tab="opt" onclick="showTab('opt')">بهینه‌ساز خودکار</button>
    <button class="tab" data-tab="lock" onclick="showTab('lock')">قفل باند و دکل</button>
    <button class="tab" data-tab="lab" onclick="showTab('lab')">تنظیمات و بازرس API</button>
  </div>

  <div id="globalAlert" class="alert"></div>

  <!-- TAB 1: DASHBOARD -->
  <section id="tab-dash">
    <div class="grid g3">
      <div class="gauge-box">
        <div style="color:var(--muted);font-size:.86rem">امتیاز کیفیت سیگنال لحظه‌ای</div>
        <div id="dashScore" class="big-score">--</div>
        <div id="dashGrade" style="font-weight:800;margin-top:4px">--</div>
        <div id="dashRrc" style="font-size:.8rem;color:var(--muted);margin-top:6px">RRC: -</div>
      </div>
      <div class="card" style="margin:0;grid-column:span 2">
        <h3>
          <span>باندها و تجمیع فرکانس فعال (CA)</span>
          <span id="dashOp" class="pill">-</span>
        </h3>
        <div id="carrierPills" class="row" style="margin-bottom:14px"></div>
        <div class="grid g4">
          <div class="metric"><div class="lbl">NR RSRP (قدرت 5G)</div><div id="mNrRsrp" class="val">-</div></div>
          <div class="metric"><div class="lbl">NR SINR (کیفیت 5G)</div><div id="mNrSinr" class="val">-</div></div>
          <div class="metric"><div class="lbl">NR RSRQ / Rank</div><div id="mNrRsrq" class="val">-</div><div id="mNrMeta" class="sub">-</div></div>
          <div class="metric"><div class="lbl">NR PCI / BW</div><div id="mNrPci" class="val">-</div><div id="mNrBw" class="sub">-</div></div>
          <div class="metric"><div class="lbl">LTE RSRP (قدرت 4G)</div><div id="mLteRsrp" class="val">-</div></div>
          <div class="metric"><div class="lbl">LTE SINR (کیفیت 4G)</div><div id="mLteSinr" class="val">-</div></div>
          <div class="metric"><div class="lbl">LTE RSRQ / CQI</div><div id="mLteRsrq" class="val">-</div><div id="mLteCqi" class="sub">-</div></div>
          <div class="metric"><div class="lbl">دکل (eNB / PCI / TAC)</div><div id="mPci" class="val">-</div><div id="mEnb" class="sub">-</div></div>
        </div>
      </div>
    </div>

    <div class="card" style="margin-top:16px">
      <h3>نمودار زنده (۶۰ ثانیه اخیر)</h3>
      <div class="grid g3">
        <div><label>NR SINR (dB)</label><svg id="spNrSinr" class="spark" viewBox="0 0 300 70"></svg></div>
        <div><label>LTE SINR (dB)</label><svg id="spLteSinr" class="spark" viewBox="0 0 300 70"></svg></div>
        <div><label>پهنای باند کل (MHz)</label><svg id="spBw" class="spark" viewBox="0 0 300 70"></svg></div>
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
        <h3>پیشنهاد هوشمند این لحظه + وضعیت مودم</h3>
        <ul id="tipsList" style="margin:0;padding-right:20px;font-size:.9rem"></ul>
        <hr style="border-color:var(--border);margin:14px 0"/>
        <div id="infoMini" class="grid g2" style="font-size:.86rem"></div>
      </div>
    </div>
  </section>

  <!-- TAB 2: POSITION FINDER -->
  <section id="tab-finder" class="hidden">
    <div class="card">
      <h2>
        <span>مکان‌یاب زنده مودم (برای پیدا کردن بهترین نقطه کنار پنجره)</span>
        <span class="row">
          <button class="btn sm" id="beepBtn" onclick="toggleBeep()">صدای راهنما: خاموش</button>
          <button class="btn sm primary" onclick="recordSpot()">ثبت این نقطه</button>
          <button class="btn sm" onclick="resetPeaks()">ریست رکوردها</button>
        </span>
      </h2>
      <p style="color:var(--muted);margin-top:0;font-size:.9rem">
        مودم را آهسته بچرخانید یا نزدیک پنجره جابه‌جا کنید و ۲–۳ ثانیه صبر کنید. <b>هدف اصلی:</b> بالا بردن <span class="ltr">NR SINR</span> به بالای <span class="ltr">+10 dB</span> و <span class="ltr">LTE SINR</span> به بالای <span class="ltr">+5 dB</span>!
      </p>
      <div class="grid g4">
        <div class="finder-card">
          <div class="lbl">امتیاز کل (۰ تا ۱۰۰)</div>
          <div id="fScore" class="finder-big">--</div>
          <div id="fScorePeak" class="peak">Best: --</div>
        </div>
        <div class="finder-card">
          <div class="lbl">NR SINR (مهم‌ترین عدد 5G!)</div>
          <div id="fNrSinr" class="finder-big">--</div>
          <div id="fNrSinrPeak" class="peak">Best: --</div>
        </div>
        <div class="finder-card">
          <div class="lbl">LTE SINR (کیفیت لنگر 4G)</div>
          <div id="fLteSinr" class="finder-big">--</div>
          <div id="fLteSinrPeak" class="peak">Best: --</div>
        </div>
        <div class="finder-card">
          <div class="lbl">NR RSRP / پهنای باند</div>
          <div id="fNrRsrp" class="finder-big">--</div>
          <div id="fBw" class="peak">BW: --</div>
        </div>
      </div>
      <div class="row" style="margin-top:14px">
        <button class="btn success" onclick="keepAliveLoopToggle()" id="keepAliveBtn">بیدار نگه داشتن 5G حین مکان‌یابی: خاموش</button>
        <input id="spotName" placeholder="نام نقطه (مثلاً: پنجره شمالی، زاویه ۴۵ درجه)" style="flex:1;min-width:220px"/>
      </div>
    </div>
    <div class="card">
      <h3>نقاط ثبت‌شده (مرتب‌شده از بهترین به ضعیف‌ترین)</h3>
      <div class="table-wrap">
        <table>
          <thead><tr><th>نام نقطه</th><th>امتیاز</th><th>باند فعال</th><th>PCI / NR PCI</th><th>NR RSRP</th><th>NR SINR</th><th>LTE SINR</th></tr></thead>
          <tbody id="spotsBody"><tr><td colspan="7" style="color:var(--muted)">هنوز نقطه‌ای ثبت نشده است.</td></tr></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 3: AUTO OPTIMIZER -->
  <section id="tab-opt" class="hidden">
    <div class="card">
      <h2>
        <span>بهینه‌ساز خودکار (مشابه zlt-modem-optimizer، مخصوص H158-381)</span>
        <span class="row">
          <button class="btn sm" onclick="saveBaseline()">ذخیره بکاپ الان</button>
          <button class="btn sm warn" onclick="revertBaseline()">بازگردانی بکاپ اولیه</button>
        </span>
      </h2>
      <div class="grid g4" style="margin-bottom:12px">
        <div>
          <label>نوع اسکن</label>
          <select id="optType" style="width:100%">
            <option value="5g_stability">ضدپرش 5G (توصیه‌شده — ~۱.۵ دقیقه)</option>
            <option value="quick">سریع (۷ ترکیب اصلی — ~۱.۵ دقیقه)</option>
            <option value="full">کامل (همه باندهای FDD/TDD/4G — ~۴ دقیقه)</option>
          </select>
        </div>
        <div>
          <label>تعداد نمونه زنده برای هر ترکیب</label>
          <select id="optSamples" style="width:100%">
            <option value="3">۳ نمونه (سریع)</option>
            <option value="4" selected>۴ نمونه (متعادل)</option>
            <option value="6">۶ نمونه (دقیق / ضدپرش)</option>
          </select>
        </div>
        <div>
          <label>سرور پینگ برای تست واقعی</label>
          <input id="optPingHost" value="1.1.1.1" style="width:100%;direction:ltr"/>
        </div>
        <div style="display:flex;align-items:flex-end;gap:8px">
          <button id="optStartBtn" class="btn primary" style="flex:1" onclick="startOpt()">شروع بهینه‌سازی</button>
          <button id="optStopBtn" class="btn danger hidden" onclick="stopOpt()">توقف</button>
        </div>
      </div>
      <div class="row" style="justify-content:space-between;font-size:.88rem;color:var(--muted)">
        <span id="optStatus">آماده</span>
        <span id="optPct" class="ltr">0%</span>
      </div>
      <div class="progress"><div id="optBar"></div></div>
      <div id="optLogs" class="log-box">منتظر شروع اسکن...</div>
    </div>

    <div class="card">
      <h3>
        <span>جدول رتبه‌بندی ترکیب‌ها (با جابه‌جایی سریع)</span>
        <span class="row">
          <button class="btn sm" onclick="stepRank(-1)">قبلی</button>
          <button class="btn sm" onclick="stepRank(1)">بعدی</button>
        </span>
      </h3>
      <div class="table-wrap">
        <table>
          <thead><tr><th>رتبه</th><th>امتیاز</th><th>ترکیب</th><th>5G</th><th>پهنای باند</th><th>NR RSRP / SINR</th><th>LTE SINR</th><th>پینگ / جیتر</th><th>PCIها</th><th>وضعیت</th><th>اعمال</th></tr></thead>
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
        <div style="display:flex;align-items:flex-end;gap:8px">
          <button class="btn primary" onclick="applyBands()">اعمال حالت و باندها</button>
          <button class="btn sm" onclick="selectPresetBands([7])">فقط B7</button>
          <button class="btn sm" onclick="selectPresetBands([3,7])">B3+B7</button>
          <button class="btn sm" onclick="selectPresetBands([1,3,7])">B1+B3+B7</button>
          <button class="btn sm" onclick="selectPresetBands([1,3,7,40])">همه مهم‌ها</button>
        </div>
      </div>
      <label>باندهای مجاز LTE (روی هر باند کلیک کنید)</label>
      <div id="bandGrid" class="band-grid"></div>
    </div>

    <div class="card">
      <h2>
        <span>قفل دکل (Cell Lock — لیست اعتماد)</span>
        <span class="row">
          <button class="btn sm success" onclick="lockCurrentLteCell()">قفل روی دکل فعلی LTE</button>
          <button class="btn sm danger" onclick="unlockAllCells()">باز کردن قفل دکل</button>
        </span>
      </h2>
      <div id="clStatus" class="row" style="margin-bottom:12px"></div>
      <div class="grid g4" style="margin-bottom:12px">
        <div><label>نوع</label><select id="clType" style="width:100%"><option value="2">LTE (4G)</option><option value="3">NR (5G)</option></select></div>
        <div><label>باند (مثلاً 7)</label><input id="clBand" type="number" style="width:100%;direction:ltr" placeholder="7"/></div>
        <div><label>PCI (مثلاً 233)</label><input id="clPci" type="number" style="width:100%;direction:ltr" placeholder="233"/></div>
        <div><label>TAC (مثلاً 47211)</label><input id="clTac" type="number" style="width:100%;direction:ltr" placeholder="47211"/></div>
      </div>
      <div class="row" style="margin-bottom:14px">
        <div style="flex:1"><label>Cell ID (عددی)</label><input id="clCid" type="number" style="width:100%;direction:ltr" placeholder="23335169"/></div>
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

  <!-- TAB 5: LAB & API INSPECTOR -->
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
          <div><label>کانال 2.4GHz (استاندارد: 1 / 6 / 11)</label><select id="wCh2" style="width:100%"><option>1</option><option>6</option><option>11</option><option>0</option></select></div>
          <div><label>پهنای باند 2.4GHz</label><select id="wBw2" style="width:100%"><option value="20">20 MHz</option><option value="40">40 MHz</option></select></div>
          <div><label>کانال 5GHz (غیر-DFS: 36-48)</label><select id="wCh5" style="width:100%"><option value="36">36 (فوری / غیر-DFS)</option><option value="40">40 (فوری / غیر-DFS)</option><option value="44">44 (فوری / غیر-DFS)</option><option value="48">48 (فوری / غیر-DFS)</option><option value="52">52 (DFS)</option><option value="100">100 (DFS)</option></select></div>
          <div><label>پهنای باند 5GHz</label><select id="wBw5" style="width:100%"><option value="80">80 MHz</option><option value="40">40 MHz</option><option value="160">160 MHz</option></select></div>
        </div>
        <div class="row" style="justify-content:space-between">
          <button class="btn primary" onclick="saveWifi()">ذخیره تنظیمات وای‌فای</button>
          <button class="btn sm" id="cwmpBtn" onclick="toggleCwmp()">CWMP: -</button>
        </div>
        <div id="wifiHosts" style="margin-top:12px;font-size:.84rem;color:var(--muted)"></div>
      </div>
    </div>

    <div class="card">
      <h3>تست پینگ مستقیم از خود مودم</h3>
      <div class="row" style="margin-bottom:10px">
        <input id="pingHost" value="1.1.1.1" style="direction:ltr;min-width:190px"/>
        <button class="btn primary" onclick="runPing()">اجرای پینگ</button>
        <button class="btn sm" onclick="document.getElementById('pingHost').value='1.1.1.1';runPing()">Cloudflare</button>
        <button class="btn sm" onclick="document.getElementById('pingHost').value='178.22.122.100';runPing()">Shecan</button>
        <button class="btn sm" onclick="document.getElementById('pingHost').value='8.8.8.8';runPing()">Google</button>
        <button class="btn sm" onclick="document.getElementById('pingHost').value='2606:4700:4700::1111';runPing()">IPv6 CF</button>
      </div>
      <div id="pingOut" class="log-box" style="max-height:110px">برای شروع تست پینگ دکمه را بزنید...</div>
    </div>

    <div class="card">
      <h3>بازرس زنده API مودم (Read-Only Inspector)</h3>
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
let lastSnap = null, supportedBands = [], selectedBands = new Set(), activeTab = 'dash';
let hist = {nrSinr:[], lteSinr:[], bw:[]};
let peaks = {score:null, nrSinr:null, lteSinr:null, nrRsrp:null};
let spots = [];
let beepOn = false, audioCtx = null;
let cwmpEnabled = false;
let optResults = [], optActiveRank = null;

const BAND_DESC = {1:'2100',3:'1800',5:'850',7:'2600',8:'900',18:'850',19:'850',20:'800',26:'850',28:'700',32:'1500',34:'2000',38:'2600T',39:'1900T',40:'2300T',41:'2500T',42:'3500T',43:'3700T'};

function toast(msg, err=false){
  const t=$('toast'); t.textContent=msg; t.className='toast show'+(err?' err':'');
  clearTimeout(t._tm); t._tm=setTimeout(()=>t.className='toast',3500);
}

async function api(path, body=null){
  const opt = body ? {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)} : {};
  const r = await fetch(path, opt);
  const j = await r.json();
  if(!r.ok || j.error) throw new Error(j.error || ('HTTP '+r.status));
  return j;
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
    $('devTitle').textContent = (res.device_name||'H158-381')+' — '+(res.spread_name||'5G CPE Pro 5');
    $('devSub').textContent = 'فریمور: '+(res.info.SoftwareVersion||'-')+' | اپراتور: '+(res.info.operator_name||'-')+' | IP: '+(res.info.WanIPAddress||'-');
    $('loginView').classList.add('hidden');
    $('appView').classList.remove('hidden');
    await initAfterLogin();
  }catch(e){
    $('loginErr').textContent = e.message;
    $('loginErr').className='alert danger show';
  }finally{ $('loginBtn').disabled=false; }
}

async function doLogout(){
  clearInterval(liveTimer); clearInterval(optTimer); clearInterval(keepAliveTimer);
  try{ await api('/api/logout',{}); }catch(e){}
  $('appView').classList.add('hidden');
  $('loginView').classList.remove('hidden');
}

async function initAfterLogin(){
  try{
    const meta = await api('/api/meta');
    supportedBands = meta.supported_bands || [1,3,7,8,40,41,42];
    const sel = $('apiSelect'); sel.innerHTML='';
    (meta.endpoints||[]).forEach(ep=>{ const o=document.createElement('option'); o.value=ep; o.textContent=ep; sel.appendChild(o); });
    renderBandButtons();
    await Promise.all([refreshLive(), loadLockState(), loadOptState(), loadLab()]);
  }catch(e){ toast(e.message, true); }
  clearInterval(liveTimer);
  liveTimer = setInterval(refreshLive, 2500);
}

function showTab(name){
  activeTab = name;
  document.querySelectorAll('.tab').forEach(b=>b.classList.toggle('active', b.dataset.tab===name));
  ['dash','finder','opt','lock','lab'].forEach(t=>$('tab-'+t).classList.toggle('hidden', t!==name));
  if(name==='lock') loadLockState();
  if(name==='lab') loadLab();
  if(name==='opt') loadOptState();
}

function colorForSinr(v, isNr){
  if(v==null) return '';
  if(isNr) return v>=12?'good':(v>=5?'ok':(v>=0?'warn':'bad'));
  return v>=10?'good':(v>=3?'ok':(v>=-5?'warn':'bad'));
}
function colorForRsrp(v){
  if(v==null) return '';
  return v>=-85?'good':(v>=-95?'ok':(v>=-105?'warn':'bad'));
}

function drawSpark(elId, data, minV, maxV, stroke){
  const el = $(elId); if(!el) return;
  if(!data.length){ el.innerHTML=''; return; }
  const w=300, h=70, pad=6;
  const rng = Math.max(1, maxV - minV);
  const pts = data.map((v,i)=>{
    const x = data.length===1 ? w/2 : pad + (i/(data.length-1))*(w-2*pad);
    const y = h - pad - ((Math.max(minV,Math.min(maxV,v))-minV)/rng)*(h-2*pad);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');
  el.innerHTML = `<polyline fill="none" stroke="${stroke}" stroke-width="2.5" stroke-linejoin="round" points="${pts}"/>`;
}

function playBeep(score){
  if(!beepOn) return;
  try{
    if(!audioCtx) audioCtx = new (window.AudioContext||window.webkitAudioContext)();
    const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
    osc.frequency.value = 260 + score*6.5;
    g.gain.value = 0.04;
    osc.connect(g); g.connect(audioCtx.destination);
    osc.start(); osc.stop(audioCtx.currentTime+0.09);
  }catch(e){}
}

function toggleBeep(){
  beepOn = !beepOn;
  $('beepBtn').textContent = 'صدای راهنما: ' + (beepOn?'روشن':'خاموش');
}

function keepAliveLoopToggle(){
  if(keepAliveTimer){
    clearInterval(keepAliveTimer); keepAliveTimer=null;
    $('keepAliveBtn').textContent='بیدار نگه داشتن 5G حین مکان‌یابی: خاموش';
  }else{
    wake5G();
    keepAliveTimer = setInterval(()=>api('/api/wake',{}).catch(()=>{}), 4000);
    $('keepAliveBtn').textContent='بیدار نگه داشتن 5G حین مکان‌یابی: روشن';
  }
}

async function wake5G(){
  try{ await api('/api/wake',{}); toast('پینگ ارسال شد؛ RRC برای فعال‌سازی 5G بیدار شد.'); setTimeout(refreshLive, 1500); }
  catch(e){ toast(e.message, true); }
}

async function refreshLive(){
  try{
    const d = await api('/api/live');
    lastSnap = d;
    const sc = d.score;

    // Pills
    const pn = $('pillNet');
    if(d.is_5g_active){ pn.textContent='5G NSA ('+d.signal_icon_nr+'/5)'; pn.className='pill g5'; }
    else { pn.textContent=(d.conn_status==='901'?'4G / بیکار':'قطع')+' ('+d.signal_icon+'/5)'; pn.className='pill '+(d.conn_status==='901'?'g4':'bad'); }
    $('pillBw').textContent = (d.total_bw_mhz||0)+' MHz';
    $('pillLock').textContent = 'قفل دکل: ' + (d.celllock.status==='2'?'قفل':(d.celllock.enabled?'آماده':'باز'));

    // Alert
    const ga = $('globalAlert');
    if(d.interference_alert){
      ga.textContent = '⚠️ '+d.interference_alert.message;
      ga.className = 'alert show '+d.interference_alert.level;
    }else{
      ga.className = 'alert';
    }

    // Dashboard
    $('dashScore').textContent = sc.score;
    $('dashScore').className = 'big-score '+sc.color;
    $('dashGrade').textContent = sc.grade;
    $('dashRrc').textContent = 'RRC: '+(d.rrc_status==='1'?'متصل/فعال (Connected)':'بیکار (Idle)');
    $('dashOp').textContent = d.operator || d.plmn || '-';

    const cp = $('carrierPills');
    cp.innerHTML = (d.carriers||[]).map(c=>`<span class="carrier-pill ${c.is_nr?'nr':'lte'}">${c.band} ${c.bw} ${c.earfcn?'@'+c.earfcn:''}</span>`).join('') || '<span style="color:var(--muted)">بدون داده</span>';

    $('mNrRsrp').textContent = d.nr.rsrp || '-'; $('mNrRsrp').className='val '+colorForRsrp(d.nr.rsrp_num);
    $('mNrSinr').textContent = d.nr.sinr || '-'; $('mNrSinr').className='val '+colorForSinr(d.nr.sinr_num,true);
    $('mNrRsrq').textContent = d.nr.rsrq || '-'; $('mNrMeta').textContent='Rank: '+(d.nr.rank||'-')+' | CQI: '+(d.nr.cqi||'-');
    $('mNrPci').textContent = d.nr.pci || '-'; $('mNrBw').textContent=(d.nr.dl_bw||'-')+' | MCS: '+(d.nr.dl_mcs||'-').replace(/NRmcsDownCarrier1Code0:/,'');

    $('mLteRsrp').textContent = d.lte.rsrp || '-'; $('mLteRsrp').className='val '+colorForRsrp(d.lte.rsrp_num);
    $('mLteSinr').textContent = d.lte.sinr || '-'; $('mLteSinr').className='val '+colorForSinr(d.lte.sinr_num,false);
    $('mLteRsrq').textContent = d.lte.rsrq || '-'; $('mLteCqi').textContent='CQI: '+(d.lte.cqi0||'-')+(d.lte.cqi1?'/'+d.lte.cqi1:'');
    $('mPci').textContent = d.pci || '-'; $('mEnb').textContent='eNB: '+(d.enb_id||'-')+' | TAC: '+(d.tac||'-');

    // Sparklines
    if(d.nr.sinr_num!=null){ hist.nrSinr.push(d.nr.sinr_num); if(hist.nrSinr.length>24) hist.nrSinr.shift(); }
    if(d.lte.sinr_num!=null){ hist.lteSinr.push(d.lte.sinr_num); if(hist.lteSinr.length>24) hist.lteSinr.shift(); }
    hist.bw.push(d.total_bw_mhz||0); if(hist.bw.length>24) hist.bw.shift();
    drawSpark('spNrSinr', hist.nrSinr, -10, 30, '#10b981');
    drawSpark('spLteSinr', hist.lteSinr, -18, 25, '#3b82f6');
    drawSpark('spBw', hist.bw, 0, 180, '#22d3ee');

    // Neighbors
    const nb = $('nbrBody');
    nb.innerHTML = (d.nbr_lte||[]).length ? d.nbr_lte.map(n=>`<tr><td>${n.band}</td><td class="ltr">${n.earfcn}</td><td class="ltr">${n.pci}</td><td class="ltr">${n.rsrp}</td><td class="ltr">${n.rsrq}</td><td class="ltr">${n.rssi}</td></tr>`).join('')
      : '<tr><td colspan="6" style="color:var(--muted)">دکل همسایه‌ای گزارش نشده است.</td></tr>';

    // Tips & mini info
    $('tipsList').innerHTML = (sc.tips||[]).map(t=>`<li style="margin-bottom:6px">${t}</li>`).join('');
    $('infoMini').innerHTML = `
      <div><b>Cell ID:</b> <span class="ltr">${d.cell_id||'-'}</span></div>
      <div><b>EARFCN:</b> <span class="ltr">${d.earfcn_dl||'-'}</span></div>
      <div><b>DNS v4:</b> <span class="ltr">${(d.dns.ipv4||[]).join(', ')||'-'}</span></div>
      <div><b>حجم کل:</b> <span class="ltr">↓${d.traffic.dl_total_mb}MB ↑${d.traffic.ul_total_mb}MB</span></div>
    `;

    // Position Finder
    if(peaks.score===null || sc.score>peaks.score) peaks.score = sc.score;
    if(d.nr.sinr_num!=null && (peaks.nrSinr===null || d.nr.sinr_num>peaks.nrSinr)) peaks.nrSinr = d.nr.sinr_num;
    if(d.lte.sinr_num!=null && (peaks.lteSinr===null || d.lte.sinr_num>peaks.lteSinr)) peaks.lteSinr = d.lte.sinr_num;
    if(d.nr.rsrp_num!=null && (peaks.nrRsrp===null || d.nr.rsrp_num>peaks.nrRsrp)) peaks.nrRsrp = d.nr.rsrp_num;

    $('fScore').textContent = sc.score; $('fScore').className='finder-big '+sc.color;
    $('fScorePeak').textContent = 'Best: '+peaks.score;
    $('fNrSinr').textContent = d.nr.sinr || 'N/A'; $('fNrSinr').className='finder-big '+colorForSinr(d.nr.sinr_num,true);
    $('fNrSinrPeak').textContent = 'Best: '+(peaks.nrSinr!=null?peaks.nrSinr+'dB':'-');
    $('fLteSinr').textContent = d.lte.sinr || 'N/A'; $('fLteSinr').className='finder-big '+colorForSinr(d.lte.sinr_num,false);
    $('fLteSinrPeak').textContent = 'Best: '+(peaks.lteSinr!=null?peaks.lteSinr+'dB':'-');
    $('fNrRsrp').textContent = d.nr.rsrp || d.lte.rsrp || '-'; $('fNrRsrp').className='finder-big '+colorForRsrp(d.nr.rsrp_num||d.lte.rsrp_num);
    $('fBw').textContent = 'BW: '+(d.total_bw_mhz||0)+' MHz | Best NR: '+(peaks.nrRsrp!=null?peaks.nrRsrp+'dBm':'-');

    if(activeTab==='finder') playBeep(sc.score);
  }catch(e){ console.warn(e); }
}

function resetPeaks(){ peaks={score:null,nrSinr:null,lteSinr:null,nrRsrp:null}; toast('رکوردهای مکان‌یاب ریست شد.'); }

function recordSpot(){
  if(!lastSnap) return;
  const name = $('spotName').value.trim() || ('نقطه #'+(spots.length+1));
  spots.push({
    name, score:lastSnap.score.score, band:lastSnap.band_str||'-',
    pci:(lastSnap.pci||'-')+' / '+(lastSnap.nr.pci||'-'),
    nrRsrp:lastSnap.nr.rsrp||'-', nrSinr:lastSnap.nr.sinr||'-', lteSinr:lastSnap.lte.sinr||'-'
  });
  spots.sort((a,b)=>b.score-a.score);
  $('spotName').value='';
  $('spotsBody').innerHTML = spots.map(s=>`<tr><td>${s.name}</td><td><b>${s.score}</b></td><td class="ltr">${s.band}</td><td class="ltr">${s.pci}</td><td class="ltr">${s.nrRsrp}</td><td class="ltr">${s.nrSinr}</td><td class="ltr">${s.lteSinr}</td></tr>`).join('');
  toast('نقطه ثبت شد: '+name);
}

// --- Optimizer ---
async function startOpt(){
  try{
    await api('/api/opt/start',{
      scan_type:$('optType').value,
      samples:parseInt($('optSamples').value,10),
      ping_host:$('optPingHost').value.trim()||'1.1.1.1',
      auto_apply:true
    });
    toast('بهینه‌سازی خودکار شروع شد!');
    clearInterval(optTimer); optTimer=setInterval(loadOptState,1800);
    loadOptState();
  }catch(e){ toast(e.message, true); }
}
async function stopOpt(){
  try{ await api('/api/opt/stop',{}); toast('درخواست توقف ثبت شد.'); }catch(e){ toast(e.message, true); }
}
async function loadOptState(){
  try{
    const s = await api('/api/opt/state');
    $('optStatus').textContent = s.status_text;
    $('optPct').textContent = s.progress_pct+'%';
    $('optBar').style.width = s.progress_pct+'%';
    $('optStartBtn').classList.toggle('hidden', s.running);
    $('optStopBtn').classList.toggle('hidden', !s.running);
    $('optLogs').textContent = (s.logs||[]).join('\n') || 'منتظر شروع اسکن...';
    $('optLogs').scrollTop = $('optLogs').scrollHeight;
    optResults = s.results || [];
    optActiveRank = s.active_rank;
    renderOptTable();
    if(!s.running && optTimer){ clearInterval(optTimer); optTimer=null; }
  }catch(e){}
}
function renderOptTable(){
  const tb = $('optBody');
  if(!optResults.length){ tb.innerHTML='<tr><td colspan="11" style="color:var(--muted)">هنوز اسکنی انجام نشده است.</td></tr>'; return; }
  tb.innerHTML = optResults.map(r=>`
    <tr style="${optActiveRank===r.rank?'background:rgba(16,185,129,.12)':''}">
      <td><b>#${r.rank}</b></td>
      <td><b style="color:var(--accent2)">${r.score}</b></td>
      <td class="ltr">${r.label}</td>
      <td class="ltr">${r.fiveg_ratio}</td>
      <td class="ltr">${r.avg_bw_mhz} MHz</td>
      <td class="ltr">${r.avg_nr_rsrp??'-'} / ${r.avg_nr_sinr??'-'}</td>
      <td class="ltr">${r.avg_lte_sinr??'-'}</td>
      <td class="ltr">${r.ping_avg_ms??'-'}ms / ${r.ping_jitter_ms??'-'}</td>
      <td class="ltr">${(r.lte_pcis||[]).join(',')} | ${(r.nr_pcis||[]).join(',')}</td>
      <td>${r.stability_note}</td>
      <td><button class="btn sm ${optActiveRank===r.rank?'success':'primary'}" onclick="applyRank(${r.rank})">${optActiveRank===r.rank?'فعال':'اعمال'}</button></td>
    </tr>
  `).join('');
}
async function applyRank(rank){
  try{ await api('/api/opt/apply',{rank}); optActiveRank=rank; renderOptTable(); toast('ترکیب #'+rank+' اعمال شد!'); }
  catch(e){ toast(e.message, true); }
}
async function stepRank(delta){
  if(!optResults.length) return;
  const cur = optActiveRank || 1;
  const nxt = Math.max(1, Math.min(optResults.length, cur + delta));
  await applyRank(nxt);
}
async function saveBaseline(){
  try{ await api('/api/baseline/save',{}); toast('بکاپ تنظیمات فعلی ذخیره شد.'); }catch(e){ toast(e.message, true); }
}
async function revertBaseline(){
  if(!confirm('تنظیمات حالت شبکه و قفل باند به بکاپ اولیه برگردانده شود؟')) return;
  try{ await api('/api/baseline/restore',{}); toast('بکاپ اولیه با موفقیت بازگردانی شد!'); loadLockState(); }catch(e){ toast(e.message, true); }
}

// --- Band & Cell Lock ---
function renderBandButtons(){
  const g = $('bandGrid'); g.innerHTML='';
  supportedBands.forEach(b=>{
    const btn=document.createElement('button');
    btn.className='band-btn'+(selectedBands.has(b)?' on':'');
    btn.innerHTML=`B${b} <span style="opacity:.65;font-size:.75rem">${BAND_DESC[b]||''}</span>`;
    btn.onclick=()=>{ selectedBands.has(b)?selectedBands.delete(b):selectedBands.add(b); renderBandButtons(); };
    g.appendChild(btn);
  });
}
function selectPresetBands(arr){
  selectedBands = new Set(arr.filter(b=>supportedBands.includes(b)));
  renderBandButtons();
}
async function loadLockState(){
  try{
    const j = await api('/api/lock/state');
    $('modeSelect').value = j.net_mode.mode_key;
    selectedBands = new Set(j.net_mode.lte_bands || []);
    renderBandButtons();
    const cl = j.celllock;
    $('clStatus').innerHTML = `<span class="pill ${cl.status==='2'?'g5':'ok'}">وضعیت: ${cl.status_label}</span><span class="pill">کلید: ${cl.enabled?'روشن':'خاموش'}</span>`;
    $('clBody').innerHTML = (cl.trust_list||[]).length ? cl.trust_list.map(x=>`
      <tr><td>${x.type_label}</td><td>B${x.band}</td><td class="ltr">${x.pci}</td><td class="ltr">${x.tac}</td><td class="ltr">${x.cid}</td>
      <td><button class="btn sm danger" onclick="rmCell('${x.cid}')">حذف</button></td></tr>`).join('')
      : '<tr><td colspan="6" style="color:var(--muted)">لیست اعتماد خالی است (بدون قفل دکل).</td></tr>';
  }catch(e){ toast(e.message, true); }
}
async function applyBands(){
  if(!selectedBands.size){ toast('حداقل یک باند انتخاب کنید.', true); return; }
  try{
    await api('/api/lock/bands',{mode_key:$('modeSelect').value, bands:Array.from(selectedBands)});
    toast('حالت شبکه و باندها با موفقیت اعمال شد!');
    setTimeout(refreshLive, 2500);
  }catch(e){ toast(e.message, true); }
}
async function lockCurrentLteCell(){
  if(!lastSnap || !lastSnap.pci || !lastSnap.cell_id || !lastSnap.tac || !lastSnap.band_num){
    toast('اطلاعات کامل سلول فعلی دریافت نشده است.', true); return;
  }
  if(!confirm(`قفل دکل روی LTE B${lastSnap.band_num} / PCI ${lastSnap.pci} / TAC ${lastSnap.tac} / CID ${lastSnap.cell_id} فعال شود؟`)) return;
  try{
    await api('/api/lock/cell/add',{type:'2',band:lastSnap.band_num,pci:parseInt(lastSnap.pci,10),tac:parseInt(lastSnap.tac,10),cid:parseInt(lastSnap.cell_id,10),activate:true});
    toast('قفل دکل روی سلول فعلی فعال شد!');
    loadLockState();
  }catch(e){ toast(e.message, true); }
}
async function addManualCell(){
  try{
    await api('/api/lock/cell/add',{
      type:$('clType').value,
      band:parseInt($('clBand').value,10),
      pci:parseInt($('clPci').value,10),
      tac:parseInt($('clTac').value,10),
      cid:parseInt($('clCid').value,10),
      activate:true
    });
    toast('سلول اضافه و قفل فعال شد!');
    loadLockState();
  }catch(e){ toast(e.message, true); }
}
async function rmCell(cid){
  try{ await api('/api/lock/cell/remove',{cids:[cid]}); toast('سلول حذف شد.'); loadLockState(); }catch(e){ toast(e.message, true); }
}
async function unlockAllCells(){
  try{ await api('/api/lock/cell/unlock',{}); toast('قفل دکل به‌طور کامل باز شد.'); loadLockState(); }catch(e){ toast(e.message, true); }
}

// --- Lab & Inspector ---
async function loadLab(){
  try{
    const j = await api('/api/lab/state');
    $('apnBody').innerHTML = (j.profiles.profiles||[]).map(p=>`<tr><td>${p.index}</td><td>${p.name}</td><td class="ltr">${p.apn||'(خالی)'}</td><td>${p.iptype==='2'?'v4+v6':p.iptype}</td><td>${p.is_active?'<span class="pill g5">فعال</span>':`<button class="btn sm" onclick="useApn('${p.index}')">فعال‌سازی</button>`}</td></tr>`).join('');
    const r2 = (j.wifi.radios||[]).find(x=>x.index==='0');
    const r5 = (j.wifi.radios||[]).find(x=>x.index==='5');
    if(r2){ $('wCh2').value=r2.channel; $('wBw2').value=r2.bandwidth; }
    if(r5){ $('wCh5').value=r5.channel; $('wBw5').value=r5.bandwidth; }
    $('wifiHosts').innerHTML = '<b>دستگاه‌های متصل:</b> ' + ((j.wifi.hosts||[]).map(h=>`<span class="ltr">${h.name} (${h.ip}, ${h.freq})</span>`).join(' • ') || 'هیچ');
    cwmpEnabled = j.cwmp.enable === '1';
    $('cwmpBtn').textContent = 'CWMP (TR-069): ' + (cwmpEnabled?'روشن':'خاموش');
  }catch(e){ toast(e.message, true); }
}
async function addApn(){
  try{ await api('/api/lab/apn/add',{name:$('apnName').value.trim(), apn:$('apnVal').value.trim()}); toast('پروفایل APN ساخته و فعال شد!'); loadLab(); }catch(e){ toast(e.message, true); }
}
async function useApn(idx){
  try{ await api('/api/lab/apn/set',{index:idx}); toast('پروفایل فعال تغییر کرد.'); loadLab(); }catch(e){ toast(e.message, true); }
}
async function saveWifi(){
  try{
    await api('/api/lab/wifi',{ch2:$('wCh2').value, bw2:$('wBw2').value, ch5:$('wCh5').value, bw5:$('wBw5').value});
    toast('تنظیمات وای‌فای ذخیره شد!'); loadLab();
  }catch(e){ toast(e.message, true); }
}
async function toggleCwmp(){
  try{ await api('/api/lab/cwmp',{enabled:!cwmpEnabled}); toast('وضعیت CWMP تغییر کرد.'); loadLab(); }catch(e){ toast(e.message, true); }
}
async function runPing(){
  $('pingOut').textContent = 'در حال اجرای پینگ مستقیم از مودم...';
  try{
    const r = await api('/api/ping',{host:$('pingHost').value.trim()});
    $('pingOut').textContent = r.ok
      ? `Host: ${r.host} | OK: ${r.success} | Fail: ${r.fail}\nMin: ${r.min_ms} ms | Avg: ${r.avg_ms} ms | Max: ${r.max_ms} ms | Jitter: ${r.jitter_ms} ms`
      : `خطا: ${r.state||''} ${r.error||''}`;
  }catch(e){ $('pingOut').textContent = 'خطا: '+e.message; }
}
async function inspectApi(){
  const ep = $('apiSelect').value;
  $('apiOut').textContent = 'در حال خواندن '+ep+' ...';
  try{
    const r = await api('/api/inspect?path='+encodeURIComponent(ep));
    $('apiOut').textContent = r.body;
  }catch(e){ $('apiOut').textContent = 'خطا: '+e.message; }
}

$('passInput').addEventListener('keydown', e=>{ if(e.key==='Enter') doLogin(); });
</script>
</body>
</html>
"""
