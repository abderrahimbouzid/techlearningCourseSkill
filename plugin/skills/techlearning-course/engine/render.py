"""Turns course data into branded HTML for Opigno slide activities.

Videos and quizzes live in <iframe srcdoc> so their scripts run no matter how
the Opigno player injects the slide. Lesson pages are plain scoped HTML.
"""
import html, json, random
from lib import pexels

NAVY, NAVY_DK, LIME, LIME_DK, INK, PAPER = "#173E63", "#0F2B47", "#B1CA3D", "#7E9420", "#1D2733", "#F5F8EE"
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;800&family=Cairo:wght@400;600;800&family=Great+Vibes&display=swap">'

BULB = ('<svg viewBox="0 0 64 80" width="{w}" height="{h}" aria-hidden="true"><path d="M32 4C17 4 6 15 6 29c0 9 5 15 9 20 3 4 4 8 4 11h26c0-3 1-7 4-11 4-5 9-11 9-20C58 15 47 4 32 4z" '
        'fill="none" stroke="{n}" stroke-width="5"/><path d="M32 10C20 10 12 19 12 29c0 7 4 12 7 16 3 4 5 9 5 13h16c0-4 2-9 5-13 3-4 7-9 7-16 0-10-8-19-20-19z" fill="none" stroke="#B1CA3D" stroke-width="3.5"/>'
        '<path d="M32 52V22M24 30l8-10 8 10" fill="none" stroke="#B1CA3D" stroke-width="4"/><rect x="20" y="64" width="24" height="4" rx="2" fill="{n}"/><rect x="20" y="70" width="24" height="4" rx="2" fill="{n}"/>'
        '<path d="M25 76a7 4 0 0 0 14 0" fill="none" stroke="{n}" stroke-width="4"/></svg>')


I18N = {
    "en": {"dir": "ltr", "lang": "en", "font": "Montserrat,Arial,sans-serif", "tip": "Tip.", "warn": "Watch out.", "photo": "Photo",
           "video_lesson": "Video lesson", "scenes": "scenes &middot; narrated &middot; captions on",
           "done": "Lesson complete. Continue to the next activity.", "voice": "en", "bcp": "en-US", "ms_per_word": 400,
           "voices": ["Google US English", "Microsoft Aria", "Microsoft Jenny", "Samantha", "Microsoft Guy", "Google UK English Female"],
           "q": "Question {k} of {n}", "ok": "Correct!", "no": "Not quite.", "next": "Next question &rarr;", "see": "See my score",
           "result": "Your result", "retake": "Retake quiz", "letters": "ABCDEF",
           "pass": "Great work! You have mastered this course. Move on to the open question and the hands-on project.",
           "fail": "Review the lessons and try again. You need 70% to move on with confidence."},
    "ar": {"dir": "rtl", "lang": "ar", "font": "Cairo,Tahoma,Arial,sans-serif", "tip": "نصيحة:", "warn": "انتبه:", "photo": "صورة",
           "video_lesson": "درس فيديو", "scenes": "مشاهد &middot; تعليق صوتي &middot; ترجمة نصية",
           "done": "انتهى الدرس. انتقل إلى النشاط التالي.", "voice": "ar", "bcp": "ar-SA", "ms_per_word": 480,
           "voices": ["Microsoft Hamed", "Microsoft Zariyah", "Microsoft Salma", "Microsoft Shakir", "Microsoft Naayf", "Microsoft Hoda", "Maged", "Google"],
           "q": "السؤال {k} من {n}", "ok": "إجابة صحيحة!", "no": "ليس تماماً.", "next": "السؤال التالي &larr;", "see": "اعرض نتيجتي",
           "result": "نتيجتك", "retake": "أعد الاختبار", "letters": "أبجدهو",
           "pass": "عمل رائع! لقد أتقنت هذه الدورة. انتقل الآن إلى السؤال الكتابي ثم المشروع التطبيقي.",
           "fail": "راجع الدروس ثم حاول مجدداً. تحتاج إلى 70% لتنتقل بثقة."},
}
T = I18N["en"]


def set_lang(code):
    global T
    T = I18N[code]


def bulb(w=28, navy=NAVY):
    return BULB.format(w=w, h=int(w * 1.25), n=navy)


def wordmark(dark=False):
    tech = "#fff" if dark else NAVY
    return (f'<span class="tl-wm">{bulb(26, "#fff" if dark else NAVY)}<b style="color:{tech}">TECH</b>'
            f'<i>Learning</i></span>')


