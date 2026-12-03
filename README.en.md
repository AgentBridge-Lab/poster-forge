# poster-forge

[한국어](README.md) | **English** | [简体中文](README.zh-CN.md)

**Paste an event outline as plain text and get six poster drafts that do not look AI-made.**

![An event outline turning into six poster drafts](docs/demo-v4.gif)

> The images and seminar details shown here are examples. The posters are in Korean because the tool was built for Korean event posters.

If you hand a whole poster to an image model ("make me a poster"), the text comes out garbled, six unrelated colors get mixed, and every piece of information ends up in a rounded box. poster-forge splits the job. **Text is typeset in code (HTML/CSS), only the artwork comes from an image model, and the rules that tie the two together were extracted from human-designed posters and fixed in files.**

A coding agent (Claude Code) reads the rules in this repository and does the work. It is not a standalone program.

## Example output

The six drafts below all come from one event outline. Style mode, palette, typeface, layout and artwork are assigned so that no two drafts share them.

![Six drafts made from the same content](docs/six-drafts-v4.png)

Larger view:

| 1. Tonal gradient | 2. Bold graphic | 3. Dark ground |
|---|---|---|
| ![Draft 1](docs/draft-1-v4.png) | ![Draft 2](docs/draft-2-v4.png) | ![Draft 3](docs/draft-3-v4.png) |

| 4. Light ground | 5. Flat illustration | 6. Photo |
|---|---|---|
| ![Draft 4](docs/draft-4-v4.png) | ![Draft 5](docs/draft-5-v4.png) | ![Draft 6](docs/draft-6-v4.png) |

The input is about this much text. The images and seminar details are examples: names, affiliations and e-mail addresses are written as OO, and the month and day are written as 0.

```
Event: AI Work Innovation Study Group Open Seminar
Organizations: KIRD, AiFrenz
Date: 2026. 0. 0. (Thu) 18:30-20:30
Venue: Doryong-dong, Yuseong-gu, Daejeon
Audience: scientists and engineers in Korea

Talk 1: "AI for Science" as seen by an AI researcher - Jang OO, Senior Researcher (Korea OOOO Institute)
Talk 2: AI reliability technology and policy: how far have we come? - Park OO, Principal Researcher (OO Security Institute)

18:30 dinner and networking / 19:00 introduction / 19:10 talk 1 / 19:50 talk 2
```

### An example with different content

When the content changes, the concept and the artwork are made again. These six drafts are for a made-up policy seminar. The logo in this example is a government mark used only to show logo placement; that organization has nothing to do with the example.

![Six drafts for a made-up policy seminar](docs/example-2.png)

### A third example: a space policy forum

Six drafts for an information-heavy forum with ten speakers and panelists. Names and organizations are written as OO, and the month and day as 0. All six pass the measurement check.

![Six drafts for a space policy forum](docs/example-3-v3.png)

## How it works

| Layer | How it is made | Why |
|---|---|---|
| Text, tables, layout | Typeset in HTML/CSS, rendered with headless Chrome | Korean text never breaks, and alignment and spacing are controlled numerically |
| Objects and scenes | Image generation model (`codex` CLI), with no text in the image | Objects drawn from basic code shapes look like diagrams |
| Lettering and abstract graphics | SVG code | Color and shape can be matched exactly |
| Organizer logos | Downloaded from each organization's official website | Logos are never generated or altered |

The procedure is in `spec/process.yaml`.

1. **Content brief**: sort the text into roles (title, date, talks, schedule, contact) and decide what goes on the poster and what stays off.
2. **Draft plan**: assign one concept, palette, typeface and layout per style mode.
3. **Artwork**: give the image model color codes and empty zones, and ask for the picture only.
4. **Typesetting and rendering**: place text in zones that do not overlap the artwork, then export PNG and PDF.
5. **Measurement check**: `bin/check.py` inspects the render for text overlapping or touching artwork, contrast, minimum text size, edge margins, empty bands with neither text nor artwork, the gap between title and body, and title typefaces whose strokes clog.
6. **Verdict log**: human verdicts are appended to `spec/verdicts.yaml` and used as the standard for the next drafts.

## Style modes

Using a single approach makes every poster look alike. So a mode is chosen first and only that mode's rules apply. The candidate drafts are drawn from different modes.

| Mode | Characteristics | Draft |
|---|---|---|
| Tonal gradient + 3D artwork | Gradient ground in one hue family, 3D artwork in the same family | 1 |
| Bold graphic | Large assembled lettering on a flat ground, strong two-color contrast | 2 |
| Dark ground + glowing graphic | Dark gradient, a mass of light, light text | 3 |
| Light ground + big title | Off-white ground, a very large title, artwork flowing down one side | 4 |
| Flat graphic or illustration | Flat color ground, geometric graphic or vector-style illustration, 3 to 4 colors | 5 |
| Photo | Colors sampled from the photo, ground fading out below the photo | 6 |

## Rule files

The rules were extracted by comparing 20 human-designed posters with 4 posters that look AI-made, and were revised every time a draft received a verdict.

They live in the `spec/` folder.

