# -*- coding: utf-8 -*-
"""
Mustajab — pendamping amalan harian.
Jalankan: streamlit run app.py
"""
import hashlib
import math
import secrets
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
import streamlit as st
import streamlit.components.v1 as components

from content import (ADAB_DOA, BULAN, DOA, FAVORIT, HARI, HIJRI_BULAN,
                     KATEGORI_DOA, KOTA, PERIODE, QARI, ZIKIR)

APP_DIR = Path(__file__).parent
EQURAN = "https://equran.id/api/v2"
PER_HALAMAN = 20
DOA_BY_ID = {d["id"]: d for d in DOA}
ZIKIR_BY_ID = {z["id"]: z for z in ZIKIR}

st.set_page_config(
    page_title="Mustajab · Amalan Harian",
    page_icon="🕌",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Tampilan
# ---------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Amiri:wght@400;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stMarkdown, .stButton button, input, label, p, span, div {
    font-family: 'Plus Jakarta Sans', sans-serif;
}
#MainMenu, footer, header[data-testid="stHeader"] {visibility: hidden; height: 0;}
.block-container {padding-top: 1rem; padding-bottom: 4rem; max-width: 560px;}
[data-testid="stAppViewContainer"] {
    background: linear-gradient(180deg, #ecfdf5 0%, #f8fafc 40%, #f8fafc 100%);
}

/* Header */
.app-top {display:flex; align-items:center; justify-content:space-between; margin-bottom:.4rem;}
.brand {display:flex; align-items:center; gap:.55rem;}
.brand .logo {width:42px; height:42px; border-radius:14px; display:grid; place-items:center;
    background:linear-gradient(135deg,#059669,#0d9488); color:white; font-size:1.35rem;
    box-shadow:0 6px 16px rgba(5,150,105,.35);}
.brand .name {font-weight:800; font-size:1.15rem; color:#064e3b; line-height:1.1;}
.brand .sub {font-size:.75rem; color:#64748b;}
.greet {font-size:.82rem; color:#475569; margin: .1rem 0 .7rem;}

/* Hero */
.hero {border-radius:24px; padding:1.25rem 1.2rem 1.1rem; color:white; position:relative;
    overflow:hidden; box-shadow:0 12px 30px rgba(15,23,42,.18); margin-bottom:.9rem;}
.hero::after {content:""; position:absolute; right:-40px; top:-40px; width:170px; height:170px;
    border-radius:50%; background:rgba(255,255,255,.10);}
.hero.night {background:linear-gradient(135deg,#0f172a 0%,#312e81 60%,#4c1d95 100%);}
.hero.dawn  {background:linear-gradient(135deg,#7c2d12 0%,#ea580c 55%,#f59e0b 100%);}
.hero.day   {background:linear-gradient(135deg,#065f46 0%,#059669 55%,#0ea5e9 100%);}
.hero.dusk  {background:linear-gradient(135deg,#4c1d95 0%,#be185d 55%,#ea580c 100%);}
.hero .clock {font-size:2.6rem; font-weight:800; letter-spacing:-1px; line-height:1;}
.hero .date {font-size:.82rem; opacity:.9; margin-top:.25rem;}
.hero .badge {display:inline-block; font-size:.66rem; font-weight:700; letter-spacing:1.2px;
    background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.3);
    padding:.25rem .6rem; border-radius:999px; margin-top:.9rem;}
.hero .pname {font-size:1.35rem; font-weight:800; margin-top:.45rem;}
.hero .pdesc {font-size:.85rem; opacity:.92; margin-top:.3rem; line-height:1.45;}

/* Banner */
.banner {border-radius:16px; padding:.8rem 1rem; margin-bottom:.6rem; font-size:.88rem;
    line-height:1.45; border:1px solid;}
.banner b {display:block; font-size:.92rem; margin-bottom:.15rem;}
.banner.gold {background:#fffbeb; border-color:#fcd34d; color:#78350f;}
.banner.green {background:#ecfdf5; border-color:#6ee7b7; color:#064e3b;}
.banner.blue {background:#eff6ff; border-color:#93c5fd; color:#1e3a8a;}
.banner.red {background:#fef2f2; border-color:#fca5a5; color:#7f1d1d;}

/* Section */
.sec {font-weight:800; color:#0f172a; font-size:1rem; margin:1.1rem 0 .5rem; display:flex; gap:.4rem; align-items:center;}
.list-card {background:white; border-radius:18px; padding:.4rem 1rem; box-shadow:0 2px 10px rgba(15,23,42,.06);
    border:1px solid #e2e8f0;}
.list-card .item {display:flex; gap:.7rem; padding:.65rem 0; border-bottom:1px dashed #e2e8f0; font-size:.9rem; color:#1e293b;}
.list-card .item:last-child {border-bottom:none;}
.list-card .num {flex:0 0 26px; height:26px; border-radius:8px; background:#d1fae5; color:#047857;
    font-weight:800; font-size:.8rem; display:grid; place-items:center;}

/* Doa card */
.dcard {background:white; border-radius:20px; padding:1rem 1.05rem; margin-bottom:.8rem;
    border:1px solid #e2e8f0; box-shadow:0 2px 12px rgba(15,23,42,.05);}
.dcard .title {font-weight:800; color:#064e3b; font-size:.98rem;}
.dcard .chips {margin:.35rem 0 .2rem;}
.chip {display:inline-block; font-size:.68rem; font-weight:700; padding:.18rem .55rem; border-radius:999px;
    background:#f1f5f9; color:#475569; margin:0 .25rem .25rem 0;}
.chip.g {background:#d1fae5; color:#047857;}
.chip.a {background:#fef3c7; color:#92400e;}
.arab {font-family:'Amiri', 'Traditional Arabic', serif; direction:rtl; text-align:right;
    font-size:1.75rem; line-height:2.35; color:#0f172a; margin:.5rem 0 .3rem;
    padding:.6rem .8rem; background:linear-gradient(180deg,#f0fdf4,#ffffff); border-radius:14px;}
.latin {font-style:italic; color:#047857; font-size:.92rem; line-height:1.55; margin:.3rem 0;}
.arti {color:#334155; font-size:.9rem; line-height:1.55;}
.meta {font-size:.8rem; color:#475569; margin-top:.55rem; padding-top:.55rem; border-top:1px solid #f1f5f9; line-height:1.5;}
.meta b {color:#0f172a;}
.manfaat {background:#fffbeb; border-left:4px solid #f59e0b; border-radius:10px; padding:.55rem .7rem;
    font-size:.84rem; color:#78350f; margin-top:.55rem; line-height:1.5;}
.kaitan {background:#eff6ff; border-left:4px solid #3b82f6; border-radius:10px; padding:.55rem .7rem;
    font-size:.84rem; color:#1e3a8a; margin-top:.45rem; line-height:1.5;}

/* Jadwal */
.jgrid {display:grid; grid-template-columns:repeat(3,1fr); gap:.5rem;}
.jbox {background:white; border:1px solid #e2e8f0; border-radius:16px; padding:.7rem .5rem; text-align:center;}
.jbox .n {font-size:.75rem; color:#64748b; font-weight:600;}
.jbox .t {font-size:1.2rem; font-weight:800; color:#0f172a;}
.jbox.now {background:linear-gradient(135deg,#059669,#0d9488); border-color:#059669;}
.jbox.now .n, .jbox.now .t {color:white;}
.row {display:flex; justify-content:space-between; padding:.6rem 0; border-bottom:1px dashed #e2e8f0; font-size:.88rem;}
.row:last-child {border-bottom:none;}
.row .k {color:#334155;} .row .v {font-weight:700; color:#0f172a; text-align:right;}

/* Adab */
.step {display:flex; gap:.7rem; padding:.55rem 0;}
.step .n {flex:0 0 28px; height:28px; border-radius:50%; background:#059669; color:white; font-weight:800;
    display:grid; place-items:center; font-size:.85rem;}
.step .t {font-weight:700; font-size:.9rem; color:#0f172a;}
.step .d {font-size:.82rem; color:#475569;}

/* Tasbih */
.counter {text-align:center; background:white; border-radius:24px; padding:1.1rem; border:1px solid #e2e8f0;}
.counter .c {font-size:3.6rem; font-weight:800; color:#047857; line-height:1;}
.counter .tg {font-size:.8rem; color:#64748b;}
.bar {height:8px; background:#e2e8f0; border-radius:99px; overflow:hidden; margin:.7rem 0 .2rem;}
.bar > div {height:100%; background:linear-gradient(90deg,#10b981,#0d9488);}

/* Login */
.login-hero {text-align:center; padding:2.2rem 1rem 1rem;}
.login-hero .logo {width:78px; height:78px; margin:0 auto; border-radius:24px; display:grid; place-items:center;
    font-size:2.4rem; background:linear-gradient(135deg,#059669,#0d9488); box-shadow:0 14px 30px rgba(5,150,105,.35);}
.login-hero h1 {font-size:1.9rem; font-weight:800; color:#064e3b; margin:.9rem 0 .1rem; padding:0;}
.login-hero p {color:#64748b; font-size:.9rem; margin:0;}
.login-hero .ar {font-family:'Amiri',serif; font-size:1.5rem; color:#047857; margin-top:.6rem; direction:rtl;}
.foot {text-align:center; font-size:.75rem; color:#94a3b8; margin-top:1.4rem;}

/* Widgets */
.stButton > button, .stFormSubmitButton > button {border-radius:14px; font-weight:700; padding:.55rem 1rem;}
.stFormSubmitButton > button {background:linear-gradient(135deg,#059669,#0d9488); color:white; border:none; width:100%;}
div[data-testid="stTabs"] button p {font-weight:700; font-size:.85rem;}
div[data-testid="stTabs"] [role="tablist"] {gap:.2rem; overflow-x:auto;}
div[data-testid="stExpander"] {background:white; border-radius:16px; border:1px solid #e2e8f0;}
div[data-testid="stExpander"] details summary p {font-weight:700;}
.st-key-plus button p {font-size:1.7rem !important; font-weight:800;}
.st-key-plus button {height:90px; font-size:1.6rem !important; border-radius:24px !important;
    background:linear-gradient(135deg,#059669,#0d9488) !important; color:white !important; border:none !important;}

.st-key-hdr [data-testid="stHorizontalBlock"] {flex-wrap:nowrap !important; gap:.5rem;}
.st-key-hdr [data-testid="stColumn"] {min-width:0 !important; width:auto !important;}
.st-key-hdr [data-testid="stColumn"]:last-child {flex:0 0 auto !important;}
.st-key-hdr button {padding:.35rem .8rem; min-height:0; font-size:.8rem; border-radius:999px;}
.st-key-tasbih_btns [data-testid="stHorizontalBlock"] {flex-wrap:nowrap !important;}
.st-key-tasbih_btns [data-testid="stColumn"] {min-width:0 !important;}

/* Catatan doa */
.catatan {background:#fef2f2; border-left:4px solid #f87171; border-radius:10px; padding:.55rem .7rem;
    font-size:.82rem; color:#7f1d1d; margin-top:.55rem; line-height:1.5;}

/* Navigasi */
.st-key-nav [data-testid="stButtonGroup"] {width:100%;}
.st-key-nav [data-testid="stButtonGroup"] > div {display:flex; width:100%; flex-wrap:wrap; gap:.35rem;}
.st-key-nav button {flex:1 1 30%; padding:.45rem .4rem; border-radius:12px !important; border:1px solid #d1fae5 !important; background:white;}
.st-key-nav button[kind="segmented_controlActive"], .st-key-nav button[aria-checked="true"] {background:#059669 !important; border-color:#059669 !important;}
.st-key-nav button[kind="segmented_controlActive"] p, .st-key-nav button[aria-checked="true"] p {color:white !important;}
.st-key-nav button p {font-size:.85rem; font-weight:700;}

/* Qur'an */
.shead {border-radius:22px; padding:1.1rem; color:white; text-align:center; margin:.4rem 0 .7rem;
    background:linear-gradient(135deg,#064e3b 0%,#047857 55%,#0d9488 100%); box-shadow:0 10px 24px rgba(6,78,59,.25);}
.shead .ar {font-family:'Amiri Quran','Amiri',serif; font-size:2.1rem; line-height:1.6;}
.shead .lt {font-weight:800; font-size:1.25rem;}
.shead .mt {font-size:.8rem; opacity:.9; margin-top:.15rem;}
.bism {font-family:'Amiri Quran','Amiri',serif; text-align:center; font-size:1.7rem; color:#064e3b; margin:.4rem 0 .8rem;}
.ayat {background:white; border:1px solid #e2e8f0; border-radius:18px; padding:.8rem .95rem; margin-bottom:.65rem;}
.ayat .top {display:flex; justify-content:space-between; align-items:center; gap:.5rem;}
.ayat .no {min-width:34px; height:34px; border-radius:11px; background:#d1fae5; color:#047857; font-weight:800;
    display:grid; place-items:center; font-size:.85rem;}
.ayat audio {height:32px; max-width:72%;}
.qtext {font-family:'Amiri Quran','Amiri',serif; direction:rtl; text-align:right; color:#0f172a; line-height:2.3; margin:.5rem 0 .3rem;}
.endno {display:inline-grid; place-items:center; min-width:1.6em; height:1.6em; padding:0 .2em; border:2px solid #10b981;
    border-radius:50%; font-family:'Amiri',serif; font-size:.55em; color:#047857; vertical-align:middle; margin-right:.2em;}
.ayat .lat {font-style:italic; color:#047857; font-size:.88rem; line-height:1.5; margin-top:.2rem;}
.ayat .idn {color:#334155; font-size:.88rem; line-height:1.55; margin-top:.3rem;}
.st-key-qr_nav [data-testid="stHorizontalBlock"] {flex-wrap:nowrap !important;}
.st-key-qr_nav [data-testid="stColumn"] {min-width:0 !important;}

@media (max-width: 480px) {
    .hero .clock {font-size:2.3rem;}
    .arab {font-size:1.55rem; line-height:2.2;}
    .jbox .t {font-size:1.05rem;}
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Akun (hardcode). Password disimpan sebagai hash, bukan teks asli,
# karena repo ini public. Buat hash baru dengan: python buat_hash.py
# ---------------------------------------------------------------------------
USERS = {
    "dwi": {
        "name": "Dwi",
        "salt": "b34770d98d829e15",
        "hash": "f8efff99179be16677f44e2d25a3e1878aa8e81b15738c343b5c70b5261d92cf",
        "kota": "Jambi",
    },
    # Tambah akun lain di sini, formatnya sama.
}


def hash_pw(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000).hex()


def check_login(username: str, password: str) -> dict | None:
    key = username.strip().lower()
    u = USERS.get(key)
    if u and secrets.compare_digest(u["hash"], hash_pw(password, u["salt"])):
        return {"username": key, **u}
    return None


# ---------------------------------------------------------------------------
# Jadwal shalat
# ---------------------------------------------------------------------------
PRAYERS = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]
NAMA_SHALAT = {"Fajr": "Subuh", "Sunrise": "Terbit", "Dhuhr": "Zuhur",
               "Asr": "Ashar", "Maghrib": "Maghrib", "Isha": "Isya"}


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def _aladhan_cached(d: date, lat: float, lng: float) -> dict:
    """Ambil jadwal dari Aladhan, metode 20 = Kemenag RI. Error tidak di-cache."""
    url = f"https://api.aladhan.com/v1/timings/{d.strftime('%d-%m-%Y')}"
    r = requests.get(url, params={"latitude": lat, "longitude": lng, "method": 20}, timeout=5)
    r.raise_for_status()
    data = r.json()["data"]
    timings = {k: data["timings"][k][:5] for k in PRAYERS}
    h = data["date"]["hijri"]
    hijri = {"day": int(h["day"]), "month": int(h["month"]["number"]), "year": int(h["year"])}
    return {"timings": timings, "hijri": hijri}


def fetch_aladhan(d: date, lat: float, lng: float) -> dict | None:
    if st.session_state.get("api_down"):
        return None
    try:
        return _aladhan_cached(d, lat, lng)
    except Exception:
        st.session_state.api_down = True  # jangan coba ulang di sesi ini
        return None


def _calc_offline(d: date, lat: float, lng: float, tz_hours: float) -> dict:
    """Perhitungan astronomis cadangan (sudut Kemenag: Subuh 20°, Isya 18°, Ashar Syafi'i)."""
    def jd(y, m, day):
        if m <= 2:
            y -= 1
            m += 12
        a = y // 100
        b = 2 - a + a // 4
        return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + day + b - 1524.5

    dsin = lambda x: math.sin(math.radians(x))
    dcos = lambda x: math.cos(math.radians(x))
    j = jd(d.year, d.month, d.day) - lng / (15 * 24)
    D = j - 2451545.0
    g = (357.529 + 0.98560028 * D) % 360
    q = (280.459 + 0.98564736 * D) % 360
    L = (q + 1.915 * dsin(g) + 0.020 * dsin(2 * g)) % 360
    e = 23.439 - 0.00000036 * D
    ra = math.degrees(math.atan2(dcos(e) * dsin(L), dcos(L))) / 15 % 24
    decl = math.degrees(math.asin(dsin(e) * dsin(L)))
    eqt = q / 15 - ra
    eqt = (eqt + 12) % 24 - 12
    noon = 12 + tz_hours - lng / 15 - eqt

    def t_angle(angle):
        v = (-dsin(angle) - dsin(lat) * dsin(decl)) / (dcos(lat) * dcos(decl))
        return math.degrees(math.acos(max(-1, min(1, v)))) / 15

    asr_alt = -math.degrees(math.atan(1 / (1 + math.tan(math.radians(abs(lat - decl))))))  # sebagai depresi
    ih = 2 / 60  # ihtiyath 2 menit
    hours = {
        "Fajr": noon - t_angle(20) + ih,
        "Sunrise": noon - t_angle(0.833) - ih,
        "Dhuhr": noon + ih,
        "Asr": noon + t_angle(asr_alt) + ih,
        "Maghrib": noon + t_angle(0.833) + ih,
        "Isha": noon + t_angle(18) + ih,
    }
    out = {}
    for k, h in hours.items():
        total = int(round(h * 60))
        out[k] = f"{(total // 60) % 24:02d}:{total % 60:02d}"
    return {"timings": out, "hijri": None}


def get_day_times(d: date, kota: str) -> dict:
    lat, lng, tzname = KOTA[kota]
    tz = ZoneInfo(tzname)
    res = fetch_aladhan(d, lat, lng)
    source = "Aladhan · metode Kemenag RI"
    if res is None:
        offset = datetime(d.year, d.month, d.day, 12, tzinfo=tz).utcoffset().total_seconds() / 3600
        res = _calc_offline(d, lat, lng, offset)
        source = "Perhitungan offline (Kemenag)"
    times = {}
    for k, v in res["timings"].items():
        hh, mm = map(int, v.split(":"))
        times[k] = datetime(d.year, d.month, d.day, hh, mm, tzinfo=tz)
    return {"times": times, "hijri": res["hijri"], "source": source}


def build_schedule(now: datetime, kota: str) -> dict:
    today = now.date()
    T = get_day_times(today, kota)
    Y = get_day_times(today - timedelta(days=1), kota)
    N = get_day_times(today + timedelta(days=1), kota)
    t, y, n = T["times"], Y["times"], N["times"]

    def last_third(maghrib, fajr):
        return fajr - (fajr - maghrib) / 3

    lt_now = last_third(y["Maghrib"], t["Fajr"])       # malam yang berakhir pagi ini
    lt_next = last_third(t["Maghrib"], n["Fajr"])      # malam nanti
    dhuha_start = t["Sunrise"] + timedelta(minutes=15)
    dhuha_end = t["Dhuhr"] - timedelta(minutes=10)
    dhuha_best = t["Sunrise"] + (t["Dhuhr"] - t["Sunrise"]) / 4
    return {
        "t": t, "y": y, "n": n, "hijri": T["hijri"], "source": T["source"],
        "lt_now": lt_now, "lt_next": lt_next,
        "dhuha_start": dhuha_start, "dhuha_end": dhuha_end, "dhuha_best": dhuha_best,
    }


def current_period(now: datetime, s: dict) -> str:
    t = s["t"]
    if now < t["Fajr"]:
        return "sepertiga" if now >= s["lt_now"] else "malam"
    if now < t["Sunrise"]:
        return "subuh"
    if now < s["dhuha_start"]:
        return "syuruq"
    if now < s["dhuha_end"]:
        return "dhuha"
    if now < t["Dhuhr"]:
        return "istiwa"
    if now < t["Asr"]:
        return "zuhur"
    if now < t["Maghrib"]:
        return "ashar"
    if now < t["Isha"]:
        return "maghrib"
    return "sepertiga" if now >= s["lt_next"] else "malam"


def upcoming_events(now: datetime, s: dict) -> list[tuple[datetime, str, str]]:
    t, n = s["t"], s["n"]
    ev = []
    for day_times in (t, n):
        for k in ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]:
            ev.append((day_times[k], f"Azan {NAMA_SHALAT[k]}", "Doa antara azan dan iqamah"))
    ev.append((s["lt_now"], "Sepertiga Malam Terakhir", "Waktu paling mustajab"))
    ev.append((s["lt_next"], "Sepertiga Malam Terakhir", "Waktu paling mustajab"))
    ev.append((s["dhuha_start"], "Waktu Dhuha", "Shalat Dhuha dan sedekah pagi"))
    if now.weekday() == 4:
        ev.append((t["Asr"], "Saat Ijabah Jumat", "Ashar sampai Maghrib hari Jumat"))
    ev = sorted([e for e in ev if e[0] > now], key=lambda e: e[0])
    # buang duplikat waktu (Ashar Jumat menimpa azan Ashar)
    seen, out = set(), []
    for e in sorted(ev, key=lambda e: (e[0], 0 if "Jumat" in e[1] else 1)):
        if e[0] not in seen:
            seen.add(e[0])
            out.append(e)
    return out


def azan_window(now: datetime, s: dict) -> str | None:
    for k in ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]:
        if s["t"][k] <= now < s["t"][k] + timedelta(minutes=15):
            return NAMA_SHALAT[k]
    return None


def make_banners(now: datetime, s: dict) -> list[tuple[str, str, str]]:
    b = []
    wd = now.weekday()  # 0=Senin
    t = s["t"]
    after_maghrib = now >= t["Maghrib"]

    win = azan_window(now, s)
    if win:
        b.append(("green", f"🕌 Antara azan dan iqamah {win}",
                  "Doa di waktu ini tidak ditolak (HR. Abu Dawud dan Tirmidzi). Sampaikan hajatmu sekarang."))

    if wd == 4:
        if now >= t["Asr"]:
            b.append(("gold", "✨ Saat ijabah hari Jumat",
                      "Banyak ulama menguatkan saat mustajab Jumat ada setelah Ashar sampai Maghrib. Perbanyak doa sekarang."))
        else:
            b.append(("gold", "🕌 Hari Jumat",
                      "Baca Al-Kahfi, perbanyak shalawat, dan siapkan doa terbaik untuk Ashar sampai Maghrib nanti."))
    if wd == 3 and after_maghrib:
        b.append(("gold", "🌙 Malam Jumat", "Perbanyak shalawat dan baca Surat Al-Kahfi."))
    if wd in (0, 3) and not after_maghrib:
        hari = "Senin" if wd == 0 else "Kamis"
        b.append(("blue", f"🍽️ Hari {hari}: puasa sunnah",
                  "Amal diperlihatkan kepada Allah tiap Senin dan Kamis (HR. Tirmidzi). Jika berpuasa, doa saat berbuka mustajab."))
    if (wd == 6 or wd == 2) and after_maghrib:
        hari = "Senin" if wd == 6 else "Kamis"
        b.append(("blue", f"⏰ Besok {hari}", "Niatkan puasa sunnah dan pasang alarm sahur."))

    h = s.get("hijri")
    if h:
        if h["day"] in (13, 14, 15) and h["month"] != 9:
            b.append(("blue", "🌕 Ayyamul Bidh", f"Hari ini {h['day']} {HIJRI_BULAN[h['month'] - 1]}: sunnah puasa tanggal 13, 14, 15 Hijriah."))
        if h["month"] == 9:
            b.append(("gold", "🌙 Bulan Ramadhan", "Perbanyak doa, terutama saat sahur, berbuka, dan 10 malam terakhir."))
        if h["month"] == 12 and h["day"] <= 9:
            b.append(("gold", "🕋 10 hari pertama Dzulhijjah", "Hari-hari terbaik untuk beramal. Tanggal 9 adalah hari Arafah."))
    return b


# ---------------------------------------------------------------------------
# Komponen UI
# ---------------------------------------------------------------------------
def fmt(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def tgl_indo(dt: datetime) -> str:
    return f"{HARI[dt.weekday()]}, {dt.day} {BULAN[dt.month - 1]} {dt.year}"


def doa_card(d: dict) -> str:
    chips = "".join(f'<span class="chip g">{k}</span>' for k in d.get("kategori", []))
    return f"""
    <div class="dcard">
      <div class="title">{d['judul']}</div>
      <div class="chips">{chips}</div>
      <div class="arab">{d['arab']}</div>
      <div class="latin">{d['latin']}</div>
      <div class="arti">"{d['arti']}"</div>
      <div class="meta">📖 <b>Dalil:</b> {d['dalil']}<br>🕰️ <b>Waktu:</b> {d['waktu']}</div>
      {f'<div class="catatan">⚠️ <b>Catatan:</b> {d["catatan"]}</div>' if d.get("catatan") else ""}
    </div>"""


def zikir_card(z: dict) -> str:
    return f"""
    <div class="dcard">
      <div class="title">{z['judul']}</div>
      <div class="chips"><span class="chip a">🔁 {z['bilangan']}</span><span class="chip">🕰️ {z['waktu']}</span></div>
      <div class="arab">{z['arab']}</div>
      <div class="latin">{z['latin']}</div>
      <div class="arti">"{z['arti']}"</div>
      <div class="manfaat">⭐ <b>Keutamaan:</b> {z['manfaat']}</div>
      <div class="kaitan">🤲 <b>Kaitan dengan doa:</b> {z['kaitan']}</div>
    </div>"""


def countdown(target: datetime, label: str, sub: str) -> None:
    ms = int(target.timestamp() * 1000)
    html = f"""
    <style>body{{margin:0;}}</style>
    <div style="font-family:'Plus Jakarta Sans',system-ui,sans-serif;background:white;border:1px solid #e2e8f0;
        border-radius:20px;padding:14px 16px;display:flex;align-items:center;justify-content:space-between;gap:10px;
        box-shadow:0 2px 10px rgba(15,23,42,.06);box-sizing:border-box;">
      <div style="min-width:0">
        <div style="font-size:11px;font-weight:700;letter-spacing:1px;color:#059669;">BERIKUTNYA · {fmt(target)}</div>
        <div style="font-size:16px;font-weight:800;color:#0f172a;margin-top:2px;">{label}</div>
        <div style="font-size:12px;color:#64748b;margin-top:1px;">{sub}</div>
      </div>
      <div id="cd" style="font-size:24px;font-weight:800;color:#047857;font-variant-numeric:tabular-nums;white-space:nowrap;">--:--:--</div>
    </div>
    <script>
      const target = {ms};
      function tick() {{
        let d = Math.max(0, Math.floor((target - Date.now()) / 1000));
        const h = String(Math.floor(d / 3600)).padStart(2, '0');
        const m = String(Math.floor(d % 3600 / 60)).padStart(2, '0');
        const s = String(d % 60).padStart(2, '0');
        document.getElementById('cd').textContent = d > 0 ? `${{h}}:${{m}}:${{s}}` : 'Sekarang';
      }}
      tick(); setInterval(tick, 1000);
    </script>
    """
    if hasattr(st, "iframe"):
        st.iframe(html, height=96)
    else:
        components.html(html, height=96)


def get_kota() -> str:
    return st.session_state.get("kota", st.session_state.user.get("kota", "Jambi"))


def now_local() -> datetime:
    return datetime.now(ZoneInfo(KOTA[get_kota()][2]))


# ---------------------------------------------------------------------------
# Halaman
# ---------------------------------------------------------------------------
def page_login() -> None:
    st.markdown("""
    <div class="login-hero">
      <div class="logo">🕌</div>
      <h1>Mustajab</h1>
      <p>Pendamping amalan harian: waktu mustajab, doa, dan zikir</p>
      <div class="ar">ادْعُونِي أَسْتَجِبْ لَكُمْ</div>
      <p style="font-size:.78rem">"Berdoalah kepada-Ku, niscaya Aku perkenankan" (QS. Ghafir: 60)</p>
    </div>""", unsafe_allow_html=True)

    with st.form("login"):
        u = st.text_input("Username", placeholder="contoh: dwi")
        p = st.text_input("Password", type="password")
        if st.form_submit_button("Masuk", use_container_width=True):
            user = check_login(u, p)
            if user:
                st.session_state.user = user
                st.session_state.kota = user.get("kota", "Jambi")
                st.rerun()
            else:
                st.error("Username atau password salah.")
    st.markdown('<div class="foot">Hubungi admin untuk dibuatkan akun.</div>', unsafe_allow_html=True)


def header() -> None:
    hdr = st.container(key="hdr")
    c1, c2 = hdr.columns([4, 1.3], vertical_alignment="center")
    with c1:
        st.markdown("""
        <div class="brand"><div class="logo">🕌</div>
        <div><div class="name">Mustajab</div><div class="sub">Amalan harian & waktu mustajab</div></div></div>
        """, unsafe_allow_html=True)
    with c2:
        if st.button("Keluar", use_container_width=True):
            for k in ["user", "kota"]:
                st.session_state.pop(k, None)
            st.rerun()


@st.fragment(run_every=60)
def tab_sekarang() -> None:
    now = now_local()
    s = build_schedule(now, get_kota())
    pid = current_period(now, s)
    p = PERIODE[pid]
    hijri = ""
    if s["hijri"]:
        h = s["hijri"]
        hijri = f" · {h['day']} {HIJRI_BULAN[h['month'] - 1]} {h['year']} H"
    tzabbr = {"Asia/Jakarta": "WIB", "Asia/Makassar": "WITA", "Asia/Jayapura": "WIT"}[KOTA[get_kota()][2]]

    jam = now.hour
    salam = "Selamat pagi" if 3 <= jam < 11 else "Selamat siang" if jam < 15 else "Selamat sore" if jam < 18 else "Selamat malam"
    st.markdown(f'<div class="greet">{salam}, <b>{st.session_state.user["name"]}</b> 👋 · 📍 {get_kota()}</div>',
                unsafe_allow_html=True)

    st.markdown(f"""
    <div class="hero {p['tema']}">
      <div class="clock">{now.strftime('%H:%M')} <span style="font-size:1rem;font-weight:600;opacity:.8">{tzabbr}</span></div>
      <div class="date">{tgl_indo(now)}{hijri}</div>
      <div class="badge">{p['label']}</div>
      <div class="pname">{p['ikon']} {p['nama']}</div>
      <div class="pdesc">{p['deskripsi']}</div>
    </div>""", unsafe_allow_html=True)

    ev = upcoming_events(now, s)
    if ev:
        countdown(*ev[0])

    for color, title, body in make_banners(now, s):
        st.markdown(f'<div class="banner {color}"><b>{title}</b>{body}</div>', unsafe_allow_html=True)
    if p.get("catatan"):
        st.markdown(f'<div class="banner red"><b>⚠️ Catatan</b>{p["catatan"]}</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec">✅ Amalan yang disarankan sekarang</div>', unsafe_allow_html=True)
    items = "".join(f'<div class="item"><div class="num">{i}</div><div>{a}</div></div>'
                    for i, a in enumerate(p["amalan"], 1))
    st.markdown(f'<div class="list-card">{items}</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec">📿 Zikir untuk waktu ini</div>', unsafe_allow_html=True)
    for zid in p["zikir"]:
        z = ZIKIR_BY_ID[zid]
        with st.expander(f"{z['judul']} · {z['bilangan'].split('.')[0]}"):
            st.markdown(zikir_card(z), unsafe_allow_html=True)

    st.markdown('<div class="sec">🤲 Doa untuk waktu ini</div>', unsafe_allow_html=True)
    for did in p["doa"]:
        d = DOA_BY_ID[did]
        with st.expander(d["judul"]):
            st.markdown(doa_card(d), unsafe_allow_html=True)

    rek = []
    if now.weekday() == 4 or (now.weekday() == 3 and pid in ("maghrib", "malam", "sepertiga")):
        rek.append((18, "Al-Kahfi"))
    if pid in ("maghrib", "malam", "sepertiga"):
        rek += [(67, "Al-Mulk"), (56, "Al-Waqi'ah")]
    if rek:
        st.markdown('<div class="sec">📖 Bacaan Qur\'an waktu ini</div>', unsafe_allow_html=True)
        cols = st.columns(len(rek))
        for col, (no, nama) in zip(cols, rek):
            if col.button(f"📖 {nama}", key=f"rek_{no}", use_container_width=True):
                buka_surat(no)
                st.session_state.goto = "📖 Qur'an"
                st.rerun()

    if len(ev) > 1:
        st.markdown('<div class="sec">🗓️ Waktu mustajab berikutnya</div>', unsafe_allow_html=True)
        rows = "".join(
            f'<div class="row"><div class="k">{e[1]}<br><span style="font-size:.75rem;color:#64748b">{e[2]}</span></div>'
            f'<div class="v">{fmt(e[0])}{"" if e[0].date() == now.date() else "<br><span style=font-size:.7rem;color:#64748b>besok</span>"}</div></div>'
            for e in ev[1:6])
        st.markdown(f'<div class="list-card">{rows}</div>', unsafe_allow_html=True)


def tab_jadwal() -> None:
    kota_list = list(KOTA.keys())
    kota = st.selectbox("📍 Lokasi", kota_list, index=kota_list.index(get_kota()))
    if kota != get_kota():
        st.session_state.kota = kota
        st.rerun()

    now = now_local()
    s = build_schedule(now, kota)
    t = s["t"]
    st.markdown(f'<div class="sec">🕌 Jadwal shalat · {tgl_indo(now)}</div>', unsafe_allow_html=True)

    # tandai shalat yang sedang berjalan
    current = None
    for k in ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]:
        if now >= t[k]:
            current = k
    boxes = "".join(
        f'<div class="jbox {"now" if k == current else ""}"><div class="n">{NAMA_SHALAT[k]}</div><div class="t">{fmt(t[k])}</div></div>'
        for k in PRAYERS)
    st.markdown(f'<div class="jgrid">{boxes}</div>', unsafe_allow_html=True)
    st.caption(f"Sumber: {s['source']}. Selisih 1–2 menit dengan jadwal masjid itu wajar.")

    st.markdown('<div class="sec">✨ Waktu-waktu khusus hari ini</div>', unsafe_allow_html=True)
    rows = [
        ("🌌 Sepertiga malam terakhir (dini hari ini)", f"{fmt(s['lt_now'])} – {fmt(t['Fajr'])}"),
        ("🌌 Sepertiga malam terakhir (malam nanti)", f"{fmt(s['lt_next'])} – {fmt(s['n']['Fajr'])}"),
        ("🌤️ Waktu Dhuha", f"{fmt(s['dhuha_start'])} – {fmt(s['dhuha_end'])}"),
        ("⭐ Dhuha paling utama mulai", fmt(s["dhuha_best"])),
        ("🌅 Zikir pagi", f"{fmt(t['Fajr'])} – {fmt(t['Sunrise'])}"),
        ("🌇 Zikir petang", f"{fmt(t['Asr'])} – {fmt(t['Maghrib'])}"),
    ]
    if now.weekday() == 4:
        rows.append(("✨ Saat ijabah Jumat", f"{fmt(t['Asr'])} – {fmt(t['Maghrib'])}"))
    html = "".join(f'<div class="row"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in rows)
    st.markdown(f'<div class="list-card">{html}</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec">⛔ Waktu terlarang shalat sunnah</div>', unsafe_allow_html=True)
    rows = [
        ("Setelah shalat Subuh sampai matahari naik", f"{fmt(t['Fajr'])} – {fmt(s['dhuha_start'])}"),
        ("Matahari tepat di atas kepala", f"{fmt(s['dhuha_end'])} – {fmt(t['Dhuhr'])}"),
        ("Setelah shalat Ashar sampai Maghrib", f"{fmt(t['Asr'])} – {fmt(t['Maghrib'])}"),
    ]
    html = "".join(f'<div class="row"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in rows)
    st.markdown(f'<div class="list-card">{html}</div>', unsafe_allow_html=True)
    st.caption("Zikir dan doa tetap boleh di waktu-waktu ini. Yang dilarang hanya shalat sunnah tanpa sebab.")

    st.markdown('<div class="sec">📅 Waktu mustajab lainnya</div>', unsafe_allow_html=True)
    other = [
        ("Saat sujud", "HR. Muslim"),
        ("Akhir shalat sebelum salam", "HR. Bukhari"),
        ("Saat turun hujan", "HR. Abu Dawud"),
        ("Saat safar / perjalanan", "HR. Tirmidzi"),
        ("Saat berbuka puasa", "HR. Tirmidzi"),
        ("Doa orang tua untuk anaknya", "HR. Tirmidzi"),
        ("Lailatul Qadar dan hari Arafah", "Tahunan"),
    ]
    html = "".join(f'<div class="row"><div class="k">{k}</div><div class="v" style="font-weight:500;color:#64748b">{v}</div></div>' for k, v in other)
    st.markdown(f'<div class="list-card">{html}</div>', unsafe_allow_html=True)


def tab_doa() -> None:
    kat = st.pills("Kategori", KATEGORI_DOA, default="Semua", label_visibility="collapsed")
    q = st.text_input("Cari doa", placeholder="🔍 Cari doa… (misal: rezeki, presentasi)", label_visibility="collapsed")
    items = [d for d in DOA if (not kat or kat == "Semua" or kat in d["kategori"])]
    if q:
        ql = q.lower()
        items = [d for d in items if ql in (d["judul"] + d["arti"] + d["waktu"] + " ".join(d["kategori"])).lower()]
    st.caption(f"{len(items)} doa")
    for d in items:
        st.markdown(doa_card(d), unsafe_allow_html=True)

    with st.expander("🧭 Urutan berdoa yang dianjurkan"):
        html = "".join(f'<div class="step"><div class="n">{i}</div><div><div class="t">{t}</div><div class="d">{d}</div></div></div>'
                       for i, (t, d) in enumerate(ADAB_DOA, 1))
        st.markdown(html, unsafe_allow_html=True)


def tab_zikir() -> None:
    st.markdown('<div class="sec">📿 Tasbih digital</div>', unsafe_allow_html=True)
    names = {z["judul"]: z for z in ZIKIR}
    c1, c2 = st.columns([2, 1])
    with c1:
        pilih = st.selectbox("Zikir", list(names.keys()), label_visibility="collapsed")
    with c2:
        target = st.selectbox("Target", [33, 100, 3, 7, 1000], label_visibility="collapsed",
                              format_func=lambda x: f"Target {x}")
    key = f"cnt_{names[pilih]['id']}"
    st.session_state.setdefault(key, 0)
    count = st.session_state[key]
    pct = min(100, count / target * 100)
    done = "✅ Target tercapai, alhamdulillah!" if count >= target else f"Target {target}"
    st.markdown(f"""
    <div class="counter">
      <div class="arab" style="text-align:center;background:none;margin:0;padding:0 0 .2rem;font-size:1.5rem">{names[pilih]['arab'] if len(names[pilih]['arab']) < 80 else names[pilih]['latin']}</div>
      <div class="c">{count}</div><div class="tg">{done}</div>
      <div class="bar"><div style="width:{pct}%"></div></div>
    </div>""", unsafe_allow_html=True)
    b1, b2 = st.container(key="tasbih_btns").columns([2.3, 1], vertical_alignment="center")
    with b1:
        if st.button("＋ 1", use_container_width=True, key="plus"):
            st.session_state[key] += 1
            st.rerun()
    with b2:
        if st.button("↺ Ulang", use_container_width=True):
            st.session_state[key] = 0
            st.rerun()

    st.markdown('<div class="sec">⭐ Zikir dengan keutamaan khusus</div>', unsafe_allow_html=True)
    st.caption("Setiap zikir disertai keutamaannya dan kaitannya dengan doa.")
    for z in ZIKIR:
        st.markdown(zikir_card(z), unsafe_allow_html=True)

    st.markdown('<div class="banner blue"><b>📌 Catatan</b>Keutamaan di atas bersumber dari Al-Qur\'an dan hadis sahih/hasan. '
                'Untuk tata cara lebih rinci, tanyakan ke ustadz yang kamu percaya.</div>', unsafe_allow_html=True)



# ---------------------------------------------------------------------------
# Qur'an (equran.id, terjemahan Kemenag)
# ---------------------------------------------------------------------------
@st.cache_data(ttl=24 * 3600, show_spinner=False)
def quran_list() -> list[dict]:
    r = requests.get(f"{EQURAN}/surat", timeout=10)
    r.raise_for_status()
    return r.json()["data"]


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def quran_surah(nomor: int) -> dict:
    r = requests.get(f"{EQURAN}/surat/{nomor}", timeout=15)
    r.raise_for_status()
    return r.json()["data"]


def angka_arab(n: int) -> str:
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def buka_surat(nomor: int, halaman: int = 0) -> None:
    st.session_state.q_surah = nomor
    st.session_state.q_page = halaman


def _on_select() -> None:
    buka_surat(st.session_state.q_select)


def _on_fav() -> None:
    pilih = st.session_state.q_fav
    if pilih:
        nomor = next(n for n, nama, _ in FAVORIT if nama == pilih)
        buka_surat(nomor)
    st.session_state.q_fav = None


def _on_page() -> None:
    st.session_state.q_page = st.session_state.q_page_sel


def tab_quran() -> None:
    st.session_state.setdefault("q_surah", 67)
    st.session_state.setdefault("q_page", 0)
    st.session_state.setdefault("q_done", {})

    try:
        daftar = quran_list()
    except Exception:
        st.error("Gagal memuat daftar surat. Cek koneksi internet, lalu coba lagi.")
        if st.button("🔄 Coba lagi"):
            st.rerun()
        return

    st.markdown('<div class="sec">⭐ Surat favorit</div>', unsafe_allow_html=True)
    st.pills("Favorit", [nama for _, nama, _ in FAVORIT], key="q_fav", on_change=_on_fav,
             label_visibility="collapsed")

    by_no = {s["nomor"]: s for s in daftar}
    st.session_state.q_select = st.session_state.q_surah
    st.selectbox(
        "Pilih surat", list(by_no.keys()), key="q_select", on_change=_on_select,
        format_func=lambda n: f"{n}. {by_no[n].get('namaLatin', '')} · {by_no[n].get('arti', '')} ({by_no[n].get('jumlahAyat', '?')} ayat)",
    )

    bm = st.session_state.get("q_bookmark")
    if bm and (bm["surah"], bm["page"]) != (st.session_state.q_surah, st.session_state.q_page):
        if st.button(f"🔖 Lanjut baca: {bm['nama']} ayat {bm['ayat']}", use_container_width=True):
            buka_surat(bm["surah"], bm["page"])
            st.rerun()

    with st.expander("⚙️ Pengaturan tampilan"):
        c1, c2 = st.columns(2)
        show_latin = c1.toggle("Latin", value=True, key="q_latin")
        show_arti = c2.toggle("Terjemahan", value=True, key="q_arti")
        size = st.slider("Ukuran huruf Arab", 1.3, 3.0, 1.9, 0.1, key="q_size")
        qari = st.selectbox("Qari", list(QARI.keys()), index=4, key="q_qari", format_func=lambda k: QARI[k])

    nomor = st.session_state.q_surah
    try:
        with st.spinner("Memuat surat…"):
            s = quran_surah(nomor)
    except Exception:
        st.error("Gagal memuat surat. Cek koneksi internet, lalu coba lagi.")
        if st.button("🔄 Coba lagi", key="retry_surah"):
            st.rerun()
        return

    ayat = s.get("ayat", [])
    total = len(ayat)
    st.markdown(f"""
    <div class="shead">
      <div class="ar">{s.get('nama', '')}</div>
      <div class="lt">{s.get('namaLatin', '')}</div>
      <div class="mt">{s.get('arti', '')} · {s.get('tempatTurun', '')} · {total} ayat</div>
    </div>""", unsafe_allow_html=True)

    full = (s.get("audioFull") or {}).get(qari)
    if full:
        st.caption(f"🔊 Satu surat penuh · {QARI.get(qari, qari)}")
        st.audio(full)

    key_done = f"{date.today()}_{nomor}"
    done = st.session_state.q_done.get(key_done, False)
    if st.toggle("✅ Sudah dibaca hari ini", value=done, key=f"done_{key_done}") != done:
        st.session_state.q_done[key_done] = not done

    pages = max(1, math.ceil(total / PER_HALAMAN))
    page = min(st.session_state.q_page, pages - 1)
    if pages > 1:
        st.session_state.q_page_sel = page
        st.selectbox(
            "Ayat", list(range(pages)), key="q_page_sel", on_change=_on_page,
            format_func=lambda p: f"Ayat {p * PER_HALAMAN + 1}–{min(total, (p + 1) * PER_HALAMAN)}",
        )

    if nomor not in (1, 9) and page == 0:
        st.markdown('<div class="bism">بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّحِيْمِ</div>', unsafe_allow_html=True)

    awal, akhir = page * PER_HALAMAN, min(total, (page + 1) * PER_HALAMAN)
    parts = []
    for a in ayat[awal:akhir]:
        no = a.get("nomorAyat")
        audio = (a.get("audio") or {}).get(qari, "")
        audio_html = f'<audio controls preload="none" src="{audio}"></audio>' if audio else ""
        latin = f'<div class="lat">{a.get("teksLatin", "")}</div>' if show_latin else ""
        arti = f'<div class="idn">{no}. {a.get("teksIndonesia", "")}</div>' if show_arti else ""
        parts.append(f"""
        <div class="ayat">
          <div class="top"><div class="no">{no}</div>{audio_html}</div>
          <div class="qtext" style="font-size:{size}rem">{a.get('teksArab', '')} <span class="endno">{angka_arab(no)}</span></div>
          {latin}{arti}
        </div>""")
    st.markdown("".join(parts), unsafe_allow_html=True)

    st.caption("Teks dan terjemahan: equran.id (Kemenag RI).")
    if st.button(f"🔖 Tandai terakhir baca: ayat {akhir}", use_container_width=True):
        st.session_state.q_bookmark = {"surah": nomor, "page": page, "ayat": akhir,
                                       "nama": s.get("namaLatin", "")}
        st.toast("Ditandai. Tombol lanjut baca muncul di atas.")

    nav = st.container(key="qr_nav")
    c1, c2 = nav.columns(2)
    if page > 0:
        if c1.button("◀ Sebelumnya", use_container_width=True):
            st.session_state.q_page = page - 1
            st.rerun()
    elif nomor > 1:
        if c1.button(f"◀ Surat {nomor - 1}", use_container_width=True):
            buka_surat(nomor - 1)
            st.rerun()
    if page < pages - 1:
        if c2.button("Berikutnya ▶", use_container_width=True):
            st.session_state.q_page = page + 1
            st.rerun()
    elif nomor < 114:
        if c2.button(f"Surat {nomor + 1} ▶", use_container_width=True):
            buka_surat(nomor + 1)
            st.rerun()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    if "user" not in st.session_state:
        page_login()
        return
    header()
    menu = ["⏰ Sekarang", "🕌 Jadwal", "🤲 Doa", "📿 Zikir", "📖 Qur'an"]
    if "goto" in st.session_state:
        st.session_state.nav = st.session_state.pop("goto")
    st.session_state.setdefault("nav", menu[0])
    halaman = st.segmented_control("Menu", menu, key="nav", label_visibility="collapsed")
    halaman = halaman or st.session_state.get("nav_last", menu[0])
    st.session_state.nav_last = halaman
    {
        "⏰ Sekarang": tab_sekarang,
        "🕌 Jadwal": tab_jadwal,
        "🤲 Doa": tab_doa,
        "📿 Zikir": tab_zikir,
        "📖 Qur'an": tab_quran,
    }[halaman]()


main()
