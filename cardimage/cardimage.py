"""Compose a poster-background alert image (HTML rendered by headless Chrome).

render_png(...) returns True when a PNG was written, False on any problem, so
callers can fall back to the plain card. Generic: holds no tokens or user data.
"""
import html
import os
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
W, H = 1080, 1350

ICONS = {
    "pin": '<path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/>',
    "cal": '<path d="M7 2v2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2h-2V2h-2v2H9V2H7zm-2 8h14v10H5V10z"/>',
    "clock": '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 5v5.4l4 2.4-1 1.7-5-3V7h2z"/>',
    "hall": '<path d="M3 5h18a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm4 13h10v2H7v-2z"/>',
    "seat": '<path d="M6 3h12a2 2 0 0 1 2 2v7h1v6h-2v3h-2v-3H7v3H5v-3H3v-6h1V5a2 2 0 0 1 2-2z"/>',
    "star": '<path d="M12 2l3 6.6 7.2.8-5.4 4.9 1.5 7.1L12 17.7 5.7 21.4l1.5-7.1L1.8 9.4 9 8.6z"/>',
}


def _row(icon, text):
    return ('<div class="row"><svg viewBox="0 0 24 24" width="40" height="40">%s</svg>'
            '<span>%s</span></div>' % (ICONS.get(icon, ICONS["star"]), html.escape(str(text))))


def build_html(badge, accent, movie, rows, poster_url, footer, brand, wide=False):
    f = "file://" + FONTS
    bg = ('background-image:url("%s");' % poster_url) if poster_url else ""
    rows_html = "".join(_row(i, t) for i, t in rows)
    foot = '<div class="foot">%s</div>' % html.escape(footer) if footer else ""
    size = 84 if len(movie) <= 22 else (68 if len(movie) <= 34 else 54)
    return """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:L;src:url("%(f)s/NotoSans-Regular.ttf");font-weight:400}
@font-face{font-family:L;src:url("%(f)s/NotoSans-Bold.ttf");font-weight:700}
@font-face{font-family:A;src:url("%(f)s/NotoSansArabic-Regular.ttf");font-weight:400}
@font-face{font-family:A;src:url("%(f)s/NotoSansArabic-Bold.ttf");font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:#0a0c14}
body{font-family:A,L,sans-serif;color:#fff;position:relative}
.bg{position:absolute;inset:0;%(bg)s%(bgpos)sbackground-color:#161a2b}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,10,20,.55) 0%%,rgba(8,10,20,0) 22%%,rgba(8,10,20,0) 38%%,rgba(8,10,20,.82) 62%%,rgba(8,10,20,.97) 100%%)}
.top{position:absolute;top:%(toppx)dpx;left:48px;right:48px;display:flex;justify-content:flex-end;align-items:center}
.brand{position:absolute;left:0;right:0;bottom:8px;text-align:center;font-family:L;font-weight:700;letter-spacing:6px;font-size:20px;opacity:.75;text-shadow:0 2px 10px #000}
.badge{background:%(accent)s;color:#0a0c14;font-weight:700;font-size:38px;padding:12px 30px;border-radius:40px;box-shadow:0 6px 24px rgba(0,0,0,.45)}
.panel{position:absolute;left:44px;right:44px;bottom:44px;padding:44px 48px 40px;border-radius:44px;background:rgba(12,15,28,.80);border:2px solid rgba(255,255,255,.16);box-shadow:0 20px 60px rgba(0,0,0,.55)}
.title{font-family:L,A,sans-serif;font-weight:700;font-size:%(size)dpx;line-height:1.08;margin-bottom:10px;direction:ltr;text-align:right;text-shadow:0 3px 18px rgba(0,0,0,.6)}
.bar{width:120px;height:8px;border-radius:6px;background:%(accent)s;margin:6px 0 26px auto}
.row{display:flex;align-items:center;gap:20px;font-size:40px;font-weight:700;margin:14px 0;direction:rtl}
.row svg{fill:%(accent)s;flex:none}
.row span{unicode-bidi:plaintext;flex:1;text-align:right}
.foot{margin-top:24px;font-size:28px;font-weight:400;opacity:.8;text-align:right;direction:rtl}
</style></head><body>
<div class="bg"></div><div class="shade"></div>
<div class="top"><div class="badge">%(badge)s</div></div><div class="brand">%(brand)s</div>
<div class="panel"><div class="title">%(movie)s</div><div class="bar"></div>%(rows)s%(foot)s</div>
</body></html>""" % dict(f=f, W=W, H=H, toppx=(112 if (poster_url and not wide) else 44), bg=bg, bgpos=('background-size:auto 72%;background-repeat:no-repeat;background-position:right top;' if wide else 'background-size:cover;background-position:center top;'), accent=accent, size=size,
                          brand=html.escape(brand), badge=html.escape(badge),
                          movie=html.escape(movie), rows=rows_html, foot=foot)


