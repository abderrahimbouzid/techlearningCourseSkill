"""Build a TECH Learning course from a course file and (optionally) push it to the Opigno site.

  python build.py <course.py>                 render previews into <course dir>/out_<name>/
  python build.py <course.py> --push          render + create/update the training on the site
  python build.py <course.py> --branding      export badge PNGs + certificate PDF into <course dir>/branding_<name>/
  python build.py <course.py> --narration     write <course dir>/narration_<name>.json (scripts for the voice step)

A course file defines META, WELCOME and COURSES (see examples/). State (site ids) is kept in
<course dir>/<name>.state.json so --push can be re-run safely: it only creates what is missing
and refreshes every slide.
"""
import base64, importlib.util, json, os, sys

COURSE_FILE = os.path.abspath(sys.argv[1])
COURSE_DIR = os.path.dirname(COURSE_FILE)
NAME = os.path.splitext(os.path.basename(COURSE_FILE))[0]
os.environ["COURSE_DIR"] = COURSE_DIR
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import render as R  # noqa: E402
import branding  # noqa: E402
from lib import mcp  # noqa: E402

spec = importlib.util.spec_from_file_location(NAME, COURSE_FILE)
course_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(course_mod)
META, WELCOME, COURSES = course_mod.META, course_mod.WELCOME, course_mod.COURSES
LANG = META.get("lang", "en")
R.set_lang(LANG)

LABELS = {
    "en": {"welcome_module": "Welcome", "welcome": "Welcome", "lesson": "Lesson {p}", "video_kicker": "{l} &middot; Video",
           "video_title": "{p} Video: {t}", "page_title": "{p} {t}", "press_play": "Press play: narrated video with captions.",
           "quiz_kicker": "Course {n} quiz", "quiz_h": "Check your knowledge",
           "quiz_intro": "Answer each question to get instant feedback. Aim for at least 70%, and retake it as often as you like.",
           "mod_lesson": "Lesson {n}.{li} - {t}", "mod_quiz": "Quiz - Course {n}", "mod_project": "Hands-on project - Course {n}",
           "act_quiz": "Course {n} - Interactive quiz", "act_open": "Course {n} - Written question", "act_project": "Course {n} - Hands-on project",
           "mod_cert": "Certificate", "act_cert": "Your certificate and badges", "welcome_titles": ["Welcome video", "How this program works"]},
    "ar": {"welcome_module": "مرحباً بك", "welcome": "مرحباً بك", "lesson": "الدرس {p}", "video_kicker": "{l} &middot; فيديو",
           "video_title": "{p} فيديو: {t}", "page_title": "{p} {t}", "press_play": "اضغط على زر التشغيل: فيديو بتعليق صوتي وترجمة نصية.",
           "quiz_kicker": "اختبار الدورة {n}", "quiz_h": "اختبر معارفك",
           "quiz_intro": "أجب عن كل سؤال لتحصل على تصحيح فوري. اهدف إلى 70% على الأقل، ويمكنك إعادة الاختبار متى شئت.",
           "mod_lesson": "الدرس {n}.{li} - {t}", "mod_quiz": "اختبار - الدورة {n}", "mod_project": "مشروع تطبيقي - الدورة {n}",
           "act_quiz": "الدورة {n} - اختبار تفاعلي", "act_open": "الدورة {n} - سؤال كتابي", "act_project": "الدورة {n} - مشروع تطبيقي",
           "mod_cert": "شهادة الإتمام", "act_cert": "شهادتك وشاراتك", "welcome_titles": ["فيديو الترحيب", "كيف تعمل هذه الدورة"]},
}
L = dict(LABELS[LANG], **META.get("labels", {}))
OUT = os.path.join(COURSE_DIR, f"out_{NAME}")
STATE = os.path.join(COURSE_DIR, f"{NAME}.state.json")
AUDIO = os.path.join(COURSE_DIR, META.get("audio_dir", f"audio_{NAME}"))


def audio_for(prefix):
    """Per-scene narration clips (audio_<name>/<prefix>/01.mp3 ...) as data URIs, if they exist."""
    d = os.path.join(AUDIO, prefix)
    if not os.path.isdir(d):
        return None
    files = sorted(f for f in os.listdir(d) if f.endswith(".mp3"))
    return ["data:audio/mpeg;base64," + base64.b64encode(open(os.path.join(d, f), "rb").read()).decode() for f in files] or None


