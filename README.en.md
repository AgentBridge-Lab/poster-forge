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

### An example with different content

When the content changes, the concept and the artwork are made again. These six drafts are for a made-up policy seminar. The logo in this example is a government mark used only to show logo placement; that organization has nothing to do with the example.

![Six drafts for a made-up policy seminar](docs/example-2.png)

### A third example: a space policy forum

Six drafts for an information-heavy forum with ten speakers and panelists. Names and organizations are written as OO, and the month and day as 0. All six pass the measurement check.

![Six drafts for a space policy forum](docs/example-3-v3.png)

### A fourth example: organization-tone mode

Instead of choosing colors freely, this mode matches an organization's CI. If you pick "organization's tone" in the opening questions, the six style modes stay the same and only the colors are tied to the organization's color family. Below are six webinar drafts made with only KIRD's blue and green, in the typeface closest to KIRD's logotype. Names, affiliations, the department and the phone number are written as OO and 0, and the edition number and the month and day as 0. See [Matching an organization's tone](#matching-an-organizations-tone-brand-kit) below.

![Six drafts made in organization-tone mode](docs/example-4-brand-v2.png)

### Fifth example: the eight-draft set for short content

The text given was short (135 characters, not counting spaces), so the first set of questions offered the eight-draft set, and these are the result. The top row is the full-bleed graphic approach (abstract shapes, glowing sphere, brand-colour glass, photoreal glass); the bottom row is four existing modes (bold graphic, dark ground + glowing graphic, light ground + large title, flat graphic). All colours come from the single orange of the AiFrenz logo. People's names, affiliations and the venue are written as OO, and the month and day as 0. The method is described under [Full-bleed graphic approach](#full-bleed-graphic-approach) below.

![The eight-draft set for short content: four full-bleed graphics and four existing modes](docs/example-5-rich.png)

## How it works

| Layer | How it is made | Why |
|---|---|---|
| Text, tables, layout | Typeset in HTML/CSS, rendered with headless Chrome | Korean text never breaks, and alignment and spacing are controlled numerically |
| Objects and scenes | Image generation model (`codex` CLI), with no text in the image | Objects drawn from basic code shapes look like diagrams |
| Lettering and abstract graphics | SVG code | Color and shape can be matched exactly |
| Organizer logos | Downloaded from each organization's official website | Logos are never generated or altered |

The procedure is in `spec/process.yaml`.

