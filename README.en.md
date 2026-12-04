# poster-forge

[한국어](README.md) | **English** | [简体中文](README.zh-CN.md)

**Give it an event summary as text, and it produces six poster drafts that do not look AI-made.**

![An event summary turning into six poster drafts](docs/demo-v4.gif)

> The images and seminar details are examples.

Text is typeset in code (HTML/CSS); only the artwork is made by an image model. A coding agent (Claude Code or similar) reads the rules in this repository and does the work. It is not a standalone program.

## Example output

Six drafts made from one event summary.

![Six drafts from the same content](docs/six-drafts-v4.png)

| 1. Tonal gradient | 2. Bold graphic | 3. Dark ground |
|---|---|---|
| ![Draft 1](docs/draft-1-v4.png) | ![Draft 2](docs/draft-2-v4.png) | ![Draft 3](docs/draft-3-v4.png) |

| 4. Light ground | 5. Flat illustration | 6. Photo |
|---|---|---|
| ![Draft 4](docs/draft-4-v4.png) | ![Draft 5](docs/draft-5-v4.png) | ![Draft 6](docs/draft-6-v4.png) |

The input is about this much text. People's names are written as OOO, affiliations and e-mail addresses as OO, and the month and day as 0.

```
Event: AI Work Innovation Study Group Open Seminar
Organizations: KIRD, AiFrenz
Date: 2026. 0. 0. (Thu) 18:30-20:30
Venue: Doryong-dong, Yuseong-gu, Daejeon
Audience: scientists and engineers in Korea

Talk 1 (19:10-19:50): "AI for Science" as seen by an AI researcher
  - Subtitle: an AI researcher's journey in building AI for Science
  - Speaker: OOO, Senior Researcher (Korea OOOO Institute)
  - Bio: PhD in OO Engineering, OO University (2026); Senior Researcher, Korea OOOO Institute (2020-)
Talk 2 (19:50-20:30): AI reliability technology and policy: how far have we come?
  - Subtitle: from enterprise AI to the latest multi-agent systems
  - Speaker: OOO, Principal Researcher (OO Security Institute)
  - Bio: PhD, School of OO, OO University (2026); Principal Researcher, OO Security Institute (2021-)

Schedule
  18:30-19:00 dinner and networking
  19:00-19:10 open seminar and study group introduction - OOO, Senior Researcher (Korea OO Corporation, OO Institute)
  19:10-19:50 talk 1
  19:50-20:30 talk 2

Contact: OOO, head of the study group (OOOO@OOOO.com)
```

### Examples with other content

Six drafts for a fictional policy seminar. The logos in this example are government CIs placed only to show logo placement; those organizations have nothing to do with the example.

![Six drafts for a fictional policy seminar](docs/example-2.png)

Six drafts for an information-heavy forum with ten speakers and panelists.

![Six drafts for a space policy forum](docs/example-3-v3.png)

### Organization-tone example

