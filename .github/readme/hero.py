"""Draw the Nalbom hero (real App Store screenshots + text) as WebP images.

    python3 .github/readme/hero.py ~/Developer/Projects/private/nalbom/store-shots

Uses the iPhone 6.9" store shots (<lang>/app-store-NN.png, 1320x2868) that are live on the
App Store, crops each to the phone, and renders light/dark, desktop/phone versions with
headless Chrome, then cwebp. Writes assets/hero{-m}-{en,ko}-{light,dark}.webp.
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "assets"))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SHOTS = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/Developer/Projects/private/nalbom/store-shots")

# left, centre, right phones: widgets, quick add (calendar), long-weekend planner
PICK = ["08", "02", "09"]

TXT = {
 "en": dict(eye="NALBOM · OUT NOW", title="A calendar for<br>seeing your days.",
            sub="D-days, holidays, plans and work hours,<br>right on your home screen and lock screen.",
            facts=["Holidays for 150+ countries", "5 languages", "No ads · no sign-up"],
            btn="Get Nalbom", note="iPhone · iPad · Mac · Android<br>Free, plus a one-time lifetime pass"),
 "ko": dict(eye="NALBOM · 날봄", title="날을 보는 달력,<br>날봄",
            sub="D-day, 공휴일, 일정, 근무 시간을<br>홈 화면과 잠금화면에서 바로.",
            facts=["150개 넘는 나라 공휴일", "5개 언어", "광고·가입 없음"],
            btn="날봄 받기", note="아이폰 · 아이패드 · 맥 · 안드로이드<br>무료, 평생 이용권은 한 번 결제"),
}

THEME = {
 "light": dict(bg="linear-gradient(135deg,#EEF4FF 0%,#F6F1FF 55%,#FFF4EC 100%)", ink="#0B1530", sub="#3F4A5C",
               faint="#5F6B82", line="rgba(15,23,42,.08)", chip="rgba(255,255,255,.75)", chipline="rgba(31,91,208,.16)",
               eye="#1F5BD0", glow1="rgba(126,168,255,.55)", glow2="rgba(195,168,255,.45)", shadow="rgba(28,45,87,.28)"),
 "dark": dict(bg="linear-gradient(135deg,#0B1020 0%,#121533 60%,#1A1430 100%)", ink="#F5F7FB", sub="#CDD4E1",
              faint="#A3ADC0", line="rgba(255,255,255,.10)", chip="rgba(255,255,255,.06)", chipline="rgba(141,182,255,.22)",
              eye="#8DB6FF", glow1="rgba(45,91,216,.55)", glow2="rgba(107,71,214,.45)", shadow="rgba(0,0,0,.55)"),
}

FONT = "Inter, -apple-system, 'SF Pro Display', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif"


def phone(src, w, extra=""):
    # a whole store panel (headline + device), as designed for the App Store
    return f'<div class="ph" style="width:{w}px;{extra}"><img src="file://{src}" style="width:{w}px"></div>'


def page(lang, mode, phone_layout):
    t, c = TXT[lang], THEME[mode]
    shots = [os.path.join(SHOTS, lang, f"app-store-{n}.png") for n in PICK]
    facts = "".join(f'<span class="chip">{f}</span>' for f in t["facts"])
    css = f"""
    html,body{{margin:0;background:transparent}}
    *{{box-sizing:border-box;-webkit-font-smoothing:antialiased}}
    .card{{position:relative;overflow:hidden;border-radius:22px;background:{c['bg']};border:1px solid {c['line']};font-family:{FONT};color:{c['ink']}}}
    .g1,.g2{{position:absolute;border-radius:50%;filter:blur(60px)}}
    .g1{{width:420px;height:420px;background:{c['glow1']};right:-80px;top:-160px}}
    .g2{{width:380px;height:380px;background:{c['glow2']};left:-120px;bottom:-200px}}
    .eye{{font:600 12.5px/1 'JetBrains Mono',ui-monospace,Menlo,monospace;letter-spacing:.22em;color:{c['eye']}}}
    .eye i{{display:inline-block;width:7px;height:7px;border-radius:50%;background:#22C55E;margin-right:9px;box-shadow:0 0 0 4px rgba(34,197,94,.18);vertical-align:1px}}
    h1{{margin:16px 0 0;font-weight:700;letter-spacing:-.035em;line-height:1.04}}
    h1 b{{background:linear-gradient(90deg,#2F6BFF,#8A5CF6);-webkit-background-clip:text;color:transparent}}
    p.sub{{margin:16px 0 0;color:{c['sub']};line-height:1.5}}
    .chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:22px}}
    .chip{{font-size:13px;font-weight:550;padding:7px 12px;border-radius:999px;background:{c['chip']};border:1px solid {c['chipline']};color:{c['ink']}}}
    .btn{{display:inline-flex;align-items:center;gap:10px;margin-top:26px;padding:0 24px;height:50px;border-radius:999px;color:#fff;font-weight:650;font-size:17px;
         background:linear-gradient(90deg,#2F6BFF,#7A55F2);box-shadow:0 10px 24px -8px rgba(47,107,255,.65),inset 0 1px 0 rgba(255,255,255,.25)}}
    .btn svg{{width:15px;height:15px}}
    .note{{margin-top:14px;font-size:12.5px;line-height:1.55;color:{c['faint']}}}
    .ph{{position:absolute;overflow:hidden;border-radius:18px;box-shadow:0 30px 60px -18px {c['shadow']},0 0 0 1px {c['line']}}}
    .ph img{{display:block}}
    """
    arrow = '<svg viewBox="0 0 16 16" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12 12 4M6 4h6v6"/></svg>'
    text = (f'<div class="eye"><i></i>{t["eye"]}</div><h1>{t["title"].replace("<br>", "<br><b>", 1)}</b></h1>'
            f'<p class="sub">{t["sub"]}</p><div class="chips">{facts}</div>'
            f'<div class="btn">{t["btn"]}{arrow}</div><div class="note">{t["note"]}</div>')
    if not phone_layout:
        W, H = 900, 470
        body = (f'<div class="card" style="width:{W}px;height:{H}px"><div class="g1"></div><div class="g2"></div>'
                f'<div style="position:absolute;left:44px;top:44px;width:380px"><style>h1{{font-size:44px}} p.sub{{font-size:15.5px}}</style>{text}</div>'
                + phone(shots[0], 172, "left:424px;top:92px;transform:rotate(-5deg)")
                + phone(shots[2], 172, "left:708px;top:92px;transform:rotate(5deg)")
                + phone(shots[1], 204, "left:552px;top:44px;z-index:2")
                + '</div>')
    else:
        W, H = 420, 760
        body = (f'<div class="card" style="width:{W}px;height:{H}px"><div class="g1"></div><div class="g2"></div>'
                f'<div style="position:absolute;left:28px;top:32px;width:364px"><style>h1{{font-size:38px}} p.sub{{font-size:15px}}</style>{text}</div>'
                + phone(shots[0], 136, "left:18px;top:520px;transform:rotate(-6deg)")
                + phone(shots[2], 136, "left:266px;top:520px;transform:rotate(6deg)")
                + phone(shots[1], 160, "left:130px;top:484px;z-index:2")
                + '</div>')
    return f'<html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>', W, H


def render():
    tmp = tempfile.mkdtemp()
    for lang in TXT:
        for mode in THEME:
            for m in (False, True):
                html, W, H = page(lang, mode, m)
                hp = os.path.join(tmp, "h.html"); png = os.path.join(tmp, "h.png")
                open(hp, "w").write(html)
                subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
                                "--default-background-color=00000000", "--force-device-scale-factor=2",
                                f"--screenshot={png}", f"--window-size={W},{H}", f"file://{hp}"],
                               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                name = f"hero{'-m' if m else ''}-{lang}-{mode}.webp"
                subprocess.run(["cwebp", "-quiet", "-q", "88", "-alpha_q", "95", png, "-o", os.path.join(OUT, name)], check=True)
                print(name)


if __name__ == "__main__":
    render()
