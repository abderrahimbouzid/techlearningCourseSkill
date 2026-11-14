# TECH Learning Course Skill

A Claude Code skill that creates complete online courses in the **TECH Learning** design and publishes them, as drafts, to an [Opigno LMS](https://www.opigno.org/) site through the TECH Learning MCP connector.

One course file becomes a full training:

- **Narrated video lessons:** animated scenes with captions. The voice can be the browser's, a natural Google AI Studio voice, or a rendered [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) film.
- **Illustrated lesson pages:** steps, tables, cards, flows, tips, code and ready-to-copy prompts, with Pexels photos.
- **Practice:** interactive quizzes with instant feedback, written questions, and hands-on projects with file upload.
- **Certificate and badges:** a printable certificate (the learner types a name and saves a PDF) and badges, in the TECH Learning style.
- **English or Arabic:** Arabic pages are laid out right-to-left with Arabic fonts and voices.

![Certificate sample](plugin/skills/techlearning-course/assets/certificate-sample.png)

## Install

In Claude Code:

```
/plugin marketplace add abderrahimbouzid/techlearningCourseSkill
/plugin install techlearning-course@techlearning
```

Or copy `plugin/skills/techlearning-course/` into `~/.claude/skills/`.

For video lessons rendered as films, also install Lemo-Opuscar (optional):

```
/plugin marketplace add lemomo-ai/lemo-opuscar
/plugin install lemo-opuscar@lemolab
```

## Connect your site

1. On your Opigno site, open **Connect Claude** and create a token.
2. Add the connector to Claude Code:
   ```
   claude mcp add --transport http tech-learning https://YOUR-SITE/mcp --header "Authorization: Bearer YOUR_TOKEN"
   ```
3. In your course folder, copy `.env.example` to `.env` and fill it in. `.env` is git-ignored.

## Use

Ask Claude, for example:

> Create a course in Arabic on "Excel for accountants", 4 lessons, with a certificate and badges, in the TECH Learning design.

The skill will plan the course with you, write the course file, show you previews, and push the training as an **unpublished draft**. It publishes only when you say so. The full workflow is in [SKILL.md](plugin/skills/techlearning-course/SKILL.md).

To run the engine by hand:

```bash
cd plugin/skills/techlearning-course/engine
python build.py path/to/my_course.py              # previews in out_my_course/
python build.py path/to/my_course.py --branding   # badge PNGs + certificate PDF
python build.py path/to/my_course.py --push       # create/update the training on the site
```

Start from [`examples/starter_en.py`](plugin/skills/techlearning-course/examples/starter_en.py). [`examples/viral_video_ar.py`](plugin/skills/techlearning-course/examples/viral_video_ar.py) is a full Arabic course.

## Requirements

- Python 3.9 or later.
- ffmpeg, for narration audio.
- Chrome or Edge, for the badge and certificate exports.
- An Opigno site with the TECH Learning MCP connector.

## Design

| Element | Value |
|---|---|
| Navy | `#173E63` |
| Lime | `#B1CA3D` |
| Fonts | Montserrat (text), Cairo (Arabic text), Great Vibes (the word "Learning") |
| Logo | Light bulb with "TECH" and "Learning" in script |

The badge and certificate artwork was generated with ChatGPT images and contains no text. All text is added in code.
