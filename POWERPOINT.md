# Hoffman decks in PowerPoint

Use this file when the output is a real PowerPoint file: building in the PowerPoint
add-in (Claude, ChatGPT), restyling an existing deck, or turning data into slides.
It is the PowerPoint-native form of `CLAUDE.md` + `LAYOUTS.md`, in points and layout
names instead of CSS. Where this file and the HTML deck template disagree, this file
wins for PowerPoint.

## 1. Start from the template

- **Open `templates/powerpoint/Hoffman.potx` first**, then work in that deck. The add-in
  builds from the open file's theme and layouts, so everything below is already in it.
- **Restyling an existing deck?** Apply the template to it (Design ▸ Themes ▸ Browse for
  Themes ▸ `Hoffman.potx`), then follow Procedure A.
- **Fonts:** Poppins and Libre Baskerville must be installed (files in `fonts/`). When the
  deck leaves the building, turn on PowerPoint's "Embed fonts in the file" save option or
  send a PDF; otherwise recipients see substitute fonts.
- **Decide the mode before writing** (`CLAUDE.md §12`). Presenter = live, at most 15 words
  a slide, detail in the Notes pane. Document = stands alone, denser, short bullets. One
  mode per deck.
- See every layout at a glance: `templates/powerpoint/Hoffman-layouts.jpg`. A filled
  example of each is in `Hoffman-layout-gallery.pptx`; `layouts.json` lists every
  placeholder and its word cap.

## 2. Colour

Theme colours, and the text that passes contrast on each surface:

| Theme slot | Colour | Hex | As a surface, type is | Accent / italic word |
|---|---|---|---|---|
| Text 1, Accent 1 | Navy | `#182D43` | Paper | Lime |
| Background 1 | Paper | `#FAFAF7` | Navy (Navy 500 `#35526F` for secondary) | Purple |
| Accent 2 | Lime | `#D2EB00` | Navy | Purple |
| Accent 3 | Purple | `#6103B9` | Paper | Lime |
| Accent 4 | Teal | `#145F7B` | Paper | Cyan |
| Accent 5 | Lavender | `#CB65FF` | Navy | Purple (large type only) |
| Accent 6 | Cyan | `#86FFF1` | Navy | Purple |

- **One dominant colour per slide.** Variety comes from moving through the palette across
  the deck, not from mixing colours on one slide.