| File | Contents |
|:---|:---|
| modes.yaml | The six style modes and each mode's color, artwork, typeface and layout |
| craft.yaml | Craft numbers: Korean typesetting, type scale, spacing, color, logo placement, print |
| antipatterns.yaml | 35 prohibitions. Examples: text placed over shapes, artwork made only of lines and dots, schedules that look like web tables, four or more hue families at equal weight |
| roles.yaml | Vocabulary for the roles text plays on a poster |
| process.yaml | The generation procedure and the gate for each step |
| verdicts.yaml | Log of human verdicts on drafts |

The model does not invent colors; it picks from palettes built in advance.

- `palettes/schemes.json`: 59 schemes, each bundling the steps of one hue family with gradient stops
- `palettes/palettes.json`: 929 flat palettes, only those that pass the text contrast conditions

## Usage

Requirements:

- macOS, Google Chrome, Python 3 (Pillow)
- Coding agent: Claude Fable 5.2 (Claude Code, reasoning effort high) or GPT-6 Astra (Codex CLI, `model_reasoning_effort = "high"`) is recommended. The examples were made with Fable in Claude Code.
- Image generation: an OpenAI image generation model is recommended. `bin/genart.sh` calls the built-in image generation of the `codex` CLI (needed only for modes that use artwork). To use another generator, replace `genart.sh` only.
- Fonts: Pretendard and Paperlogy installed on the system; the rest are included in `fonts/`

In this repository folder, paste an event outline to the agent and ask it to make poster drafts from it. The agent reads `spec/` and uses the tools below.

> **Tip: the more seminar information you give, the better the posters look.** Drafts made from a four-line notice with only date, venue and speakers looked empty and were rejected twice in a row; they were approved only after a subtitle and talk summaries were filled in. Include:
> - a subtitle or one line on the event's purpose
> - two or three summary lines per talk, and each speaker's affiliation
> - a detailed schedule
> - attendance details (fee, meal, registration deadline)
>
> If information is missing, the agent fills the gaps with made-up content and reports what it invented. Replace those parts with confirmed content before real use.

```bash
bin/genart.sh posters/<name>/assets "<artwork description in English>"   # generate artwork
python3 posters/ai-seminar/build.py                                     # typeset six drafts (example)
bin/render.sh posters/<name>                                            # render PNG and PDF
python3 bin/check.py posters/<name> ...                                 # measurement check (PASS/FAIL)
python3 bin/fetchlogo.py <org> <official website URL>                   # fetch logo candidates
python3 palettes/sheet_schemes.py <name>                                # palette swatch sheet
```

`posters/ai-seminar/` holds the first example's content brief (`brief.yaml`), draft plan (`plans.yaml`) and typesetting script (`build.py`). `posters/demo2/` holds the second example and `posters/nuri2/` the third.

## Limitations

- **It does not finish in one command.** The agent goes through planning, artwork, typesetting and checking in turn. The six example drafts took about 5 minutes for 4 to 5 images and about 20 minutes in total.
- **The first attempt does not pass as is.** The first example's six drafts are the result of fixes after feedback on color combinations (drafts 2 and 6), a title typeface (draft 5) and title line spacing (draft 4). For the second example, the first six drafts were judged to "look AI-made". The cause was drawing international cooperation as a globe and cooperation as people fitting puzzle pieces; those motifs were added to the prohibitions and the drafts were redone.
- **Measurement and taste are separate.** The check catches overlap and contrast, but a person has to judge whether artwork is trite and whether colors work together.
- **The first two examples do not pass every current check.** Checks were added each time feedback came in, and the earlier examples were approved by a person before that, so they were left as they are. In the first example 4 of 6 drafts fail (contrast of white text on light grounds, a title typeface, an empty band at the bottom). In the second example 3 of 6 fail on the gap between title and body. All six drafts of the third example pass.
- **Print resolution is insufficient.** Generated artwork is 1536 pixels on its long side: enough for screens, not enough for A2 printing.
- **Only part of the checking is automated.** The script checks overlap, contrast, text size, margins, empty bands, title gap and title typefaces; rules such as even line spacing, color count and artwork area are still checked by a person.
- **Font paths in the typesetting files are specific to the author's machine.** On another computer the font paths in `build.py` need to be changed.
- **Photos in photo mode are generated images.** Draft 6 in all three examples uses a generated scene with no people.
- **What is not in this repository**: the reference posters used to extract the rules and the organization logos belong to others and were not uploaded. Logos are fetched from each organization's official website with `bin/fetchlogo.py`, so re-rendering an example as is leaves the logo area empty.

## Sources of included material

- Fonts (`fonts/`): Black Han Sans, Gasoek One, Bagel Fat One, Gothic A1, IBM Plex Sans KR, Hahmlet, Gowun Batang. All are SIL OFL 1.1, with the license file in each folder. Source: [google/fonts](https://github.com/google/fonts). Of these, Black Han Sans, Gasoek One and Bagel Fat One are not used for titles because their strokes clog at large sizes.
- Palette sources (`palettes/src/`): [dictionary-of-colour-combinations](https://github.com/mattdesl/dictionary-of-colour-combinations) (Sanzo Wada's dictionary of color combinations), [nice-color-palettes](https://github.com/Jam3/nice-color-palettes), [chromotome](https://github.com/kgolid/chromotome), and the [Tailwind CSS](https://github.com/tailwindlabs/tailwindcss) color scale. All are MIT licensed.
- Artwork in the example posters: generated with an OpenAI image model.