Drafts whose colours follow an organization's CI, made with KIRD's blue and green. See [Matching an organization's tone](#matching-an-organizations-tone) below.

![Six drafts made in organization-tone mode](docs/example-4-brand-v2.png)

### The eight-draft set for short content

When the text given is short, an eight-draft set is offered. The top row is [full-bleed graphics](#full-bleed-graphics), the bottom row is existing modes.

![The eight-draft set for short content: four full-bleed graphics and four existing modes](docs/example-5-rich.png)

In the examples, people's names, affiliations and venues are written as OO, and the month and day as 0.

## Usage

Requirements:

- macOS, Google Chrome, Python 3 (Pillow)
- Coding agent: Claude Fable 5.2 (Claude Code, reasoning effort high) or GPT-6 Astra (Codex CLI, `model_reasoning_effort = "high"`) is recommended.
- Image generation: an OpenAI image generation model is recommended. `bin/genart.sh` calls the built-in image generation of the `codex` CLI. To use another tool, change only this file.
- Fonts: Pretendard and Paperlogy (installed on the system); the rest are in `fonts/`

In this repository folder, paste the event summary to the agent and ask "make poster drafts from this".

> **The more seminar information you give, the better the posters look.** Please include:
> - a subtitle or a one-line purpose of the event
> - two or three lines of summary and the speaker's affiliation for each talk
> - a detailed schedule
> - attendance details (fee, meals, registration deadline)
>
> If information is missing, the agent fills the gaps with made-up content and tells you what it invented. Replace those parts with real content before using the poster.

At the start the agent asks four questions at once. Without an answer, it uses the default in parentheses.

1. Tone: organization tone / free palette / mix (organization tone if a kit exists)
2. Missing information: only what was given / fill in with made-up content / add now (only what was given)
3. Range: all six modes / selected modes (all six). If the text is short, the eight-draft set is offered here instead.
4. Use: screen / print / both (screen)

Logos are not asked for; the agent first looks for them on each organization's official website. Drafts are written to `out/<name>.png` and `.pdf`.

## Style modes

| Mode | Character |
|---|---|
| 1. Tonal gradient + 3D graphic | Gradient ground in one colour family, 3D artwork in the same family |
| 2. Bold graphic | Large lettering on a flat ground, strong two-colour contrast |
| 3. Dark ground + glowing graphic | Dark gradient, masses of light, light text |
| 4. Light ground + large title | Off-white ground, a very large title, graphics flowing along one side |
| 5. Flat graphic / illustration | Flat colour ground, geometric graphics or vector-style illustration |
| 6. Photo | Colours taken from the photo, ground that bleeds out below it |

### Bold graphic

For each poster, one manipulation of the letters (overlapping, dot fill, repetition, turning, cutting and so on) is newly invented from the event's subject and drawn in code. The same template is not repeated.

![Four bold-graphic drafts: overlapping, dot fill, repetition, turning](docs/example-6-lettering.png)

### Full-bleed graphics

The ground, shapes, light and objects are generated as one image, and the text is placed on top. There are four kinds: abstract shapes, glowing sphere, brand-colour glass and photoreal glass. They are used in the eight-draft set for short content.

Eight-draft set = four full-bleed graphics + bold graphic, dark ground + glowing graphic, light ground + large title, flat graphic / illustration.

The layout adapts to the amount of content automatically (`bin/fit.py`): with little content the artwork is large; with a lot, the information goes into two columns.

## Matching an organization's tone

Put material in a `brands/<organization>/` folder and every draft is made within that organization's colours and fonts. Only what is present is used.

- Logo (colour and white versions)
- Organization font files
- CI manual (PDF)
- Two to five posters the organization actually used
- A note describing the tone

The agent reads this material and the official website and writes `brand.json` (template: `brands/_template/brand.json`). If there is no organization font, it measures and picks the font closest to the lettering in the logo. Rights to logos and CI material belong to the organizations, so the `brands/` folder is not uploaded to the repository.

## Upscaling for print

If the use is print, after you settle on a draft that one poster is enlarged to print size. Text and logos are vectors and stay as they are; only the generated artwork is enlarged. Without enlargement the generated artwork falls short of the resolution needed at A2; enlargement is needed to exceed 150 ppi.

```bash
bin/install_upscaler.sh                                   # install the AI upscaler (once, about 52 MB)
python3 bin/upscale.py posters/<name> --size a2 [--bleed]  # enlarge the chosen draft to print size
```

Without the upscaler it enlarges by interpolation and reports a warning. CMYK conversion and crop marks are not done.

## Tools

The agent normally calls these itself, but you can use them directly.

```bash
bin/genart.sh posters/<name>/assets "<image description in English>"   # generate artwork
bin/render.sh posters/<name>                                           # render PNG and PDF
python3 bin/check.py [--brand <org>] posters/<name> ...                # measurement checks (PASS/FAIL)
python3 bin/fetchlogo.py <org> <official website URL>                  # fetch logo candidates
python3 bin/logoalpha.py <logo.jpg> <out.png>                          # remove the background of a white-background logo
python3 bin/brand.py <org>                                             # spread organization colours into lightness steps
python3 bin/fontmatch.py <logo image> "<logo text>"                    # pick the font closest to the logo lettering
```

The rules are in the `spec/` folder (style modes `modes.yaml`, form values `craft.yaml`, prohibitions `antipatterns.yaml`, procedure `process.yaml`). Colours are chosen from 988 prepared palettes (`palettes/`). The typesetting scripts of the examples are in `posters/ai-seminar/`, `posters/demo2/`, `posters/nuri2/` and `posters/kird-webinar/`.

## Limitations

- **It does not finish in one go.** Planning, artwork generation, typesetting and checking run in turn, which takes time, and it usually takes a few rounds of correction requests to get a draft you like.
- **The measurement checks cannot judge taste.** They catch overlap and contrast, but whether the artwork is clichéd or the colours work together needs a human eye.
- **Font paths point to the author's computer.** On another computer, fix the font paths in `build.py`.
- **Logos and reference posters are not included.** Their rights belong elsewhere, so they were not uploaded. Logos are fetched with `bin/fetchlogo.py`; if you re-render the examples as they are, the logo positions look empty.
- **The photos in photo mode are generated images.** If you provide a real photo, it is used.

## Sources of included material

- Fonts (`fonts/`): Black Han Sans, Gasoek One, Bagel Fat One, Gothic A1, IBM Plex Sans KR, Hahmlet, Gowun Batang. All are SIL OFL 1.1, with license files in each folder. Source: [google/fonts](https://github.com/google/fonts).
- Palette sources (`palettes/src/`): [dictionary-of-colour-combinations](https://github.com/mattdesl/dictionary-of-colour-combinations) (Sanzo Wada's dictionary of colour combinations), [nice-color-palettes](https://github.com/Jam3/nice-color-palettes), [chromotome](https://github.com/kgolid/chromotome), and the [Tailwind CSS](https://github.com/tailwindlabs/tailwindcss) colour scale. All MIT licensed.
- Artwork in the example posters: generated with an OpenAI image model.