def _dims(path):
    try:
        d = open(path, "rb").read(400000)
        if d[:8] == b"\x89PNG\r\n\x1a\n":
            return int.from_bytes(d[16:20], "big"), int.from_bytes(d[20:24], "big")
        i = 2
        while i < len(d) - 9:
            if d[i] != 0xFF:
                i += 1
                continue
            m = d[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                return int.from_bytes(d[i + 7:i + 9], "big"), int.from_bytes(d[i + 5:i + 7], "big")
            i += 2 + int.from_bytes(d[i + 2:i + 4], "big")
    except Exception:
        pass
    return None


def _wide(p):
    d = _dims(p) if p else None
    return bool(d and d[0] > 1.3 * d[1])


def render_png(out_path, badge, accent, movie, rows, poster_path=None,
               footer="", brand="VOX RADAR  EGYPT"):
    try:
        chrome = (shutil.which("google-chrome") or shutil.which("chromium")
                  or shutil.which("chromium-browser"))
        if not chrome:
            return False
        poster_url = ("file://" + os.path.abspath(poster_path)) if poster_path else ""
        with tempfile.TemporaryDirectory() as tmp:
            page = os.path.join(tmp, "card.html")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(build_html(badge, accent, movie, rows, poster_url, footer, brand, wide=_wide(poster_path)))
            cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu",
                   "--hide-scrollbars", "--force-device-scale-factor=1",
                   "--allow-file-access-from-files",
                   "--window-size=%d,%d" % (W, H), "--virtual-time-budget=4000",
                   "--screenshot=" + out_path, "file://" + page]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=40, check=False)
        return os.path.exists(out_path) and os.path.getsize(out_path) > 20000
    except Exception:
        return False


# ---- radial dial card (Radar alert style) ----
#
# A ring of ticks with the showtimes placed on it. Presentation only; the
# caller passes the same (icon, text) rows that render_png uses.
#
# User-facing text is Arabic: film, cinema, date and the ص/م marker are
# localised here, format names (IMAX, 4DX, MAX, GOLD) stay as VOX writes them.

import datetime as _dt
import math as _math
import re as _re

DIAL_W, DIAL_H = 1080, 1350
_TIME_RE = _re.compile(r"^(\d{1,2}:\d{2})\s*(am|pm|a\.m\.|p\.m\.|\u0635|\u0645)?$", _re.I)
_DATE_RE = _re.compile(r"^\d{1,2}/\d{1,2}/\d{4}$")
PAPER, INK, RED, MUTE, SOFT = "#EEE9E0", "#181A20", "#A82A24", "#7E786E", "#3A3630"
DIAL_CX, DIAL_CY, DIAL_R, DIAL_LOFF = 540, 750, 205, 290

_AR_MOVIES = {
    "dune: part three": "\u062f\u0648\u0646: \u0627\u0644\u062c\u0632\u0621 \u0627\u0644\u062b\u0627\u0644\u062b",
    "jumanji: open world": "\u062c\u0648\u0645\u0627\u0646\u062c\u064a: \u0627\u0644\u0639\u0627\u0644\u0645 \u0627\u0644\u0645\u0641\u062a\u0648\u062d",
}
_AR_BRANCHES = {
    "city centre almaza": "\u0641\u0648\u0643\u0633 \u0633\u064a\u062a\u064a \u0633\u0646\u062a\u0631 \u0623\u0644\u0645\u0627\u0637\u0629",
    "mall of egypt": "\u0641\u0648\u0643\u0633 \u0645\u0648\u0644 \u0645\u0635\u0631",
}
_AR_WEEKDAYS = ["\u0627\u0644\u0627\u062b\u0646\u064a\u0646", "\u0627\u0644\u062b\u0644\u0627\u062b\u0627\u0621",
                "\u0627\u0644\u0623\u0631\u0628\u0639\u0627\u0621", "\u0627\u0644\u062e\u0645\u064a\u0633",
                "\u0627\u0644\u062c\u0645\u0639\u0629", "\u0627\u0644\u0633\u0628\u062a",
                "\u0627\u0644\u0623\u062d\u062f"]
