"""Certificate + badges in the TECH Learning look (navy #173E63, lime #B1CA3D, bulb, script 'Learning').

Art: assets/cert-bg.jpg (certificate background) and assets/emblems/emblem-1..6 (badge medallions,
6 = gold trophy for the final badge). Text is always added in code, never inside the art.
"""
import base64, html as H, os, shutil, subprocess
import render as R

NAVY, NAVY_DK, LIME, LIME_DK = R.NAVY, R.NAVY_DK, R.LIME, R.LIME_DK
ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

TXT = {
    "ar": {"dir": "rtl", "lang": "ar", "title": "شهادة إتمام", "lead1": "تشهد TECH Learning{org} بأنّ", "with": " بالشراكة مع ",
           "lead2": "قد أتمّ بنجاح جميع دروس ومشروع دورة", "learner": "اسم المتعلّم", "dept": "الإدارة التربوية",
           "seal": "معتمدة", "date": "التاريخ", "no": "رقم الشهادة", "placeholder": "اكتب اسمك الكامل كما تريده على الشهادة",
           "print": "طباعة / حفظ PDF", "locale": "ar-MA", "kicker": "الخطوة الأخيرة", "page": "شهادتك وشاراتك",
           "intro": "مبروك! لقد وصلت إلى نهاية الدورة. اكتب اسمك لتحصل على شهادة الإتمام.",
           "tip": "اكتب اسمك في الحقل أعلى الشهادة، ثم اضغط «طباعة / حفظ PDF» واختر «حفظ بصيغة PDF» واتجاه الورقة أفقي.",
           "badges_h": "شاراتك", "badges_p": "تحصل على شارة عند إنهاء كل درس، وعلى الشارة الذهبية عند إتمام الدورة والمشروع التطبيقي. تظهر الشارات في ملفك الشخصي على المنصة.",
           "font": "Cairo,Tahoma,Arial"},
    "en": {"dir": "ltr", "lang": "en", "title": "Certificate of Completion", "lead1": "TECH Learning{org} certifies that", "with": " and ",
           "lead2": "has successfully completed every lesson and the project of", "learner": "Learner name", "dept": "Academic direction",
           "seal": "Certified", "date": "Date", "no": "Certificate no.", "placeholder": "Type your full name as it should appear",
           "print": "Print / Save as PDF", "locale": "en-GB", "kicker": "Final step", "page": "Your certificate and badges",
           "intro": "Congratulations, you reached the end of the course. Type your name to get your certificate.",
           "tip": "Type your name above the certificate, click \"Print / Save as PDF\", choose \"Save as PDF\" and landscape.",
           "badges_h": "Your badges", "badges_p": "You earn a badge for each lesson, and the gold badge when you finish the course and the project. Badges appear on your profile.",
           "font": "Montserrat,Arial"},
}


def _uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def emblem_for(i, n):
    """Emblem number (1-6) for badge i of n: the last badge is the gold trophy."""
    return 6 if i == n - 1 else (i % 5) + 1


def badge_svg(badge, i, n, size=240, full=False):
    """badge = {"name": local name, "en": English name, "desc": criteria text}."""
    e = emblem_for(i, n)
    ring = "#E8C547" if e == 6 else LIME
    img = (_uri(os.path.join(ASSETS, "emblems", f"emblem-{e}.png"), "image/png") if full
           else _uri(os.path.join(ASSETS, "emblems", f"emblem-{e}-sm.webp"), "image/webp"))
    name = badge["name"]
    fs = 19 if len(name) < 14 else 16 if len(name) < 20 else 13
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 240 300" '
            f'width="{size}" height="{round(size * 300 / 240)}" role="img" aria-label="{H.escape(name)}">'
            f'<image href="{img}" xlink:href="{img}" x="22" y="0" width="196" height="196"/>'
            f'<path d="M8 178h224l-13 18 13 18H8l13-18z" fill="{NAVY_DK}"/>'
            f'<path d="M14 182h212l-10 14 10 14H14l10-14z" fill="{ring}"/>'
            f'<text x="120" y="204" text-anchor="middle" font-family="Cairo,Montserrat,Tahoma,Arial" font-weight="800" font-size="{fs}" fill="{NAVY_DK}">{H.escape(name)}</text>'
            f'<text x="120" y="240" text-anchor="middle" font-family="Montserrat,Arial" font-weight="800" font-size="12" letter-spacing="1.6" fill="{NAVY}">{H.escape(badge.get("en", "").upper())}</text>'
            f'<text x="104" y="268" text-anchor="middle" font-family="Montserrat,Arial" font-weight="800" font-size="11" fill="{NAVY}">TECH</text>'
            f'<text x="146" y="270" text-anchor="middle" font-family="Great Vibes,cursive" font-size="17" fill="{LIME_DK}">Learning</text></svg>')


