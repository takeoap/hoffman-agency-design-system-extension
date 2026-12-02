# Changelog

## 2026-12-02

### Changed

- README: added an "Ownership and credits" section. It credits Nicolas Chan as the
  original author, names the current owner and maintainer, says how to propose
  changes, and links the upstream repository this fork comes from.

## 2026-12-01

### What these changes improve

Decks are now built in PowerPoint itself, so the brand ships as a real PowerPoint
template instead of only as HTML and written rules. The colour guidance no longer
recommends pairs that fail its own contrast rule, and several rules that
contradicted each other across files now say one thing.

### Added

- `templates/powerpoint/Hoffman.potx`: a native PowerPoint template with the brand
  theme (colours, Poppins), one master and 35 named layouts at the slide type scale.
  Also a filled layout gallery deck, a contact sheet and `layouts.json`.
- `POWERPOINT.md`: rules for real PowerPoint files, in points and layout names. It
  includes deck rhythm rules, a procedure for restyling an existing deck, a
  procedure for building a deck from data, and a short block to paste into the
  add-in's Instructions field.
- `assets/powerpoint/`: PNG exports of the logos, the Storyline and the 67 Fluent emoji.
- `tools/build_powerpoint_template.py` and `tools/build_powerpoint_gallery.py`.
- Validator checks: every PowerPoint layout is listed in `POWERPOINT.md`, and the
  text-accent token clears WCAG AA on paper and white.

### Fixed

- `--fg-accent` pointed at `#A7BC00`, described as the WCAG-safe lime for text on
  light. It is 2.1:1 on white. It now points at a new `--tha-lime-700` (`#6B7800`,
  4.7:1 on paper); `#A7BC00` stays as a non-text accent. Docs updated to match.
- The example of an allowed colour pairing ("lavender on teal") is 2.3:1. Replaced
  with pairs that pass.
- Lavender was listed as a dark surface taking white type (3.1:1). It now takes navy
  type everywhere.
- Link hover on light surfaces went purple to lavender (2.9:1). It now goes to navy.
- Logo on navy: the deck template, `LAYOUTS.md`, `DESIGN.md` and `CLAUDE.md` used or
  allowed the white + lime reverse, which the logo rules call deprecated. All now
  use the 1-colour white logo on navy.
- Emoji rules: the "max 3, never as bullets" rule is now scoped to unicode emoji typed
  into copy; Fluent emoji on slides follow `CLAUDE.md` section 8.
- Statement title size was given as three different ranges. `LAYOUTS.md` and the
  template comment now match `CLAUDE.md` section 1.
- `CLAUDE.md` section 0 now names the slide-only expressive devices (spectrum bar,
  textured cards, cascade boxes, rounded image cells, ambient motion) with a budget,
  and says the SOPs win where the HTML template disagrees.

### Decisions to confirm

- The darker text lime (`#6B7800`) is new. If lime-toned text on light should
  not exist at all, point `--fg-accent` at navy instead.
- White logo on navy follows the written logo rule. If the white + lime reverse is
  still wanted, revert that change and update the logo rule instead.
- The rhythm numbers in `POWERPOINT.md` section 5 and the device budget in
  `CLAUDE.md` section 0 are starting values.

## 2026-07-03

### What these changes improve

This fork is easier to use because the catalog now matches the files people can
actually open. It no longer points to a missing keynote template, and the brand
guidelines deck is listed with the correct 58-slide count.

End users should see fewer broken links and less confusion. The previews,
templates, and README files now describe what is really included in this repo.

For Neekchan, the original repo owner, this is not a redesign or a change to the
Hoffman brand system. It is cleanup around the fork: stale generated metadata,
old file names, and missing validation have been corrected so future changes are
easier to review and compare with upstream.

The repo is also easier to maintain because `npm run validate` can catch these
small catalog mistakes before they reach users again.

### Fixed

- Made `_ds_manifest.json` match the current files in this fork.
- Removed the old `templates/keynote` catalog entry because that folder is not included here.
- Updated the brand guidelines deck listing from 52 slides to 58 slides.
- Fixed the website UI kit README so it lists the files that actually exist.
- Made the image-placeholder checklist clearer: placeholders should say what image is needed, how to frame it, and what size to generate.
- Clarified that `references/` is private source material and may not be present in shared copies of the repo.
- Documented that Poppins and Libre Baskerville are self-hosted, while JetBrains Mono, M PLUS 2, and Noto Sans still load from Google Fonts unless they are self-hosted later.

### Added

- Added `CONTRIBUTING.md` so maintainers know what to edit, what is generated, and how to check their work.
- Added `npm run validate` and `npm test`.
- Added a dependency-free validator that checks common sources of repo drift: missing files, stale catalog entries, wrong slide counts, and README links that point nowhere.
- Added `ui_kits/app/`, a product/app UI kit with React primitives for forms, navigation, feedback, data display, disclosure, and progress states, plus a dashboard demo card.
- Added `LLM_ENTRYPOINT.md`, `ANTI_PATTERNS.md`, and `ui_kits/app/COMPONENTS.md` so Claude, ChatGPT, and similar agents can route tasks, avoid common design failures, and use the product UI primitives correctly.
- Added `npm run smoke` for dependency-free catalog HTML and bundle export smoke checks.
- Clarified the README's LLM usage section so it works when the README is the only file pasted or attached to Claude/ChatGPT.
- Added a README comparison section that explains how this fork differs from Neekchan's original version.
