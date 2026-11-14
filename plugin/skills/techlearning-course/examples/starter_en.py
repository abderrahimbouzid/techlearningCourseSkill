"""Starter course: copy this file, rename it (e.g. my_course.py) and fill it in.

Every block type the lesson pages support is shown once. Keep text short and concrete.
"""
from scenes import T, B, F, C, K, G

META = {
    "title": "My Course Title",                  # training title on the site
    "description": "One or two sentences on what the learner will be able to do.",
    "lang": "en",                                # "en" or "ar" (Arabic = right-to-left, Cairo font, Arabic voice)
    "org": "",                                   # optional partner name printed on the certificate, e.g. "Société SmartHLL"
    "certificate": True,                         # adds the final "Certificate" module (name field + print to PDF)
    "cert_prefix": "TL",                         # certificate number prefix
    # One badge per lesson (in order) + a last, gold badge for the final project. Leave [] for none.
    "badges": [
        {"name": "First Steps", "en": "First Steps", "desc": "Finished lesson 1"},
        {"name": "Course Champion", "en": "Champion", "desc": "Finished the course and the project"},
    ],
    # "training_id": 12,                         # set to update an existing training instead of creating one
    # "labels": {"lesson": "Unit {p}"},          # override any label of build.py LABELS
}

WELCOME = {
    "title": "Welcome to the course",
    "query": "students learning laptop",          # Pexels search for the photo
    "video": [
        T("My Course Title", "A one-line promise", "Welcome to TECH Learning. In this course you will ..."),
        B("What you will get", ["Narrated video lessons", "Illustrated lesson pages", "A quiz and a project"],
          "Each lesson has a short video, pages you can come back to, and practice."),
        G("Ready?", "Let's start.", "Use the arrows to move between scenes.", "Let's get started."),
    ],
    "pages": [
        {"title": "How this course works", "kicker": "Start here", "query": "notebook planning desk",
         "intro": "Everything you need before you begin.",
         "blocks": [
             ("h", "Who this is for"),
             ("p", "Paragraph text. <b>Bold</b>, <i>italic</i> and <code>code</code> are allowed."),
             ("ul", ["A bullet", "Another bullet"]),
             ("steps", ["First do this.", "Then this.", "Finally this."]),
             ("table", ["Column A", "Column B"], [["cell", "cell"], ["cell", "cell"]]),
             ("cards", [["Card title", "Card text."], ["Card title", "Card text."]]),
             ("flow", [["Trigger", "New email"], ["AI", "Understands it"], ["Action", "Replies"]]),
             ("tip", "A tip box."),
             ("warn", "A warning box."),
             ("code", "curl https://api.example.com", "Terminal"),     # always left-to-right
             ("prompt", "A ready-to-copy prompt for Claude.\nLine two.", "Prompt: example"),
         ]},
    ],
}

COURSES = [{
    "title": "Course 1 - First course title",       # keep the "Course N - " prefix: the quiz uses the part after " - "
    "description": "What this course covers.",
    "lessons": [
        {"title": "Lesson title", "query": "topic photo search",
         # Either an animated narrated video (scenes below) ...
         "video": [
             T("Lesson title", "Subtitle", "Narration for the title scene."),
             F("How it works", [["Step 1", "detail"], ["Step 2", "detail"], ["Step 3", "detail"]], "Narration."),
             C("Three ideas", [["Idea", "detail"], ["Idea", "detail"], ["Idea", "detail"]], "Narration."),
             K("The code", "print('hello')", "Narration."),
         ],
         # ... or a rendered film (e.g. made with Lemo-Opuscar) uploaded to the site's media library:
         # "mp4": "/sites/default/files/2026-11/lesson-1.mp4",
         "pages": [
             {"title": "Page title", "kicker": "Lesson 1.1", "query": "photo search",
              "intro": "One-line intro.", "blocks": [("p", "Text.")]},
         ]},
    ],
    "quiz": [
        {"q": "Question?", "o": ["Right answer", "Wrong", "Wrong", "Wrong"], "a": 0, "e": "Why it is right."},
    ],
    "open_question": "A question the learner answers in writing.",
    "assignment": "<p><b>Your project:</b> what to build and what to upload.</p>",
    "assignment_ext": "pdf docx txt png jpg zip",
}]
