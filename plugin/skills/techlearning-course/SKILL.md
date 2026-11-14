---
name: techlearning-course
description: Create complete online courses in the TECH Learning design (navy #173E63 + lime #B1CA3D, light-bulb logo, "TECH" + script "Learning") and publish them as drafts to an Opigno LMS through the TECH Learning MCP connector. Builds trainings with narrated video lessons, illustrated lesson pages, interactive quizzes, written questions, hands-on projects, a printable certificate and badges, in English or Arabic (right-to-left). Use when the user asks to create, build, translate or update a course, training, lesson, quiz, certificate or badges for TECH Learning / their Opigno platform, or "a course in the same design".
---

# TECH Learning course builder

You turn a topic into a finished training on the user's Opigno site, in the TECH Learning look.
Everything is generated from one Python **course file** by the engine in `engine/` (paths below are
relative to this skill's base directory, `<skill>`).

```
Training ─ Welcome module (video + "how it works")
         └ Course N ─ Lesson modules (video + 2 illustrated pages each)
                    ├ Quiz module (interactive quiz + written question)
                    ├ Project module (file upload)          ← final badge
                    └ Certificate module (last course only)  ← name field + print/PDF + badge wall
```

## 0. Setup (once per machine)

- Python 3.9+. `ffmpeg`/`ffprobe` only for narration audio. Chrome or Edge for badge/certificate PNG/PDF exports.
- The site's MCP connector. The user gets a token from **Connect Claude** on their site (e.g. `https://myugc.tech/mcp-token`) and connects it:
  `claude mcp add --transport http tech-learning https://<site>/mcp --header "Authorization: Bearer <token>"`
- A `.env` in the course folder (never commit it; the user writes the values, you don't print them back):
  ```
  TECH_LEARNING_URL=https://<site>/mcp
  TECH_LEARNING_TOKEN=...
  PEXELS_API_KEY=...        # free at pexels.com/api, for lesson photos (optional: a default photo is used without it)
  ```

## 1. Plan with the user (one round of questions)

Ask only what you can't decide: language (`en`/`ar`), how many courses and lessons, the audience,
a partner organisation for the certificate (`META["org"]`), and the video approach (step 4).
Default: 1 training, 1–6 courses, 3–5 lessons per course, 2 pages per lesson.

## 2. Write the course file

Copy `<skill>/examples/starter_en.py` (every block type, documented) into the user's project as
`<name>.py`. `<skill>/examples/viral_video_ar.py` is a full real Arabic course to imitate.

- `META`: title, description, lang, org, certificate, badges (one per lesson + a last gold one for the project).
- Lesson pages: `h p ul steps table cards flow tip warn code prompt` blocks. `prompt` = a ready-to-copy prompt (right-to-left in Arabic); `code` is always left-to-right.
- Write like a teacher: concrete examples, numbers, real UI names. Check facts you're unsure about (product UIs and model names change): look at the real app in the browser rather than writing from memory.
- Arabic: Modern Standard Arabic, keep product/button/code names in English as they appear on screen, write numbers as words in narration (`say`).
- Quiz: 6–10 questions, 4 options, `a` = index of the right one (the engine shuffles options per question), `e` = explanation.
- Opigno rejects module/activity names over 50 characters; the engine shortens them, but prefer short lesson titles.

## 3. Preview

```
cd <skill>/engine && python build.py <path>/<name>.py
```
Previews land in `<course dir>/out_<name>/` (`00-welcome.html`, `1-01.html` …). Serve that folder over
http (e.g. `python -m http.server`) and look at them in a browser: `file://` doesn't load the iframes. Check the
video player (start, next, auto-advance), a lesson page, the quiz and the certificate page, on desktop and phone width.

## 4. Videos: pick one

**A. Lemo-Opuscar film (recommended for new courses).** Install the film skill once:
`/plugin marketplace add lemomo-ai/lemo-opuscar` then `/plugin install lemo-opuscar@lemolab`.
For each lesson, run the `lemo-opuscar` skill with the house style **Sketchnote** (`sketchnote`: visual notes drawn
live on dot-grid paper, one accent colour, the camera rides the pen and ends on the full page). It suits
step-by-step teaching and stays calm next to the navy/lime pages. For software walkthroughs (n8n, AI Studio…)
use **Mascot Screencast** (`living-screencast`) instead. To get a TECH Learning version of Sketchnote (navy ink,
lime accent marker), make it once as the user's own style with Lemo-Opuscar's "make my own style" flow
(`MY-STYLES.md` in its library) and reuse it by name for every course.
Render 1920×1080 MP4, keep each lesson film 45–90 s, narration in the course language. Upload the MP4 in the
site (Media → Add media → Video, in the user's own logged-in browser), copy the file URL
(`/sites/default/files/…/lesson.mp4`) into the lesson as `"mp4": "…"`; the engine then embeds a video player
instead of the animated one.

**B. Animated narrated player (light, no rendering).** The lesson's `video` scenes (`T B F C K G` from
`engine/scenes.py`) play as an animated slideshow with captions. Voice options:
- Default: the learner's browser voice (no work, robotic).
- Natural voice with **Google AI Studio** (free with a Google account), done in the user's browser:
  1. `python build.py <name>.py --narration` → `narration_<name>.json` (one list of scene texts per video: `"0"` welcome, `"1.1"` …).
  2. In `aistudio.google.com/generate-speech`: **Create new dialog**, set **Style** (e.g. "Warm, confident e-learning instructor, medium-fast pace, short natural pause between paragraphs"), paste one video's scenes with a blank line between them (in the editor use Shift+Enter: plain Enter can start a run), **Run**, then the download icon (WAV).
  3. `python split_audio.py narration_<name>.json <prefix> <file.wav> <course dir>/audio_<name>` → one MP3 per scene. Check the printed scene lengths follow the word counts.
  4. Rebuild: the clips are embedded in the video slide (about 300–400 KB per video) and drive the timing.

## 5. Push to the site

```
python build.py <path>/<name>.py --push
```
Creates the training (or updates it, using `<name>.state.json`), sets every slide to `full_html` (needed: the
default `basic_html` strips the styles and players), activates the badges. Re-running is safe.
**New trainings are unpublished drafts. Never publish without the user's explicit OK**, and ask before any delete.

## 6. Certificate and badges

- The certificate module is built in (learner types a name → print / save as PDF), with the partner `org` printed on it.
- Badge images: `python build.py <name>.py --branding` → `branding_<name>/badge-N.png` (+ certificate sample PDF/PNG).
  The MCP can't upload files, so in the user's logged-in browser: open `https://<site>/media/add/image_png`, name it
  "Badge N - …", upload `badge-N.png`, Save; repeat. Then find the media ids
  (`entity_list` media / bundle `image_png`, name CONTAINS "Badge") and link each to its module
  (`entity_update` opigno_module `badge_media_image: [{"target_id": id}]`); the module ids are in `<name>.state.json`
  (`badge_modules`).
- Opigno's own automatic certificate keeps the site template; changing it needs a theme change on the server.

## 7. Design rules (the "same design")

- Colours: navy `#173E63` / dark `#0F2B47`, lime `#B1CA3D` / dark `#7E9420`, paper `#F5F8EE`. Fonts: Montserrat (Latin), Cairo (Arabic), Great Vibes (the word "Learning"). All defined in `engine/render.py`; don't restyle per course.
- Photos: Pexels, credited on each page. AI art (badges, certificate background) lives in `assets/`; if you generate new art, ask for **no text in the image** and add all words in code (AI images misspell, Arabic especially).
- Videos and quizzes are self-contained documents inside `<iframe srcdoc>` so they run whatever the Opigno player does; keep it that way.
- Never commit `.env`, tokens or API keys; never put them in a course file.

## Files

| Path | What |
|---|---|
| `engine/build.py` | preview / push / branding / narration commands |
| `engine/render.py` | the design: lesson pages, video player, quiz, colours, logo |
| `engine/branding.py` | certificate (ar/en) and badges |
| `engine/scenes.py` | video scene constructors |
| `engine/split_audio.py` | cut a narration recording into per-scene clips |
| `engine/lib.py` | MCP client + Pexels (reads `.env`) |
| `assets/` | certificate background, badge emblems (from ChatGPT image generation), samples |
| `examples/` | `starter_en.py` template, `viral_video_ar.py` full Arabic course |