def esc(s):
    return html.escape(s, quote=True)


def srcdoc(doc, height_css, title):
    """Wrap a full HTML document in an iframe that works inside Drupal's filters."""
    attr = esc(doc).replace("\n", "&#10;")
    return (f'<div style="position:relative;width:100%;{height_css};border-radius:14px;overflow:hidden;'
            f'box-shadow:0 8px 28px rgba(15,43,71,.25);margin:0 0 18px">'
            f'<iframe title="{esc(title)}" srcdoc="{attr}" allow="autoplay; fullscreen" allowfullscreen '
            f'style="position:absolute;inset:0;width:100%;height:100%;border:0"></iframe></div>')


def credit(img):
    return (f'<p class="tl-credit">{T["photo"]}: <a href="{esc(img["link"])}" target="_blank" rel="noopener">'
            f'{esc(img["by"])}</a> / Pexels</p>')


# ---------------------------------------------------------------- lesson page
SLIDE_CSS = f"""
.tl-s{{font-family:Montserrat,Arial,sans-serif;color:{INK};line-height:1.6;font-size:16px;max-width:980px;margin:0 auto}}
.tl-s *{{box-sizing:border-box}}
.tl-hero{{position:relative;border-radius:16px;overflow:hidden;min-height:220px;background:{NAVY} center/cover no-repeat;display:flex;align-items:flex-end}}
.tl-hero:before{{content:"";position:absolute;inset:0;background:linear-gradient(100deg,rgba(15,43,71,.95) 0%,rgba(23,62,99,.8) 55%,rgba(23,62,99,.25) 100%)}}
.tl-hero>div{{position:relative;padding:26px 28px;color:#fff;width:100%}}
.tl-kicker{{display:inline-block;background:{LIME};color:{NAVY_DK};font-weight:800;font-size:12px;letter-spacing:.08em;text-transform:uppercase;padding:4px 10px;border-radius:99px}}
.tl-hero h2{{font:800 30px/1.2 Montserrat,Arial,sans-serif;color:#fff;margin:12px 0 4px}}
.tl-hero p{{margin:0;color:#DCE6F0;max-width:620px}}
.tl-wm{{direction:ltr;display:inline-flex;align-items:center;gap:6px;font-weight:800;letter-spacing:.04em}}
.tl-wm i{{font:400 26px/1 "Great Vibes",cursive;color:{LIME};letter-spacing:0;margin-left:2px}}
.tl-hero .tl-wm{{position:absolute;top:18px;right:22px}}
.tl-s[dir=rtl] .tl-hero .tl-wm{{right:auto;left:22px}}
.tl-body{{padding:22px 4px 4px}}
.tl-body h3{{font:800 20px/1.3 Montserrat,Arial,sans-serif;color:{NAVY};margin:26px 0 10px;padding-inline-start:12px;border-inline-start:5px solid {LIME}}}
.tl-body ul{{padding:0;list-style:none}}
.tl-body ul li{{position:relative;padding-inline-start:26px;margin:8px 0}}
.tl-body ul li:before{{content:"";position:absolute;inset-inline-start:4px;top:.55em;width:10px;height:10px;border-radius:3px;background:{LIME}}}
.tl-steps{{counter-reset:s;padding:0;list-style:none}}
.tl-steps li{{counter-increment:s;position:relative;padding:10px 12px;padding-inline-start:52px;margin:10px 0;background:{PAPER};border-radius:10px}}
.tl-steps li:before{{content:counter(s);position:absolute;inset-inline-start:12px;top:9px;width:28px;height:28px;border-radius:50%;background:{NAVY};color:#fff;font-weight:800;text-align:center;line-height:28px;font-size:14px}}
.tl-tip,.tl-warn{{border-radius:12px;padding:14px 16px;margin:16px 0}}
.tl-tip{{background:{PAPER};border-inline-start:6px solid {LIME}}}
.tl-warn{{background:#FFF6E5;border-inline-start:6px solid #E0A100}}
.tl-tip b:first-child,.tl-warn b:first-child{{color:{NAVY}}}
.tl-code{{background:{NAVY_DK};color:#E8F0D0;border-radius:12px;padding:16px 18px;overflow:auto;font:13.5px/1.55 Consolas,Menlo,monospace;white-space:pre;margin:14px 0;direction:ltr;text-align:left}}
.tl-prompt{{background:#fff;border:2px dashed {NAVY};border-radius:12px;padding:14px 18px;margin:14px 0;font-size:15px;line-height:1.75}}
.tl-prompt .tl-code-l{{color:{LIME_DK}}}
.tl-code-l{{display:block;font:700 11px Montserrat,Arial;color:{LIME};letter-spacing:.08em;text-transform:uppercase;margin-bottom:8px}}
.tl-body code{{background:#E9EEF4;color:{NAVY_DK};padding:1px 6px;border-radius:5px;font-size:.9em;direction:ltr;unicode-bidi:isolate}}
.tl-flow{{display:flex;flex-wrap:wrap;align-items:stretch;gap:0;margin:16px 0}}
.tl-node{{flex:1 1 130px;background:#fff;border:2px solid {NAVY};border-radius:12px;padding:10px 12px;text-align:center;min-width:120px}}
.tl-node b{{display:block;color:{NAVY};font-size:14px}}
.tl-node span{{font-size:12.5px;color:#4A5868}}
.tl-arrow{{flex:0 0 26px;align-self:center;text-align:center;color:{LIME_DK};font-weight:800;font-size:20px}}
.tl-cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:14px 0}}
.tl-card{{background:#fff;border:1px solid #DDE4EC;border-top:5px solid {LIME};border-radius:12px;padding:14px}}
.tl-card b{{display:block;color:{NAVY};margin-bottom:4px}}
.tl-card span{{font-size:14.5px}}
.tl-table{{width:100%;border-collapse:collapse;margin:14px 0;font-size:14.5px}}
.tl-table th{{background:{NAVY};color:#fff;text-align:start;padding:9px 10px}}
.tl-table td{{padding:9px 10px;border-bottom:1px solid #DDE4EC;vertical-align:top}}
.tl-table tr:nth-child(even) td{{background:{PAPER}}}
.tl-credit{{font-size:12px;color:#6B7785;text-align:end;margin:18px 0 0}}
.tl-credit a{{color:#6B7785}}
.tl-s[dir=rtl],.tl-s[dir=rtl] .tl-hero h2,.tl-s[dir=rtl] .tl-body h3,.tl-s[dir=rtl] .tl-code-l{{font-family:Cairo,Tahoma,Arial,sans-serif}}
.tl-s[dir=rtl] .tl-hero:before{{background:linear-gradient(260deg,rgba(15,43,71,.95) 0%,rgba(23,62,99,.8) 55%,rgba(23,62,99,.25) 100%)}}
.tl-s[dir=rtl] .tl-kicker{{letter-spacing:0}}
.tl-s[dir=rtl] .tl-arrow{{transform:scaleX(-1)}}
@media (max-width:600px){{.tl-hero h2{{font-size:23px}}.tl-hero .tl-wm{{display:none}}.tl-s .tl-arrow{{transform:rotate(90deg);flex-basis:100%}}}}
"""