1. **Ask first**: before starting, the agent asks four things at once, one short line each: tone (organization's tone / free palette / mixed), missing information (fill with made-up content / use only what was given), scope (all six modes / selected modes), and use (screen / print). Anything already answered in the request is not asked, and no answer means the defaults. Logos are not asked for; the agent looks on the organization's official website first.
2. **Content brief**: sort the text into roles (title, date, talks, schedule, contact) and decide what goes on the poster and what stays off.
3. **Draft plan**: assign one concept, palette, typeface and layout per style mode.
4. **Artwork**: give the image model color codes and empty zones, and ask for the picture only.
5. **Typesetting and rendering**: place text in zones that do not overlap the artwork, then export PNG and PDF.
6. **Measurement check**: `bin/check.py` inspects the render for text overlapping or touching artwork, contrast, minimum text size, edge margins, empty bands with neither text nor artwork, the gap between title and body, and title typefaces whose strokes clog.
7. **Verdict log**: human verdicts are appended to `spec/verdicts.yaml` and used as the standard for the next drafts.
8. **Print upscaling (only when needed)**: if the poster is for print, once a draft is chosen `bin/upscale.py` enlarges that one draft to a print size such as A2. Text and logos are vector and stay as they are; only the generated artwork is upscaled.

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

### Bold-graphic mode: a new lettering device every time

In the bold-graphic mode, large letters simply set in a typeface and placed in a band end up looking like "just text". So no template is fixed: for each poster, one manipulation applied to the large letters is invented from the subject of that event (`lettering_device` in `spec/modes.yaml`).

1. Pick a short, strong word from the event name.
2. Take one quality or movement from what the subject means.
3. Turn that meaning into one manipulation of the letters: cutting, assembling, overlapping, repeating, hiding, stretching, tucking information into the counters, and so on. A manipulation that is not on the list may be invented.
4. Use one manipulation per poster and draw the letters in code (SVG/CSS). No image generation is used.

Approved drafts are kept as cases, not reused as templates, and drafts in the same set do not share a manipulation. The four below were made for the same seminar with this procedure. From the left: overlapping (where AI and work meet), dot fill (scattered attempts gathering into something clear), repetition (one of the repeated tasks changes), turning (a change of direction). People's names, affiliations and the venue are written as OO, and the month and day as 0.

![Four bold-graphic drafts: overlapping, dot fill, repetition, turning](docs/example-6-lettering.png)

### Full-bleed graphic approach

Putting the picture in a box and the text in a separate plain area was judged to look like "a stock image with a caption", so an approach where the whole sheet is one graphic was added (`spec/rich.yaml`, `bin/rich.py`).

- The background gradient, translucent shapes and light, objects and small ornaments are generated as one image; the text and information parts (label pills, thin-ruled table, one translucent panel) are typeset on top in code.
- The layout is solved first to get the coordinates where text will sit (`python3 bin/rich.py zones posters/<name>`), and those coordinates go into the image prompt so the text zones stay calm. If the image ignores them, `bin/fit.py` flips or shifts the image and picks the quietest placement.
- Because text sits on the graphic, the check uses legibility instead of overlap: measured on the 20% of pixels least favourable to the text, contrast must be at least 3:1 for large text and 4.5:1 for small text.
- When the content is long and skeleton C is chosen, the image still covers the whole sheet and the image band becomes a text-free window.

| Mode | Character |
|---|---|
| Abstract shapes | Dark ground, large translucent shapes, gradient bars, concentric rings, dot grid. No objects |
| Glowing sphere | Dark ground, a glowing sphere with rings and sparkles |
| Brand-colour glass | Light ground, glass objects and shapes tinted with the organization's colour, information on a translucent panel |
| Photoreal glass | Light ground, close-up photoreal glass, information on a translucent panel |

The default is still the six style modes above. When the content you give is short, the first set of questions offers an eight-draft set instead (four full-bleed graphics plus four existing modes: bold graphic, dark ground + glowing graphic, light ground + large title, flat graphic/illustration), and it is made that way if you accept (`default_set` in `spec/modes.yaml`, `offer_when_short` in `spec/process.yaml`).

## Layout that fits the amount of content

Using the same skeleton for 100 characters and for 400 makes the poster look empty or cramped. So the skeleton is not picked by character count; each skeleton is actually solved and the best fit is chosen (`bin/fit.py`).

| Skeleton | Structure | Suits |
|:---|:---|:---|
| A | Full-bleed artwork, title above and information below | Little content, artwork that can carry text |
| B | Title, artwork band, information stacked | Little content |
| C | Short artwork band + information in two columns | Many talks or a long programme |

- Each skeleton has a minimum, base and maximum for type sizes, artwork height, gaps and margins. One adjustment ratio r stretches or shrinks them together to fit the canvas height (r = −1 all minimum, +1 all maximum).
- If the canvas is still not full at the maximum the skeleton is dropped as "too little content"; if it overflows at the minimum, as "too much content". Among the rest, the one with r closest to 0 wins.
- Leftover height goes to the artwork, not to the type. The artwork is generated after typesetting is fixed, to the artwork box the solver decided.
- A regression runs past verdicts (`bin/fit_regress.py`): on two inputs that had been rejected for thin content, C is not chosen; on two approved amounts, only C solves.

The numbers in the limit table and their sources are in the research report [reports/포스터 정보 레이아웃 설계 원리.md](reports/포스터%20정보%20레이아웃%20설계%20원리.md) (in Korean). The literature gives numbers only for hard limits such as minimum type size, hierarchy ratios, overlap and contrast; it gives none for "is the poster filled appropriately", so that part is being calibrated with human verdicts.

## Matching an organization's tone (brand kit)

Organizations usually keep posters in line with their CI, typeface and color tone. So there are two ways of choosing colors.

| Way | Where colors come from | How the six drafts differ |
|:---|:---|:---|
| Free palette (default) | 988 palettes built in advance | Each mode uses a different hue family |
| Organization's tone | Lightness steps of the brand colors | Same hue family; lightness and kind of artwork differ |

Put the material in a `brands/<org>/` folder and every draft picks colors and typefaces only from it. The fourth example above was made this way.

What you can provide (only what exists is used):

- logos (color and white versions)
- the organization's typeface files
- the CI manual (PDF)
- two to five posters the organization actually used
- a note describing the tone

The agent reads this material and the organization's official website, writes `brand.json`, and records a source for every value. The template is `brands/_template/brand.json`.

- **Color**: `bin/brand.py` expands each brand color into 11 lightness steps, and both typesetting and artwork prompts pick colors only from those. The secondary color is used for one or two accents.
- **Typeface**: the agent decides without asking. If the organization has a typeface it is used for titles; if not, `bin/fontmatch.py` measures which available typeface is closest to the lettering in the logo. Titles stay at Bold or heavier even when the organization's typeface is thin.
- **Logo**: proportions and colors are not changed; clear space and minimum size are kept; it sits on a plain ground.
- **Check**: `bin/check.py --brand <org>` checks logo size, proportions, clear space and the ground around it, and the share of brand-family colors on the poster.

Tying everything to the brand colors makes the six drafts look more alike. The differences come from lightness (light, mid, dark grounds) and from the kind of artwork. Logos, typefaces and CI material belong to the organization, so the `brands/` folder is not uploaded (only the template is).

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
| brand.yaml | Rules for building and applying an organization's brand kit |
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
python3 bin/brand.py <org>                                              # expand brand colors into 11 lightness steps
python3 bin/fontmatch.py <logo image> "<logo text>"                     # find the typeface closest to the logotype
python3 bin/check.py --brand <org> posters/<name> ...                   # include the brand check
python3 bin/upscale.py posters/<name> --size a2 [--bleed]               # enlarge the chosen draft to print size
bin/install_upscaler.sh                                                 # install the AI upscaler (optional, about 52 MB)
python3 bin/fit_regress.py                                              # layout solver regression against past verdicts
python3 bin/logoalpha.py <logo.jpg> <out.png>                           # remove the white background of a logo
```

`posters/ai-seminar/` holds the first example's content brief (`brief.yaml`), draft plan (`plans.yaml`) and typesetting script (`build.py`). `posters/demo2/` holds the second example, `posters/nuri2/` the third and `posters/kird-webinar/` the fourth (organization's tone).

## Limitations

- **It does not finish in one command.** The agent goes through planning, artwork, typesetting and checking in turn. The six example drafts took about 5 minutes for 4 to 5 images and about 20 minutes in total.
- **The first attempt does not pass as is.** The first example's six drafts are the result of fixes after feedback on color combinations (drafts 2 and 6), a title typeface (draft 5) and title line spacing (draft 4). For the second example, the first six drafts were judged to "look AI-made". The cause was drawing international cooperation as a globe and cooperation as people fitting puzzle pieces; those motifs were added to the prohibitions and the drafts were redone.
- **Measurement and taste are separate.** The check catches overlap and contrast, but a person has to judge whether artwork is trite and whether colors work together.
- **The first two examples do not pass every current check.** Checks were added each time feedback came in, and the earlier examples were approved by a person before that, so they were left as they are. In the first example 4 of 6 drafts fail (contrast of white text on light grounds, a title typeface, an empty band at the bottom). In the second example 3 of 6 fail on the gap between title and body. All six drafts of the third example pass.
- **Printing needs an upscaling step.** Generated artwork is 1536 pixels on its long side, which is 60 to 80 ppi at A2. `bin/upscale.py` has to enlarge the artwork 4x to pass 150 ppi. The AI upscaler (Real-ESRGAN) is installed separately with `bin/install_upscaler.sh`; without it the tool interpolates and reports a warning (no jagged pixels, but no added detail). CMYK conversion and crop marks are not done.
- **Only part of the checking is automated.** The script checks overlap, contrast, text size, margins, empty bands, title gap and title typefaces; rules such as even line spacing, color count and artwork area are still checked by a person.
- **Font paths in the typesetting files are specific to the author's machine.** On another computer the font paths in `build.py` need to be changed.
- **Photos in photo mode are generated images.** Draft 6 in all three examples uses a generated scene with no people.
- **What is not in this repository**: the reference posters used to extract the rules and the organization logos belong to others and were not uploaded. Logos are fetched from each organization's official website with `bin/fetchlogo.py`, so re-rendering an example as is leaves the logo area empty.
- **The layout solver runs on initial values.** The title maximum of 170 px, the top margin of 160 px and the artwork height ranges come from one or two verdicts. Skeleton C has only been solved in the regression, not made into drafts. Because the same content is solved with the same limit table, the text layout of the six drafts looks alike.
- **The lettering device of the bold-graphic mode is drawn anew in code for each poster.** It does not come out of a one-line prompt like generated artwork, and the first typeset result has to be looked at and corrected (in the four drafts above, the dot sizes of the second and the layout of the fourth were corrected once). How well a device connects to the subject's meaning cannot be judged by the measurement checks.

## Sources of included material

- Fonts (`fonts/`): Black Han Sans, Gasoek One, Bagel Fat One, Gothic A1, IBM Plex Sans KR, Hahmlet, Gowun Batang. All are SIL OFL 1.1, with the license file in each folder. Source: [google/fonts](https://github.com/google/fonts). Of these, Black Han Sans, Gasoek One and Bagel Fat One are not used for titles because their strokes clog at large sizes.
- Palette sources (`palettes/src/`): [dictionary-of-colour-combinations](https://github.com/mattdesl/dictionary-of-colour-combinations) (Sanzo Wada's dictionary of color combinations), [nice-color-palettes](https://github.com/Jam3/nice-color-palettes), [chromotome](https://github.com/kgolid/chromotome), and the [Tailwind CSS](https://github.com/tailwindlabs/tailwindcss) color scale. All are MIT licensed.
- Artwork in the example posters: generated with an OpenAI image model.