def css(t):
    f = t["font"]
    return f"""
@page{{size:A4 landscape;margin:0}}
*{{box-sizing:border-box}}
html,body{{margin:0;background:#E9EEF3;font-family:{f},sans-serif}}
.bar{{display:flex;gap:8px;align-items:center;justify-content:center;flex-wrap:wrap;padding:10px;background:{NAVY_DK};direction:{t["dir"]}}}
.bar input{{font:600 15px {f};padding:8px 12px;border-radius:8px;border:0;min-width:220px}}
.bar button{{font:800 14px {f};padding:9px 16px;border-radius:8px;border:0;background:{LIME};color:{NAVY_DK};cursor:pointer}}
.wrap{{padding:12px}}
.cert{{container-type:inline-size;position:relative;width:100%;aspect-ratio:3/2;background:#fff center/100% 100% no-repeat;overflow:hidden;direction:{t["dir"]};color:{NAVY_DK};box-shadow:0 6px 24px rgba(15,43,71,.25)}}
.cert>*{{position:absolute}}
.top{{top:6.5%;left:7%;right:17%;display:flex;justify-content:space-between;align-items:center;direction:ltr}}
.wm{{display:inline-flex;align-items:center;gap:.6cqw;font:800 2.1cqw Montserrat,Arial;color:{NAVY};letter-spacing:.1em}}
.wm svg{{width:2.5cqw;height:auto}}
.wm i{{font:400 3.1cqw/1 "Great Vibes",cursive;color:{LIME_DK};letter-spacing:0}}
.org{{font:700 1.45cqw Montserrat,Arial;color:{NAVY};letter-spacing:.06em}}
.mid{{top:14%;left:9%;right:17%;text-align:center}}
h1{{font:800 {5.2 if t["lang"] == "ar" else 4.2}cqw/1.1 {f};margin:0;color:{NAVY}}}
.en{{font:600 1.3cqw Montserrat,Arial;letter-spacing:.45em;color:{LIME_DK};margin:.5cqw 0 1.4cqw;direction:ltr}}
.lead{{font:600 1.75cqw {f};color:#4A5868;margin:0}}
.name{{display:inline-block;font:800 4.4cqw/1.3 {f};color:{NAVY_DK};margin:.4cqw 0 .6cqw;min-width:55%;padding:0 2cqw .3cqw;border-bottom:.2cqw solid {LIME}}}
.course{{font:800 2.3cqw/1.35 {f};color:{NAVY};margin:.5cqw auto 0;max-width:92%}}
.sig{{bottom:20.5%;width:22%;text-align:center}}
.sig b{{display:block;font:400 2.6cqw/1.1 "Great Vibes",cursive;color:{NAVY};direction:ltr}}
.s1,.l1{{left:17%}} .s2,.l2{{left:61%}}
.lab{{top:81.5%;width:22%;text-align:center;font:700 1.15cqw {f};color:{NAVY}}}
.seal{{left:50%;top:77.6%;transform:translate(-50%,-50%);width:9cqw;text-align:center;color:#fff;font:800 1.15cqw/1.2 {f}}}
.seal svg{{display:block;margin:0 auto .2cqw;width:2.6cqw;height:auto}}
.meta{{left:10%;bottom:8%;font:600 1cqw Montserrat,Cairo,Arial;color:#6B7785;direction:{t["dir"]}}}
@media print{{html,body{{background:#fff}}.bar{{display:none}}.wrap{{padding:0}}.cert{{box-shadow:none;width:297mm;height:198mm;aspect-ratio:auto;margin:6mm auto 0}}}}
"""


def cert_doc(training, lang="ar", org="", prefix="TL", interactive=True, name=None):
    t = TXT[lang]
    name = name or t["learner"]
    bg = _uri(os.path.join(ASSETS, "cert-bg.jpg"), "image/jpeg")
    lead1 = t["lead1"].format(org=(t["with"] + org) if org else "")
    org_short = org.split()[-1] if org else ""
    bar = (f'<div class="bar"><input id="nm" placeholder="{t["placeholder"]}" maxlength="60">'
           f'<button onclick="window.print()">{t["print"]}</button></div>') if interactive else ""
    js = ('<script>var n=document.getElementById("nm"),o=document.getElementById("name"),d=document.getElementById("dt"),k=document.getElementById("id");'
          'function idf(s){var h=0;for(var c=0;c<s.length;c++){h=(h*31+s.charCodeAt(c))>>>0;}return "' + prefix + '-"+h.toString(36).toUpperCase().slice(0,6);}'
          'try{var v=localStorage.getItem("tl_cert_name");if(v){n.value=v;}}catch(e){}'
          'function up(){var v=n.value.trim();o.textContent=v||' + repr(t["learner"]).replace("'", '"') + ';k.textContent=idf(v||"-");try{localStorage.setItem("tl_cert_name",v);}catch(e){}}'
          'n.oninput=up;up();d.textContent=new Date().toLocaleDateString("' + t["locale"] + '",{year:"numeric",month:"long",day:"numeric"});</script>') if interactive else ""
    rlm = "&rlm;" if t["dir"] == "rtl" else ""
    q1, q2 = ("«", "»") if t["dir"] == "rtl" else ("“", "”")
    sig1 = (f'<div class="sig s1"><b>{H.escape(org_short)}</b></div><div class="lab l1">{H.escape(org)}</div>' if org else "")
    return (f'<!doctype html><html dir="{t["dir"]}" lang="{t["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{R.FONTS}'
            f'<title>{t["title"]} - TECH Learning</title><style>{css(t)}</style></head><body>{bar}'
            f'<div class="wrap"><div class="cert" style="background-image:url(\'{bg}\')">'
            f'<div class="top"><span class="wm">{R.bulb(30, NAVY)}<span>TECH</span><i>Learning</i></span><span class="org">{H.escape(org)}</span></div>'
            f'<div class="mid"><h1>{t["title"]}</h1>' + ('<div class="en">CERTIFICATE OF COMPLETION</div>' if lang != "en" else '<div class="en">TECH LEARNING</div>') +
            f'<p class="lead">{H.escape(lead1)}</p><div class="name" id="name">{H.escape(name)}</div>'
            f'<p class="lead">{t["lead2"]}</p><div class="course">{q1}{H.escape(training)}{rlm}{q2}</div></div>'
            f'{sig1}<div class="sig s2"><b>Tech Learning</b></div><div class="lab l2">{t["dept"]}</div>'
            f'<div class="seal">{R.bulb(26, "#fff")}{t["seal"]}</div>'
            f'<div class="meta">{t["date"]}: <span id="dt">{"" if interactive else "—"}</span> &nbsp;·&nbsp; '
            f'{t["no"]}: <span id="id" dir="ltr">{prefix}-XXXXXX</span></div>'
            f'</div></div>{js}</body></html>')