def block(b):
    k = b[0]
    if k == "h":
        return f"<h3>{b[1]}</h3>"
    if k == "p":
        return f"<p>{b[1]}</p>"
    if k == "ul":
        return "<ul>" + "".join(f"<li>{i}</li>" for i in b[1]) + "</ul>"
    if k == "steps":
        return '<ol class="tl-steps">' + "".join(f"<li>{i}</li>" for i in b[1]) + "</ol>"
    if k == "tip":
        return f'<div class="tl-tip"><b>{T["tip"]}</b> {b[1]}</div>'
    if k == "warn":
        return f'<div class="tl-warn"><b>{T["warn"]}</b> {b[1]}</div>'
    if k == "code":
        label = f'<span class="tl-code-l">{esc(b[2])}</span>' if len(b) > 2 else ""
        return f'<div class="tl-code">{label}{esc(b[1]).replace(chr(10), "&#10;")}</div>'
    if k == "prompt":
        label = f'<span class="tl-code-l">{esc(b[2])}</span>' if len(b) > 2 else ""
        return f'<div class="tl-prompt">{label}{esc(b[1]).replace(chr(10), "<br>")}</div>'
    if k == "flow":
        parts = []
        for i, (t, d) in enumerate(b[1]):
            if i:
                parts.append('<div class="tl-arrow">&#10140;</div>')
            parts.append(f'<div class="tl-node"><b>{t}</b><span>{d}</span></div>')
        return '<div class="tl-flow">' + "".join(parts) + "</div>"
    if k == "cards":
        return '<div class="tl-cards">' + "".join(
            f'<div class="tl-card"><b>{t}</b><span>{d}</span></div>' for t, d in b[1]) + "</div>"
    if k == "table":
        head = "".join(f"<th>{h}</th>" for h in b[1])
        rows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in b[2])
        return f'<table class="tl-table"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'
    raise ValueError(k)