def video_block(label, lesson, prefix):
    """A lesson's video: an uploaded MP4 (lesson["mp4"], e.g. a Lemo-Opuscar film) or the animated narrated player."""
    if lesson.get("mp4"):
        src = R.esc(lesson["mp4"])
        return (f'<div style="border-radius:14px;overflow:hidden;box-shadow:0 8px 28px rgba(15,43,71,.25);margin:0 0 18px;background:#000">'
                f'<video controls playsinline preload="metadata" style="display:block;width:100%;aspect-ratio:16/9" src="{src}"></video></div>')
    return R.video(label, lesson["title"], lesson["video"], lesson["query"], audio_for(prefix))


def lesson_activities(prefix, lesson):
    label = L["welcome"] if prefix == "0" else L["lesson"].format(p=prefix)
    acts = [(L["video_title"].format(p=prefix, t=lesson["title"]),
             R.lesson_page(L["video_kicker"].format(l=label), lesson["title"], L["press_play"],
                           [], lesson["query"], extra_top=video_block(label, lesson, prefix)))]
    for p in lesson["pages"]:
        acts.append((L["page_title"].format(p=prefix, t=p["title"]),
                     R.lesson_page(p["kicker"], p["title"], p["intro"], p["blocks"], p["query"])))
    if prefix == "0":
        acts = [(t, a[1]) for t, a in zip(L["welcome_titles"], acts)] + acts[len(L["welcome_titles"]):]
    return acts


def quiz_html(n, course):
    short_title = course["title"].split(" - ", 1)[-1]
    return R.lesson_page(L["quiz_kicker"].format(n=n), L["quiz_h"], L["quiz_intro"], [], "exam test pencil",
                         extra_top=R.quiz(short_title, course["quiz"]))


def plan():
    welcome = [("slide", t, h) for t, h in lesson_activities("0", WELCOME)]
    courses = []
    for n, c in enumerate(COURSES, 1):
        mods = []
        for li, lesson in enumerate(c["lessons"], 1):
            mods.append({"kind": "lesson", "title": L["mod_lesson"].format(n=n, li=li, t=lesson["title"]),
                         "acts": [("slide", t, h) for t, h in lesson_activities(f"{n}.{li}", lesson)]})
        mods.append({"kind": "quiz", "title": L["mod_quiz"].format(n=n), "acts": [
            ("slide", L["act_quiz"].format(n=n), quiz_html(n, c)),
            ("open_question", L["act_open"].format(n=n), c["open_question"])]})
        mods.append({"kind": "project", "title": L["mod_project"].format(n=n), "acts": [
            ("file_upload", L["act_project"].format(n=n), c["assignment"], c["assignment_ext"])]})
        if META.get("certificate") and n == len(COURSES):
            mods.append({"kind": "cert", "title": L["mod_cert"], "acts": [
                ("slide", L["act_cert"], branding.certificate_slide(META["title"], LANG, META.get("org", ""),
                                                                     META.get("badges"), META.get("cert_prefix", "TL")))]})
        courses.append({"title": c["title"], "description": c["description"], "modules": mods})
    return welcome, courses


def preview(welcome, courses):
    os.makedirs(OUT, exist_ok=True)
    d = ' dir="rtl" lang="ar"' if LANG == "ar" else ""
    shell = ('<!doctype html><html{d}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             '<title>{t}</title></head><body style="margin:0;background:#eef1f5;padding:24px 16px">'
             '<div style="max-width:1000px;margin:0 auto">{b}</div></body></html>')
    sep = '<hr style="margin:40px 0;border:0;border-top:3px dashed #b1ca3d">'
    pages = {"00-welcome": welcome}
    for n, c in enumerate(courses, 1):
        for m, mod in enumerate(c["modules"], 1):
            pages[f"{n}-{m:02d}"] = mod["acts"]
    for name, acts in pages.items():
        body = sep.join(a[2] if a[0] == "slide" else f"<h3>{a[1]}</h3><div>{a[2]}</div>" for a in acts)
        open(os.path.join(OUT, name + ".html"), "w", encoding="utf-8").write(shell.format(d=d, t=name, b=body))
    print(f"previews: {len(pages)} files in {OUT}")


def short(t):
    return t if len(t) <= 50 else t[:49].rstrip() + "…"  # Opigno limits module/activity names to 50 chars