- **Never lime or cyan text on a light surface.** For a lime-toned label on paper use
  Lime 700 `#6B7800` (in the theme's custom colours); otherwise navy.
- White cards sit on paper; never paper on paper. No gradients, glows or shadows.

## 3. Type (points; 1pt = 2px on the 1920x1080 canvas)

| Tier | Size | Notes |
|---|---|---|
| Eyebrow, label, attribution | 12pt | Bold, UPPERCASE, wide tracking |
| Body, lead, bullets | 18pt | Never below 15pt; a bold lead and its line share one size |
| Support line, values, setup | 22pt | |
| Content title | 40pt | Bold, max 8 words, 1-2 lines |
| Statement / section title | 62-66pt | 50pt when the claim shares the frame with an image |
| Cover | 88pt | 1-2 lines |
| Closing / punchline word | 110-180pt | |
| Stat number | 76pt | Max 5 characters so it stays on one line |

- **At most three sizes on a slide**, plus one giant number or word. The layouts already
  comply: type into the placeholders and do not resize them.
- **Text does not shrink to fit.** If copy overflows a placeholder, cut words or split the
  slide. Never reduce the font size.
- **The italic word:** select one word in the headline and set it to Libre Baskerville,
  Italic, not bold, in the accent colour from the table above. One per headline. Never
  set Baskerville upright.
- Sentence case. No full stop needed on labels; headlines may end with one for rhythm.

## 4. Layouts

Pick a layout by the slide's job. Names are exactly as they appear in PowerPoint.

| Job | Layout | Notes |
|---|---|---|
| Open the deck | `L01 Cover · navy` · `L01 Cover · lime` | Title + one line. Navy carries the Storyline. |
| Start a section | `L02 Section · lime` · `L02 Section · purple` · `L02 Section · teal` · `L02 Section · lavender` · `L02 Section · cyan` · `L32 Section · navy bar` | One or two words. A different colour for each section. |
| Contents | `L03 Agenda · paper` | 3-5 items, titles only. |
| One claim + image | `L08 Statement + image · paper` | Claim, 14-word support, one photo. |
| One claim, type-led | `L08 Statement · navy` · `L08 Statement · purple` | Optional emoji top right. |
| An idea with a role line | `L09 Big-idea split · paper` | Setup max 30 words; role box one line. |
| Claim and image, equal weight | `L28 Split · navy, image left` · `L28 Split · paper, image right` | Alternate the two for rhythm. |
| A photo carries the slide | `L27 Full-bleed image + panel` | One line on the navy panel. |
| Client voice | `L29 Pull quote · teal` · `L29 Pull quote · purple` | Max 20 words. |
| Default content slide | `L17 Title + body + image · paper` | First paragraph plain; press Tab for bullets. |
| Plan or update | `L48 Photo + list · paper` | Bold heading, Tab for its line; one highlight box. |
| Three parallel points | `L11 Three columns + images · paper` · `L37 Three numbered points · paper` · `L37 Three numbered points · navy` | Bold lead, Tab for one line. |
| Two options or stories | `L18 Two cards · purple` | Equal weight. |
| Principles | `L26 Values · teal` | 3-4 one-liners. |
| Proof in numbers | `L19 Stat strip · paper` · `L19 Stat strip · navy` | Max 3 stats. |
| A chart or table with its finding | `L41 Chart + takeaway · paper` | Native chart; the title states the finding. |
| A reference table | `L24 Table · paper` | Max one or two per deck. |
| The loudest moment | `L45 Punchline · navy` | One word. Once per deck. |
| Questions | `L51 Q&A · purple` | |
| Close | `L30 Closing · navy` | Giant word or short imperative + contact. |
| Free composition | `Title only · paper` · `Title only · navy` · `Blank · paper` | For diagrams you build by hand. |

Not every HTML layout has a PowerPoint twin yet. If none fits, build on `Title only`
with theme colours, the type sizes above, and a 0.5in (72px) margin.

## 5. Rhythm: variety without chaos

Apply these across the whole deck. They are starting values; tune them with use.

1. **Never the same layout twice in a row.** Colour variants of one layout count as the same.
2. **No more than three paper slides in a row.** Break the run with a colour or navy
   layout, an image-led layout, or a stat slide.
3. **Each section owns a colour.** Use its `L02 Section` divider, and reuse that colour
   inside the section only for a statement or quote.
4. **One loud slide per section** (`L08 Statement` on colour, `L45`, `L51`), and one
   `L45` per deck.
5. **An image-led layout at least every fourth slide** (`L08 + image`, `L09`, `L27`,
   `L28`, `L48`, `L11`).
6. **One emoji slot filled per slide**, except `L51`. No emoji stacks.
7. **Bookend:** cover and closing share a surface.

## 6. Procedure A: restyle an existing deck

1. Apply the template. Do not change any fact, number, name or quote.
2. Decide the mode from how the deck will be used and state it.
3. For each slide, name its job in one line, then pick the layout from the table in §4
   and switch the slide to it (Home ▸ Layout).
4. Move content into the placeholders. Rewrite the headline to max 8 words with a point
   of view; keep the original meaning.
5. If the content does not fit: Presenter mode moves detail to the Notes pane; Document
   mode splits the slide. Never shrink type.
6. Delete leftover text boxes, old logos, footers, source lines and decorative shapes.
7. Where a layout has an image slot and no image exists, leave the slot empty and write
   `IMAGE:` plus the art direction and a generation prompt in the Notes pane.
8. Recolour existing charts and tables to the theme (§7). Keep them native.
9. Run the rhythm rules (§5) over the full sequence and swap layouts where they break.
10. Run the checks in §9.

## 7. Procedure B: build a deck from data

For analysis decks built from an export. The chart rules are provisional and will be
finalised against a real export.

1. Find the story first: one headline finding, then 3-5 supporting findings. Each
   finding becomes one slide; the rest goes to an appendix.
2. Suggested spine: `L01 Cover` → `L08 Statement` (the headline finding) → `L19 Stat strip`
   (the 3 numbers that matter) → `L02 Section` per theme, each with `L41 Chart + takeaway`
   slides → `L37` or `L48` (implications) → `L30 Closing`.
3. **Native charts only**, so they stay editable. Never paste a picture of a chart.
4. **The slide title states the finding** ("Nine in ten already use AI"), not the chart
   name. Leave the chart's own title off.
5. **Colour:** series take the theme order: navy, lime, purple, teal, lavender, cyan.
   One series is navy. To highlight one bar or line, make it purple and the rest
   Navy 200 `#C8D2DD`. Lime and cyan are bar fills only, never lines or labels on light.
6. Label data directly, 14pt or larger. No legend for a single series. No gridlines, 3D,
   shadows or gradients. Max 6 categories per chart; group the tail as "Other".
7. Sources and method go in the Notes pane, not on the slide.

## 8. Brand devices in PowerPoint

- **Images:** picture slots show `Image · aspect · generate W×H px`. Insert the photo into
  the slot so it crops to fill. Candid, natural light, warm grade, business-casual.
- **Fluent emoji:** PNGs in `assets/powerpoint/emoji/` (67 by name, e.g. `rocket.png`).
  Insert into an `Emoji` slot. They do not animate in PowerPoint.
- **Annotations:** SVGs in `assets/annotations/`. They arrive black; set Graphics Fill to
  a brand colour that contrasts with the text and background. One or two per slide.
- **Storyline:** already in `L01 Cover · navy` and `L30 Closing · navy`. Do not place the
  line by hand, shrink it or use it as a divider. The boxed monogram
  (`assets/powerpoint/storyline-navy-lime.png`) may sit in a corner of a light slide.
- **Logo:** already on covers and closing. Elsewhere use `assets/powerpoint/logo-horizontal-*.png`:
  white on navy and on any colour, navy on lime, navy + lime on paper.
- **Spectrum bar:** only via `L32 Section · navy bar`. Do not draw other colour bars.
- **Speaker notes:** use the Notes pane. In Presenter mode every slide gets notes.

## 9. Check before handing over

- [ ] Every slide uses a named layout; no stray text boxes at the edges.
- [ ] Fonts are Poppins and Libre Baskerville italic only; no size below 12pt.
- [ ] At most three type sizes per slide (plus one giant number or word).
- [ ] Every text/background pair is in the §2 table.
- [ ] Headline max 8 words; one italic word at most.
- [ ] Rhythm rules (§5) hold across the sequence.
- [ ] One mode throughout; Presenter decks have notes.
- [ ] Charts and tables are native and use theme colours.
- [ ] No sources, footnotes or placeholder captions left on slides.

## 10. Instructions to paste into the add-in

Paste this into the add-in's Instructions field so it applies to every conversation:

```
Build Hoffman decks only from the layouts in the open Hoffman template; pick each by the
slide's job and never use the same layout twice in a row. Poppins for all text; one
headline word in Libre Baskerville Italic in the surface's accent colour. Sizes: labels
12pt, body 18pt, titles 40pt, statements 62-66pt, cover 88pt; max three sizes per slide;
never shrink text to fit, cut words or split the slide instead. Headlines max 8 words
with a point of view. One dominant colour per slide; a different section colour for each
section; no more than three paper slides in a row. Navy text on paper, lime, lavender and
cyan; paper text on navy, purple and teal; never lime or cyan text on a light surface.
Native charts in theme colours; the slide title states the finding. Sources and detail
go in speaker notes. Never change facts, numbers or quotes when restyling.
```