def lesson_page(kicker, title, intro, blocks, image_query, extra_top=""):
    img = pexels(image_query)
    out = (f'{FONTS}<style>{SLIDE_CSS}</style><div class="tl-s" dir="{T["dir"]}" lang="{T["lang"]}">'
           f'<div class="tl-hero" style="background-image:url(\'{esc(img["url"])}\')"><div>{wordmark(True)}'
           f'<span class="tl-kicker">{kicker}</span><h2>{title}</h2><p>{intro}</p></div></div>'
           f'<div class="tl-body">{extra_top}{"".join(block(b) for b in blocks)}{credit(img)}</div></div>')
    return " ".join(out.split("\n"))


# ---------------------------------------------------------------- video player
PLAYER = r"""<!doctype html><html dir="__DIR__" lang="__LANG__"><head><meta charset="utf-8">__FONTS__<style>
*{box-sizing:border-box}html,body{margin:0;height:100%;overflow:hidden;background:#0F2B47;font-family:__FONT__;color:#fff}
#st{position:absolute;inset:0;container-type:size}
.sc{position:absolute;inset:0;padding:7cqh 7cqw 20cqh;display:none;flex-direction:column;justify-content:center}
.sc.on{display:flex}
.bg{position:absolute;inset:0;background-size:cover;background-position:center;opacity:.28;animation:kb 30s linear forwards}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.12)}}
.glow{position:absolute;width:60cqw;height:60cqw;border-radius:50%;right:-20cqw;top:-25cqw;background:radial-gradient(circle,rgba(177,202,61,.25),transparent 65%)}
.wm{direction:ltr;position:absolute;top:4cqh;left:4cqw;display:flex;font-family:Montserrat,Arial,sans-serif;align-items:center;gap:.8cqw;font-weight:800;font-size:2.4cqw;letter-spacing:.06em;z-index:3}
.wm i{font:400 3.4cqw/1 "Great Vibes",cursive;color:#B1CA3D;letter-spacing:0}
h1{font-size:5.4cqw;line-height:1.12;margin:0 0 2cqh;font-weight:800;position:relative}
h2{font-size:3.9cqw;margin:0 0 3.5cqh;font-weight:800;position:relative}
h2:after{content:"";display:block;width:8cqw;height:.7cqh;background:#B1CA3D;border-radius:9px;margin-top:1.6cqh}
.sub{font-size:2.3cqw;color:#CFE0A0;position:relative;max-width:70cqw}
.tag{display:inline-block;background:#B1CA3D;color:#0F2B47;font-weight:800;font-size:1.5cqw;padding:.8cqh 1.4cqw;border-radius:99px;letter-spacing:.1em;text-transform:uppercase;margin-bottom:2.5cqh;position:relative;width:max-content}
.in{opacity:0;transform:translateY(3cqh);animation:up .7s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes up{to{opacity:1;transform:none}}
ul{list-style:none;margin:0;padding:0;position:relative}
li{font-size:2.5cqw;margin:1.6cqh 0;padding-inline-start:4cqw;position:relative;line-height:1.35}
li:before{content:"";position:absolute;inset-inline-start:.6cqw;top:.9cqh;width:1.6cqw;height:1.6cqw;border-radius:.4cqw;background:#B1CA3D}
.flow{display:flex;align-items:center;gap:0;position:relative;flex-wrap:nowrap}
.node{flex:1;background:#fff;color:#173E63;border-radius:1.4cqw;padding:2.6cqh 1.2cqw;text-align:center;box-shadow:0 1cqh 3cqh rgba(0,0,0,.3);border-bottom:.8cqh solid #B1CA3D}
.node b{display:block;font-size:2.1cqw}.node span{display:block;font-size:1.45cqw;color:#4A5868;margin-top:.6cqh}
.wire{flex:0 0 4cqw;height:.6cqh;background:rgba(177,202,61,.35);position:relative;overflow:hidden}
.wire:after{content:"";position:absolute;top:0;left:-40%;width:40%;height:100%;background:#B1CA3D;animation:run 1.2s linear infinite}
@keyframes run{to{left:100%}}
[dir=rtl] .wire:after{left:auto;right:-40%;animation-name:runr}
@keyframes runr{to{right:100%}}
[dir=rtl] .tag{letter-spacing:0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(20cqw,1fr));gap:2cqw;position:relative}
.card{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);border-top:.8cqh solid #B1CA3D;border-radius:1.4cqw;padding:2.4cqh 1.6cqw}
.card b{display:block;font-size:2.1cqw;margin-bottom:1cqh}.card span{font-size:1.65cqw;color:#D9E3EE;line-height:1.4}
pre{background:#081C30;border:1px solid rgba(177,202,61,.4);border-radius:1.2cqw;padding:2.6cqh 2cqw;font:1.65cqw/1.5 Consolas,Menlo,monospace;color:#E8F0D0;margin:0;position:relative;white-space:pre;overflow:hidden;direction:ltr;text-align:left}
.big{font-size:9cqw;font-weight:800;color:#B1CA3D;line-height:1;position:relative}
#cap{position:absolute;left:4cqw;right:4cqw;bottom:9cqh;text-align:center;font-size:1.9cqw;line-height:1.4;color:#fff;text-shadow:0 1px 4px #000;min-height:5cqh;z-index:4}
#cap span{background:rgba(8,28,48,.72);padding:.4cqh 1cqw;border-radius:.6cqw;box-decoration-break:clone;-webkit-box-decoration-break:clone}
#bar{direction:ltr;position:absolute;left:0;right:0;bottom:0;height:7.5cqh;background:rgba(8,28,48,.92);display:flex;align-items:center;gap:1.4cqw;padding:0 2cqw;z-index:5}
#bar button{background:none;border:0;color:#fff;font-size:2.4cqw;cursor:pointer;padding:.4cqh .8cqw;border-radius:.6cqw;line-height:1}
#bar button:hover,#bar button:focus-visible{background:rgba(177,202,61,.25);outline:none}
#prog{flex:1;display:flex;gap:.5cqw}
#prog div{flex:1;height:.8cqh;border-radius:9px;background:rgba(255,255,255,.2);overflow:hidden;cursor:pointer}
#prog div i{display:block;height:100%;width:0;background:#B1CA3D}
#cnt{font-size:1.5cqw;color:#CFD9E3;min-width:6cqw;text-align:right}
#start{position:absolute;inset:0;z-index:9;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#0F2B47 center/cover;cursor:pointer;text-align:center;padding:0 8cqw}
#start:before{content:"";position:absolute;inset:0;background:linear-gradient(160deg,rgba(15,43,71,.93),rgba(23,62,99,.75))}
#start>*{position:relative}
#play{width:13cqw;height:13cqw;border-radius:50%;background:#B1CA3D;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 0 rgba(177,202,61,.6);animation:pulse 2s infinite;margin:3cqh 0}
#play:after{content:"";border-style:solid;border-width:2.6cqw 0 2.6cqw 4.2cqw;border-color:transparent transparent transparent #0F2B47;margin-left:1cqw}
@keyframes pulse{70%{box-shadow:0 0 0 3cqw rgba(177,202,61,0)}100%{box-shadow:0 0 0 0 rgba(177,202,61,0)}}
#start h1{font-size:4.4cqw}#start p{font-size:1.9cqw;color:#CFE0A0;margin:0}
</style></head><body><div id="st"></div>
<script>
var D=__DATA__;
var st=document.getElementById("st"),i=0,playing=false,muted=false,timer=null,tick=null,t0=0,dur=1,voice=null;
function h(s){var d=document.createElement("div");d.textContent=s;return d.innerHTML;}
function wm(){return '<div class="wm">'+D.bulb+'<span>TECH</span><i>Learning</i></div>';}
function scene(s,n){
 var x='<div class="bg" style="background-image:url('+D.img+')"></div><div class="glow"></div>'+wm();
 var d=0;function a(){d+=0.18;return ' class="in" style="animation-delay:'+d.toFixed(2)+'s"';}
 if(s.t=="title"){x+='<span class="tag in">'+h(D.kicker)+'</span><h1'+a()+'>'+h(s.h)+'</h1><div class="sub in" style="animation-delay:.5s">'+h(s.sub||"")+'</div>';}
 else{x+='<h2 class="in">'+h(s.h)+'</h2>';}
 if(s.t=="bullets"){x+='<ul>';s.items.forEach(function(it){x+='<li'+a()+'>'+h(it)+'</li>';});x+='</ul>';}
 if(s.t=="flow"){x+='<div class="flow">';s.nodes.forEach(function(nd,k){if(k)x+='<div class="wire in" style="animation-delay:'+(0.25+k*0.35).toFixed(2)+'s"></div>';x+='<div class="node in" style="animation-delay:'+(0.2+k*0.35).toFixed(2)+'s"><b>'+h(nd[0])+'</b><span>'+h(nd[1])+'</span></div>';});x+='</div>';}
 if(s.t=="cards"){x+='<div class="cards">';s.items.forEach(function(c){x+='<div class="card"'+a().replace(' class="in"',' class="card in"')+'><b>'+h(c[0])+'</b><span>'+h(c[1])+'</span></div>';});x+='</div>';}
 if(s.t=="code"){x+='<pre class="in" style="animation-delay:.3s">'+h(s.code)+'</pre>';}
 if(s.t=="big"){x+='<div class="big in" style="animation-delay:.3s">'+h(s.big)+'</div><div class="sub in" style="animation-delay:.6s;margin-top:3cqh">'+h(s.sub||"")+'</div>';}
 x=x.replace('<div class="card" class="card in"','<div class="card in"');
 return '<div class="sc" id="s'+n+'">'+x+'</div>';
}
var html='';D.scenes.forEach(function(s,n){html+=scene(s,n);});
html+='<div id="cap"></div><div id="bar"><button id="bp" aria-label="Previous">&#9198;</button><button id="pp" aria-label="Play or pause">&#9654;</button><button id="bn" aria-label="Next">&#9197;</button><div id="prog"></div><button id="mu" aria-label="Mute narration">&#128266;</button><button id="fs" aria-label="Full screen">&#x26F6;</button><span id="cnt"></span></div>';
html+='<div id="start" style="background-image:url('+D.img+')">'+wm().replace('class="wm"','class="wm" style="position:absolute"')+'<span class="tag">'+D.ui.video_lesson+'</span><h1>'+h(D.title)+'</h1><div id="play" role="button" aria-label="Play video"></div><p>'+D.scenes.length+' '+D.ui.scenes+'</p></div>';
st.innerHTML=html;
var prog=document.getElementById("prog");D.scenes.forEach(function(s,n){var b=document.createElement("div");b.innerHTML="<i></i>";b.onclick=function(){go(n,true);};prog.appendChild(b);});
function pickVoice(){var vs=speechSynthesis.getVoices().filter(function(v){return v.lang.toLowerCase().indexOf(D.ui.voice)==0;});var pref=D.ui.voices;for(var k=0;k<pref.length;k++){for(var j=0;j<vs.length;j++){if(vs[j].name.indexOf(pref[k])==0)return vs[j];}}return vs[0]||null;}
var hasTTS=("speechSynthesis" in window);if(hasTTS){voice=pickVoice();speechSynthesis.onvoiceschanged=function(){voice=pickVoice();};}
function cap(t){document.getElementById("cap").innerHTML=t?'<span>'+h(t)+'</span>':'';}
function bars(){var bs=prog.children;for(var k=0;k<bs.length;k++){var w=k<i?100:(k>i?0:Math.min(100,(Date.now()-t0)/dur*100));bs[k].firstChild.style.width=w+"%";}document.getElementById("cnt").textContent=(i+1)+" / "+D.scenes.length;}
var au=null;
function stopAll(){clearTimeout(timer);clearInterval(tick);if(hasTTS)speechSynthesis.cancel();if(au){au.onended=null;au.pause();au=null;}}
function next(){if(i<D.scenes.length-1){go(i+1,false);}else{playing=false;document.getElementById("pp").innerHTML="&#8635;";clearInterval(tick);t0=Date.now()-dur;bars();cap(D.ui.done);}}
var tok=0;
function go(n,user){stopAll();tok++;var my=tok;st.querySelectorAll(".sc.on").forEach(function(o){o.classList.remove("on");});i=n;var el=document.getElementById("s"+i);var c=el.cloneNode(true);el.parentNode.replaceChild(c,el);c.classList.add("on");
 var say=D.scenes[i].say;cap(say);dur=Math.max(4000,say.split(/\s+/).length*D.ui.ms_per_word);t0=Date.now();bars();
 if(!playing)return;tick=setInterval(bars,200);
 if(D.audio&&D.audio[i]&&!muted){au=new Audio(D.audio[i]);var a1=au;a1.onloadedmetadata=function(){if(a1==au&&isFinite(a1.duration)){dur=a1.duration*1000;t0=Date.now();}};a1.onended=function(){if(my!=tok)return;timer=setTimeout(next,700);};a1.play().catch(function(){if(my==tok)timer=setTimeout(next,dur+800);});timer=setTimeout(function(){if(my==tok&&a1.paused&&a1.currentTime==0)next();},dur*3+8000);}
 else if(hasTTS&&!muted&&voice!==undefined){var u=new SpeechSynthesisUtterance(say);if(voice)u.voice=voice;u.lang=D.ui.bcp;u.rate=1;var done=false;u.onend=function(){if(done||my!=tok)return;done=true;clearTimeout(timer);timer=setTimeout(next,900);};u.onerror=function(){if(!done&&my==tok){done=true;timer=setTimeout(next,dur);}};speechSynthesis.speak(u);timer=setTimeout(function(){if(!done){done=true;next();}},dur*2.2+4000);}
 else{timer=setTimeout(next,dur+800);}}
function play(){playing=true;document.getElementById("pp").innerHTML="&#10074;&#10074;";if(i==D.scenes.length-1&&Date.now()-t0>=dur){i=0;}go(i,false);}
function pause(){playing=false;stopAll();document.getElementById("pp").innerHTML="&#9654;";}
document.getElementById("start").onclick=function(){this.remove();play();};
document.getElementById("pp").onclick=function(){playing?pause():play();};
document.getElementById("bn").onclick=function(){if(i<D.scenes.length-1)go(i+1,true);};
document.getElementById("bp").onclick=function(){if(i>0)go(i-1,true);};
document.getElementById("mu").onclick=function(){muted=!muted;this.innerHTML=muted?"&#128263;":"&#128266;";if(playing)go(i,true);};
document.getElementById("fs").onclick=function(){var r=document.documentElement;if(document.fullscreenElement)document.exitFullscreen();else if(r.requestFullscreen)r.requestFullscreen();};
document.addEventListener("keydown",function(e){if(e.key==" "){e.preventDefault();document.getElementById("start")?document.getElementById("start").click():(playing?pause():play());}if(e.key=="ArrowRight")document.getElementById("bn").click();if(e.key=="ArrowLeft")document.getElementById("bp").click();});
go(0,false);
</script></body></html>"""