def badges_html(badges):
    n = len(badges)
    cards = "".join(
        f'<div style="text-align:center;background:#fff;border:1px solid #DDE4EC;border-top:5px solid {LIME};border-radius:14px;padding:12px 8px">'
        f'{badge_svg(b, i, n, 132)}<div style="font-size:13.5px;color:#4A5868;margin-top:4px">{H.escape(b.get("desc", ""))}</div></div>'
        for i, b in enumerate(badges))
    return f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:14px 0">{cards}</div>'


def certificate_slide(training, lang="ar", org="", badges=None, prefix="TL"):
    t = TXT[lang]
    cert = R.srcdoc(cert_doc(training, lang, org, prefix), "aspect-ratio:3/2.3", t["title"])
    page = R.lesson_page(t["kicker"], t["page"], t["intro"], [], "graduation celebration success",
                         extra_top=cert + R.block(("tip", t["tip"])))
    if badges:
        extra = R.block(("h", t["badges_h"])) + R.block(("p", t["badges_p"])) + badges_html(badges)
        i = page.rfind('<p class="tl-credit">')
        page = page[:i] + extra + page[i:]
    return page


def find_chrome():
    for p in (os.environ.get("CHROME_PATH", ""),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if p and os.path.exists(p):
            return p
    return shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chrome")


def export(out, training, lang="ar", org="", badges=None, prefix="TL"):
    """Writes badge-N.png/.svg (upload these to the modules) and certificate.html/-sample.pdf/-sample.png."""
    os.makedirs(out, exist_ok=True)
    chrome = find_chrome()

    def shot(src, png=None, pdf=None, w=None, h=None):
        if not chrome:
            return
        url = "file:///" + src.replace("\\", "/").lstrip("/")
        base = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000"]
        if png:
            subprocess.run(base + [f"--window-size={w},{h}", "--default-background-color=00000000", f"--screenshot={png}", url], check=True, capture_output=True)
        if pdf:
            subprocess.run(base + ["--no-pdf-header-footer", f"--print-to-pdf={pdf}", url], check=True, capture_output=True)

    badges = badges or []
    for i, b in enumerate(badges):
        svg = badge_svg(b, i, len(badges), 512, full=True)
        open(os.path.join(out, f"badge-{i + 1}.svg"), "w", encoding="utf-8").write(svg)
        page = os.path.join(out, f"_badge-{i + 1}.html")
        open(page, "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8">{R.FONTS}<style>html,body{{margin:0;background:transparent}}svg{{display:block}}</style></head><body>{svg}</body></html>')
        shot(page, png=os.path.join(out, f"badge-{i + 1}.png"), w=512, h=640)
        os.remove(page)
    open(os.path.join(out, "certificate.html"), "w", encoding="utf-8").write(cert_doc(training, lang, org, prefix))
    sample = os.path.join(out, "_cert-sample.html")
    sample_name = "محمد العلوي" if lang == "ar" else "Alex Martin"
    open(sample, "w", encoding="utf-8").write(cert_doc(training, lang, org, prefix, interactive=False, name=sample_name))
    shot(sample, pdf=os.path.join(out, "certificate-sample.pdf"))
    shot(sample, png=os.path.join(out, "certificate-sample.png"), w=1224, h=840)
    os.remove(sample)
    if not chrome:
        print("!! Chrome/Edge not found: PNG/PDF exports skipped (set CHROME_PATH).")
    print("branding files in", out)