_AR_MONTHS = ["\u064a\u0646\u0627\u064a\u0631", "\u0641\u0628\u0631\u0627\u064a\u0631", "\u0645\u0627\u0631\u0633",
              "\u0623\u0628\u0631\u064a\u0644", "\u0645\u0627\u064a\u0648", "\u064a\u0648\u0646\u064a\u0648",
              "\u064a\u0648\u0644\u064a\u0648", "\u0623\u063a\u0633\u0637\u0633", "\u0633\u0628\u062a\u0645\u0628\u0631",
              "\u0623\u0643\u062a\u0648\u0628\u0631", "\u0646\u0648\u0641\u0645\u0628\u0631", "\u062f\u064a\u0633\u0645\u0628\u0631"]
_AR_MARK = {"am": "\u0635", "pm": "\u0645", "a.m.": "\u0635", "p.m.": "\u0645"}


def _ar_movie(name):
    return _AR_MOVIES.get(str(name).strip().lower(), name)


def _ar_branch(name):
    return _AR_BRANCHES.get(str(name).strip().lower(), name)


def _ar_date(text):
    """18/12/2026 -> الجمعة 18 ديسمبر 2026. Anything else is passed through."""
    m = _re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", str(text).strip())
    if not m:
        return text
    day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
    try:
        weekday = _dt.date(year, month, day).weekday()
    except ValueError:
        return text
    return "%s %d %s %d" % (_AR_WEEKDAYS[weekday], day, _AR_MONTHS[month - 1], year)


def _has_arabic(text):
    return any("\u0600" <= ch <= "\u06ff" for ch in str(text))


def _fam(text):
    """Arabic first only when the string is Arabic, so Latin names keep their face."""
    return "A,L,sans-serif" if _has_arabic(text) else "L,A,sans-serif"


def _dial_data(rows):
    """Split generic rows into place/date/hall/extra and showtimes."""
    place = date = hall = extra = ""
    raw = []
    for icon, text in rows:
        t = str(text).strip()
        if not t:
            continue
        if icon == "pin" and not place:
            place = t
        elif icon == "cal" and not date:
            date = t
        elif icon == "hall" and not hall:
            hall = t
        elif icon == "star" and not extra:
            extra = t
        elif icon == "clock":
            raw.append(t)
    sessions = []
    for line in raw:
        item = {"time": "", "marker": "", "hall": "", "day": ""}
        for part in [p.strip() for p in line.split("\u00b7") if p.strip()]:
            m = _TIME_RE.match(part)
            if m and not item["time"]:
                item["time"] = m.group(1)
                item["marker"] = _AR_MARK.get((m.group(2) or "").lower(), (m.group(2) or "").lower())
            elif _DATE_RE.match(part) and not item["day"]:
                item["day"] = part
            elif not item["hall"]:
                item["hall"] = part
        if item["time"]:
            sessions.append(item)
    return place, date, hall, extra, sessions


def _dial_count(n):
    # Arabic number words: a digit next to Arabic text flips order under bidi.
    return {1: "\u0639\u0631\u0636 \u0648\u0627\u062d\u062f",
            2: "\u0639\u0631\u0636\u064a\u0646",
            3: "\u062a\u0644\u0627\u062a \u0639\u0631\u0648\u0636"}.get(
                n, "\u0623\u0631\u0628\u0639 \u0639\u0631\u0648\u0636")


def _dial_angles(n):
    return {1: [0.0], 2: [0.0, 180.0], 3: [0.0, 120.0, 240.0]}.get(
        n, [0.0, 90.0, 180.0, 270.0])[:n]


def _dial_title_size(movie):
    n = len(movie)
    return 64 if n <= 20 else (54 if n <= 30 else (46 if n <= 42 else 40))