def video(kicker, title, scenes, image_query, audio=None):
    img = pexels(image_query)
    data = {"kicker": kicker, "title": title, "scenes": scenes, "img": img["url"], "bulb": bulb(30, "#fff")}
    if audio:
        data["audio"] = audio
    data["ui"] = T
    doc = PLAYER.replace("__DIR__", T["dir"]).replace("__LANG__", T["lang"]).replace("__FONT__", T["font"]).replace("__FONTS__", FONTS).replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    return srcdoc(doc, "aspect-ratio:16/9", "Video: " + title)


# ---------------------------------------------------------------- quiz player
QUIZ = r"""<!doctype html><html dir="__DIR__" lang="__LANG__"><head><meta charset="utf-8">__FONTS__<style>
*{box-sizing:border-box}body{margin:0;font-family:__FONT__;background:#F5F8EE;color:#1D2733;min-height:100vh}
header{background:#173E63;color:#fff;padding:16px 22px;display:flex;align-items:center;gap:12px}
header .wm{direction:ltr;font-family:Montserrat,Arial,sans-serif;display:flex;align-items:center;gap:6px;font-weight:800;letter-spacing:.05em}header .wm i{font:400 24px/1 "Great Vibes",cursive;color:#B1CA3D;letter-spacing:0}
header h1{font-size:16px;margin:0;margin-inline-start:auto;font-weight:600;color:#DCE6F0;text-align:end}
#meter{height:6px;background:#DDE4EC}#meter i{display:block;height:100%;background:#B1CA3D;width:0;transition:width .4s}
main{padding:22px;max-width:760px;margin:0 auto}
.n{font-size:12px;font-weight:800;letter-spacing:.1em;color:#7E9420;text-transform:uppercase}
h2{font-size:20px;color:#173E63;margin:6px 0 16px;line-height:1.35}
.opt{display:block;width:100%;text-align:start;background:#fff;border:2px solid #DDE4EC;border-radius:12px;padding:13px 16px;margin:9px 0;font:600 15px/1.4 __FONT__;color:#1D2733;cursor:pointer;transition:border-color .2s,transform .1s}
.opt:hover:not(:disabled),.opt:focus-visible{border-color:#173E63;outline:none}
.opt:active:not(:disabled){transform:scale(.99)}
.opt.ok{border-color:#7E9420;background:#EEF5D6}.opt.no{border-color:#C0392B;background:#FBEAEA}
.opt:disabled{cursor:default}
.fb{border-radius:12px;padding:12px 16px;margin-top:14px;font-size:14.5px;line-height:1.5;display:none}
.fb.ok{display:block;background:#EEF5D6;border-inline-start:6px solid #7E9420}.fb.no{display:block;background:#FBEAEA;border-inline-start:6px solid #C0392B}
.go{margin-top:18px;background:#173E63;color:#fff;border:0;border-radius:99px;padding:12px 26px;font:800 14px __FONT__;cursor:pointer;display:none}
.go:hover,.go:focus-visible{background:#0F2B47;outline:3px solid #B1CA3D}
.score{text-align:center;padding:20px 0}.score .big{font-size:64px;font-weight:800;color:#173E63}.score .big span{color:#7E9420}
.score p{font-size:16px}
</style></head><body><header><div class="wm">__BULB__<span>TECH</span><i>Learning</i></div><h1 id="t"></h1></header><div id="meter"><i></i></div><main id="m"></main>
<script>
var Q=__DATA__,k=0,score=0;
function h(s){var d=document.createElement("div");d.textContent=s;return d.innerHTML;}
document.getElementById("t").textContent=Q.title;
function show(){var q=Q.qs[k],m=document.getElementById("m");document.querySelector("#meter i").style.width=(k/Q.qs.length*100)+"%";
 var x='<div class="n">'+Q.ui.q.replace("{k}",k+1).replace("{n}",Q.qs.length)+'</div><h2>'+h(q.q)+'</h2>';
 q.o.forEach(function(o,j){x+='<button class="opt" data-j="'+j+'">'+Q.ui.letters.charAt(j)+'. '+h(o)+'</button>';});
 x+='<div class="fb" role="status"></div><button class="go">'+(k<Q.qs.length-1?Q.ui.next:Q.ui.see)+'</button>';m.innerHTML=x;
 m.querySelectorAll(".opt").forEach(function(b){b.onclick=function(){var j=+b.dataset.j,ok=j==q.a;if(ok)score++;
  m.querySelectorAll(".opt").forEach(function(c){c.disabled=true;if(+c.dataset.j==q.a)c.classList.add("ok");});if(!ok)b.classList.add("no");
  var f=m.querySelector(".fb");f.className="fb "+(ok?"ok":"no");f.innerHTML="<b>"+(ok?Q.ui.ok:Q.ui.no)+"</b> "+h(q.e);m.querySelector(".go").style.display="inline-block";m.querySelector(".go").focus();};});
 m.querySelector(".go").onclick=function(){k++;k<Q.qs.length?show():end();};}
function end(){document.querySelector("#meter i").style.width="100%";var p=Math.round(score/Q.qs.length*100),pass=p>=70;
 document.getElementById("m").innerHTML='<div class="score"><div class="n">'+Q.ui.result+'</div><div class="big">'+score+'<span>/'+Q.qs.length+'</span></div><p>'+(pass?Q.ui.pass:Q.ui.fail)+'</p><button class="go" style="display:inline-block" id="r">'+Q.ui.retake+'</button></div>';
 document.getElementById("r").onclick=function(){k=0;score=0;show();};}
show();
</script></body></html>"""


def quiz(title, qs):
    shuffled = []
    for q in qs:
        order = list(range(len(q["o"])))
        random.Random(q["q"]).shuffle(order)  # stable per question, so rebuilds don't change answers
        shuffled.append({**q, "o": [q["o"][j] for j in order], "a": order.index(q["a"])})
    data = {"title": title, "qs": shuffled, "ui": T}
    doc = (QUIZ.replace("__DIR__", T["dir"]).replace("__LANG__", T["lang"]).replace("__FONT__", T["font"]).replace("__FONTS__", FONTS).replace("__BULB__", bulb(24, "#fff"))
           .replace("__DATA__", json.dumps(data).replace("</", "<\\/")))
    return srcdoc(doc, "height:600px", "Quiz: " + title)