def act_payload(a):
    d = {"type": a[0], "title": short(a[1]), "content": "Loading..." if a[0] == "slide" else a[2]}
    if a[0] == "file_upload":
        d["allowed_extensions"] = a[3]
    return d


def _walk(o):
    yield o
    if isinstance(o, dict):
        for v in o.values():
            yield from _walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v)


def push(welcome, courses):
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"acts": {}, "courses": {}}
    if META.get("training_id") and "training_id" not in state:
        state["training_id"] = META["training_id"]

    def save():
        json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    if "training_id" not in state:
        r = mcp("create_training", {"title": META["title"], "description": META["description"], "steps": [
            {"type": "module", "title": L["welcome_module"], "activities": [act_payload(a) for a in welcome]}]})
        state["training_id"] = r["training_id"]
        state["welcome_module_id"] = r["steps"][0]["module_id"]
        for a in r["steps"][0]["activities"]:
            state["acts"][a["title"]] = a["activity_id"]
        save()
        print("created training", r["training_id"], r.get("url", ""))
    tid = state["training_id"]

    for c in courses:
        if c["title"] not in state["courses"]:
            r = mcp("add_course", {"training_id": tid, "title": c["title"], "description": c["description"],
                                   "modules": [{"title": short(m["title"]), "activities": [act_payload(a) for a in m["acts"]]}
                                               for m in c["modules"]]})
            state["courses"][c["title"]] = r.get("course_id")
            save()
            print("created", c["title"], "->", r.get("course_id"))

    live = mcp("get_training", {"training_id": tid})
    modules = {}
    for obj in _walk(live):
        if isinstance(obj, dict) and "activity_id" in obj and "title" in obj:
            state["acts"].setdefault(obj["title"], obj["activity_id"])
        if isinstance(obj, dict) and "module_id" in obj:
            modules[obj["title"]] = obj["module_id"]
    state["modules"] = modules
    save()

    n = 0
    for a in welcome + [a for c in courses for m in c["modules"] for a in m["acts"]]:
        if a[0] != "slide":
            continue
        aid = state["acts"].get(short(a[1]))
        if not aid:
            print("!! no id for", a[1])
            continue
        mcp("entity_update", {"entity_type": "opigno_activity", "id": aid,
                              "values": {"opigno_body": {"value": a[2], "format": "full_html"}}})  # keeps styles + iframes
        n += 1
    print(f"updated {n} slides in training {tid}")

    # Badges: one per lesson module (in order), the last one on the final project module.
    badges = META.get("badges") or []
    if badges:
        targets = [m for c in courses for m in c["modules"] if m["kind"] == "lesson"]
        targets = targets[:len(badges) - 1] + [[m for c in courses for m in c["modules"] if m["kind"] == "project"][-1]]
        for b, m in zip(badges, targets):
            mid = modules.get(short(m["title"]))
            if mid:
                mcp("entity_update", {"entity_type": "opigno_module", "id": mid, "values": {
                    "badge_active": 1, "badge_name": short(b["name"] + (" - " + b["en"] if b.get("en") else "")),
                    "badge_description": b.get("desc", ""), "badge_criteria": "finished"}})
        state["badge_modules"] = [modules.get(short(m["title"])) for m in targets]
        save()
        print("badges active on modules", state["badge_modules"], "(upload the images: see SKILL.md, step 6)")
    print("Training is an UNPUBLISHED draft: publish only when the owner says so.")


if __name__ == "__main__":
    if "--narration" in sys.argv:
        vids = {"0": WELCOME["video"]}
        for n, c in enumerate(COURSES, 1):
            for li, l in enumerate(c["lessons"], 1):
                vids[f"{n}.{li}"] = l.get("video", [])
        path = os.path.join(COURSE_DIR, f"narration_{NAME}.json")
        json.dump({k: [s["say"] for s in v] for k, v in vids.items()}, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("narration scripts:", path)
        sys.exit()
    if "--branding" in sys.argv:
        branding.export(os.path.join(COURSE_DIR, f"branding_{NAME}"), META["title"], LANG, META.get("org", ""),
                        META.get("badges"), META.get("cert_prefix", "TL"))
        sys.exit()
    w, cs = plan()
    preview(w, cs)
    print(f"{len(cs)} courses, {sum(len(c['modules']) for c in cs)} modules, "
          f"{len(w) + sum(len(m['acts']) for c in cs for m in c['modules'])} activities")
    if "--push" in sys.argv:
        push(w, cs)