def build_dial_html(badge, accent, movie, rows, footer, brand, sample=""):
    """HTML for the dial card. accent is unused: the dial keeps its own red.

    sample: when set, a full-width band marks the image as a design sample.
    """
    place, date, hall, extra, sessions = _dial_data(rows)
    n = len(sessions)
    halls = {s["hall"] for s in sessions if s["hall"]}
    if hall:
        halls.add(hall)
    common_hall = halls.pop() if len(halls) == 1 else ""
    days = {s["day"] for s in sessions if s["day"]}
    if not date and len(days) == 1:
        date = days.pop()

    raw_date = date
    movie = _ar_movie(movie)
    place = _ar_branch(place)
    date = _ar_date(date)

    svg = ['<svg width="700" height="700" viewBox="0 0 700 700" '
           'style="position:absolute;left:%dpx;top:%dpx">' % (DIAL_CX - 350, DIAL_CY - 350)]
    svg.append('<circle cx="350" cy="350" r="190" fill="none" stroke="%s" stroke-width="4"/>' % INK)
    svg.append('<circle cx="350" cy="350" r="164" fill="none" stroke="#C4BCAE" stroke-width="2"/>')
    ticks = []
    for k in range(60):
        a = _math.radians(k * 6.0 - 90.0)
        r1, r2 = ((174, 186) if k % 5 else (168, 186))
        ticks.append("M%.1f %.1f L%.1f %.1f" % (
            350 + r1 * _math.cos(a), 350 + r1 * _math.sin(a),
            350 + r2 * _math.cos(a), 350 + r2 * _math.sin(a)))
    svg.append('<path d="%s" stroke="#968E80" stroke-width="2" fill="none"/>' % " ".join(ticks))
    angles = _dial_angles(n)
    if len(angles) > 1:
        circ = 2 * _math.pi * 217
        sweep = circ * (angles[-1] - angles[0]) / 360.0
        svg.append('<circle cx="350" cy="350" r="217" fill="none" stroke="%s" stroke-width="5" '
                   'stroke-dasharray="%.1f %.1f" transform="rotate(-90 350 350)"/>'
                   % (RED, sweep, circ))
    for ang in angles:
        a = _math.radians(ang - 90.0)
        svg.append('<circle cx="%.1f" cy="%.1f" r="11" fill="%s"/>' % (
            350 + DIAL_R * _math.cos(a), 350 + DIAL_R * _math.sin(a), RED))
    svg.append("</svg>")

    labels = []
    for idx, ang in enumerate(angles):
        s = sessions[idx]
        a = _math.radians(ang - 90.0)
        lx = DIAL_CX + DIAL_LOFF * _math.cos(a)
        ly = DIAL_CY + DIAL_LOFF * _math.sin(a)
        small = []
        if s["day"] and s["day"] != raw_date:
            small.append(_ar_date(s["day"]))
        if s["hall"] and s["hall"] != common_hall:
            small.append(s["hall"])
        labels.append(
            '<div class="node" style="left:%dpx;top:%dpx"><div class="nt">%s</div>'
            '<div class="nm">%s</div>%s</div>' % (
                round(lx), round(ly), html.escape(s["time"]), html.escape(s["marker"]),
                ('<div class="nx">%s</div>' % html.escape(" \u00b7 ".join(small))) if small else ""))

    # One hall for every showtime reads as the big centre label; mixed halls
    # leave the centre to the count so the ring labels stay short.
    center_big = common_hall or _dial_count(n)
    center_big_size = 50 if common_hall else 40
    center_small = _dial_count(n) if common_hall else ""
    if extra:
        center_small = (center_small + " \u00b7 " if center_small else "") + \
            "\u0648\u063a\u064a\u0631\u0647\u0627 \u0641\u064a \u0627\u0644\u0644\u064a\u0646\u0643"

    badge_html = ('<div class="badge"><span>%s</span></div>' % html.escape(badge)) if badge else ""
    venue_html = ('<div class="venue">%s</div>' % html.escape(place)) if place else ""
    date_html = ('<div class="date">%s</div>' % html.escape(date)) if date else ""
    foot_html = ('<div class="foot">%s</div>' % html.escape(footer)) if footer else ""
    sample_html = ('<div class="sample">%s</div>' % html.escape(sample)) if sample else ""

    return """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:L;src:url("file://%(f)s/NotoSans-Regular.ttf");font-weight:400}
@font-face{font-family:L;src:url("file://%(f)s/NotoSans-Bold.ttf");font-weight:700}
@font-face{font-family:A;src:url("file://%(f)s/NotoSansArabic-Regular.ttf");font-weight:400}
@font-face{font-family:A;src:url("file://%(f)s/NotoSansArabic-Bold.ttf");font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:%(paper)s}
body{font-family:A,L,sans-serif;color:%(ink)s;position:relative;
background:linear-gradient(180deg,#F2EEE7 0%%,#EAE4DA 100%%)}
.head{position:absolute;left:70px;right:70px;top:70px;text-align:center}
.badge span{display:inline-block;background:%(ink)s;color:#F6F1E7;font-size:26px;font-weight:700;
padding:10px 30px;border-radius:999px}
.title{margin-top:18px;font-family:%(titlefam)s;font-weight:700;font-size:%(tsize)dpx;
line-height:1.14;unicode-bidi:plaintext;letter-spacing:-.5px}
.venue{margin-top:10px;font-size:32px;color:%(soft)s;unicode-bidi:plaintext;font-family:%(venuefam)s}
.date{margin-top:4px;font-size:27px;color:%(mute)s;unicode-bidi:plaintext;font-family:%(datefam)s}
.node{position:absolute;transform:translate(-50%%,-50%%);text-align:center;width:300px}
.nt{font-family:L,sans-serif;font-size:46px;font-weight:700;line-height:1;letter-spacing:-1px}
.nm{font-family:A,L,sans-serif;font-size:22px;color:%(mute)s;margin-top:4px}
.nx{font-size:19px;color:%(mute)s;margin-top:2px;unicode-bidi:plaintext}
.mid{position:absolute;left:0;right:0;top:%(midtop)dpx;text-align:center}
.cb{font-family:L,A,sans-serif;font-size:%(cbsize)dpx;font-weight:700;color:%(red)s;
unicode-bidi:plaintext}
.cs{margin-top:6px;font-size:26px;color:%(mute)s;unicode-bidi:plaintext}
.pill{position:absolute;left:50%%;transform:translateX(-50%%);top:1166px;background:%(red)s;
color:#F7F2E8;font-size:28px;font-weight:700;padding:20px 46px;border-radius:36px}
.brand{position:absolute;left:0;right:0;bottom:16px;text-align:center;font-family:L,sans-serif;
font-weight:700;font-size:19px;letter-spacing:6px;color:#A79E8F}
.foot{position:absolute;right:70px;bottom:56px;font-size:22px;color:%(mute)s;unicode-bidi:plaintext}
.sample{position:absolute;left:0;right:0;top:1268px;height:82px;background:%(red)s;color:#FBF6EC;
font-size:28px;font-weight:700;line-height:82px;text-align:center;letter-spacing:.5px}
</style></head><body>
<div class="head">%(badge)s<div class="title">%(movie)s</div>%(venue)s%(date)s</div>
%(svg)s
%(labels)s
<div class="mid"><div class="cb">%(cb)s</div><div class="cs">%(cs)s</div></div>
<div class="pill">\u0627\u062d\u062c\u0632 \u0645\u0646 \u0627\u0644\u0644\u064a\u0646\u0643</div>
%(foot)s<div class="brand">%(brand)s</div>
%(sample)s
</body></html>""" % dict(
        f=FONTS, W=DIAL_W, H=DIAL_H, paper=PAPER, ink=INK, red=RED, mute=MUTE, soft=SOFT,
        tsize=_dial_title_size(movie), midtop=(DIAL_CY - 52), badge=badge_html,
        movie=html.escape(movie), venue=venue_html, date=date_html, svg="".join(svg),
        labels="".join(labels), cb=html.escape(center_big), cs=html.escape(center_small),
        foot=foot_html, brand=html.escape(brand), cbsize=center_big_size,
        titlefam=_fam(movie), venuefam=_fam(place), datefam=_fam(date), sample=sample_html)


def _shoot(page_html, out_path, w, h):
    try:
        chrome = (shutil.which("google-chrome") or shutil.which("chromium")
                  or shutil.which("chromium-browser"))
        if not chrome:
            return False
        with tempfile.TemporaryDirectory() as tmp:
            page = os.path.join(tmp, "card.html")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(page_html)
            cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu",
                   "--hide-scrollbars", "--force-device-scale-factor=1",
                   "--allow-file-access-from-files",
                   "--window-size=%d,%d" % (w, h), "--virtual-time-budget=4000",
                   "--screenshot=" + out_path, "file://" + page]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=40, check=False)
        return os.path.exists(out_path) and os.path.getsize(out_path) > 20000
    except Exception:
        return False


def render_dial_png(out_path, badge, accent, movie, rows, poster_path=None,
                    footer="", brand="VOX RADAR  EGYPT", sample=""):
    """Radial dial card. Same arguments as render_png; poster_path is ignored."""
    try:
        if not _dial_data(rows)[4]:
            return False  # no showtimes to place: let the caller fall back
        return _shoot(build_dial_html(badge, accent, movie, rows, footer, brand, sample),
                      out_path, DIAL_W, DIAL_H)
    except Exception:
        return False
