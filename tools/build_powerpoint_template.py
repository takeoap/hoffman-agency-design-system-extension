#!/usr/bin/env python3
"""Build the Hoffman PowerPoint template (templates/powerpoint/Hoffman.potx).

The template is the PowerPoint-native form of the deck layout library: a theme
(brand colours + Poppins), one slide master, and named layouts whose
placeholders already sit at the slide type scale in CLAUDE.md §1 (1pt = 2px).

Standard library only. Geometry is authored in px on a 1920x1080 canvas and
converted to EMU, so it reads the same as templates/deck/Deck.dc.html.

    python3 tools/build_powerpoint_template.py            # writes the .potx + layouts.json
    python3 tools/build_powerpoint_template.py --pptx X   # also write a .pptx copy (for QA tools)

Edit the SPEC section, rebuild, then run `npm test`.
"""

import argparse
import json
import os
import zipfile
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, 'templates', 'powerpoint')
MEDIA_DIR = os.path.join(ROOT, 'assets', 'powerpoint')

EMU = 6350  # 1px on the 1920x1080 canvas (13.333in x 7.5in)
W, H, M = 1920, 1080, 72

# ---------------------------------------------------------------- brand tokens
NAVY, LIME, LAV, PURPLE, CYAN, TEAL = '182D43', 'D2EB00', 'CB65FF', '6103B9', '86FFF1', '145F7B'
PAPER, WHITE, SAND = 'FAFAF7', 'FFFFFF', 'F1EFE7'
NAVY800, NAVY600, NAVY500, NAVY400, NAVY200 = '12253A', '233E58', '35526F', '5A7591', 'C8D2DD'
STONE100, LIME700 = 'F3F2ED', '6B7800'

# Theme slots. accent1-6 is also the default chart series order.
THEME = [('dk1', NAVY), ('lt1', PAPER), ('dk2', NAVY500), ('lt2', SAND),
         ('accent1', NAVY), ('accent2', LIME), ('accent3', PURPLE), ('accent4', TEAL),
         ('accent5', LAV), ('accent6', CYAN), ('hlink', PURPLE), ('folHlink', NAVY500)]
SCHEME = {NAVY: 'tx1', PAPER: 'bg1', NAVY500: 'tx2', SAND: 'bg2', LIME: 'accent2',
          PURPLE: 'accent3', TEAL: 'accent4', LAV: 'accent5', CYAN: 'accent6'}
CUSTOM = [('White', WHITE), ('Navy 800', NAVY800), ('Navy 400', NAVY400), ('Navy 200', NAVY200),
          ('Stone 100', STONE100), ('Lime 700 (text on light)', LIME700)]

# Slide type scale in pt (CLAUDE.md §1: px / 2).
# A layout uses at most three of these (label / body / title); a stat or giant word is the allowed fourth.
LABEL, BODY, SUBHEAD, TITLE = 12, 18, 22, 40
STATEMENT, DIVIDER, COVER, CLOSING, GIANT, STAT = 62, 66, 88, 110, 180, 76

# Per-surface colour roles. Every pair clears WCAG AA at the size it is used.
SURFACES = {
    'paper':    dict(bg=PAPER,  fg=NAVY,  body=NAVY,    soft=NAVY500, label=NAVY500, accent=PURPLE, page=NAVY400, rule=NAVY200, slot=STONE100, logo='navy-lime'),
    'navy':     dict(bg=NAVY,   fg=PAPER, body=PAPER,   soft=NAVY200, label=NAVY200, accent=LIME,   page=NAVY200, rule=NAVY600, slot=NAVY800,  logo='white'),
    'lime':     dict(bg=LIME,   fg=NAVY,  body=NAVY,    soft=NAVY,    label=NAVY,    accent=PURPLE, page=NAVY,    rule=NAVY,    slot=WHITE,    logo='navy'),
    'purple':   dict(bg=PURPLE, fg=PAPER, body=PAPER,   soft=PAPER,   label=LIME,    accent=LIME,   page=PAPER,   rule=LAV,     slot=NAVY800,  logo='white'),
    'teal':     dict(bg=TEAL,   fg=PAPER, body=PAPER,   soft=PAPER,   label=CYAN,    accent=CYAN,   page=PAPER,   rule=CYAN,    slot=NAVY800,  logo='white'),
    'lavender': dict(bg=LAV,    fg=NAVY,  body=NAVY,    soft=NAVY,    label=NAVY,    accent=PURPLE, page=NAVY,    rule=NAVY,    slot=WHITE,    logo='white'),
    'cyan':     dict(bg=CYAN,   fg=NAVY,  body=NAVY,    soft=NAVY,    label=NAVY,    accent=PURPLE, page=NAVY,    rule=NAVY,    slot=WHITE,    logo='white'),
}

A = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
R = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
P = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


# ---------------------------------------------------------------- xml helpers
def clr(hexval, alpha=None):
    a = '<a:alpha val="%d"/>' % (alpha * 1000) if alpha is not None else ''
    if hexval in SCHEME:
        return '<a:schemeClr val="%s">%s</a:schemeClr>' % (SCHEME[hexval], a) if a else '<a:schemeClr val="%s"/>' % SCHEME[hexval]
    return '<a:srgbClr val="%s">%s</a:srgbClr>' % (hexval, a) if a else '<a:srgbClr val="%s"/>' % hexval


def fill(hexval, alpha=None):
    return '<a:solidFill>%s</a:solidFill>' % clr(hexval, alpha)


def xfrm(x, y, w, h):
    return '<a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>' % (x * EMU, y * EMU, w * EMU, h * EMU)


def rpr(tag, size, color, bold=False, italic=False, caps=False, spc=0, font=None):
    attrs = 'sz="%d" b="%d" i="%d"' % (round(size * 100), 1 if bold else 0, 1 if italic else 0)
    if caps:
        attrs += ' cap="all"'
    if spc:
        attrs += ' spc="%d"' % round(spc)
    latin = '<a:latin typeface="%s"/>' % (font or '+mn-lt')
    return '<a:%s %s>%s%s</a:%s>' % (tag, attrs, fill(color), latin, tag)


def level(n, size, color, bold=False, italic=False, caps=False, spc=0, font=None, align='l',
          ln=100, before=0, after=0, bullet=None, bullet_color=None, indent=0):
    """One <a:lvlNpPr>. `bullet` is None, a character, or 'num'. `indent` is the hanging indent in px."""
    mar = (n - 1) * 0 + indent
    out = '<a:lvl%dpPr marL="%d" indent="%d" algn="%s">' % (n, mar * EMU, -indent * EMU if bullet else 0, align)
    out += '<a:lnSpc><a:spcPct val="%d"/></a:lnSpc>' % (ln * 1000)
    out += '<a:spcBef><a:spcPts val="%d"/></a:spcBef><a:spcAft><a:spcPts val="%d"/></a:spcAft>' % (before * 100, after * 100)
    if bullet:
        out += '<a:buClr>%s</a:buClr>' % clr(bullet_color or color)
        out += '<a:buFont typeface="Arial"/>'
        out += '<a:buAutoNum type="arabicPeriod"/>' if bullet == 'num' else '<a:buChar char="%s"/>' % bullet
    else:
        out += '<a:buNone/>'
    out += rpr('defRPr', size, color, bold, italic, caps, spc, font)
    return out + '</a:lvl%dpPr>' % n


class Layout:
    """Collects shapes for one slide layout."""

    def __init__(self, name, surface, use, kind=None, base=None):
        self.name, self.surface, self.use, self.kind = name, surface, use, kind
        self.base = base or name.split(' ')[0]
        self.s = SURFACES[surface]
        self.shapes, self.media, self.index = [], [], []
        self._id = 1

    def nid(self):
        self._id += 1
        return self._id

    # -- placeholders ---------------------------------------------------------
    def text(self, role, ph, x, y, w, h, levels, prompt, anchor='t', box=None, inset=(0, 0, 0, 0),
             idx=None, words=None, alpha=None):
        sid = self.nid()
        ph_attr = 'type="%s"' % ph if idx is None else 'type="%s" idx="%d"' % (ph, idx)
        if ph == 'obj':
            ph_attr = 'idx="%d"' % idx
        sp_fill = fill(box, alpha) if box else ''
        ins = 'lIns="%d" tIns="%d" rIns="%d" bIns="%d"' % tuple(v * EMU for v in inset)
        self.shapes.append(
            '<p:sp><p:nvSpPr><p:cNvPr id="%d" name="%s"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph %s/></p:nvPr></p:nvSpPr><p:spPr>%s<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>%s</p:spPr>'
            '<p:txBody><a:bodyPr vert="horz" wrap="square" %s rtlCol="0" anchor="%s"><a:noAutofit/></a:bodyPr>'
            '<a:lstStyle>%s</a:lstStyle><a:p><a:r><a:rPr lang="en-US"/><a:t>%s</a:t></a:r></a:p></p:txBody></p:sp>'
            % (sid, escape(role), ph_attr, xfrm(x, y, w, h), sp_fill, ins, anchor, levels, escape(prompt)))
        self.index.append(dict(role=role, type=ph, idx=idx, prompt=prompt, **({'max_words': words} if words else {})))

    def picture(self, role, idx, x, y, w, h, prompt, slot=True):
        """Picture placeholder. No outline (it would frame the inserted image); photo slots get a quiet fill."""
        sid = self.nid()
        s = self.s
        sp_fill = fill(s['slot']) if slot else '<a:noFill/>'
        lab = NAVY200 if (slot and s['slot'] == NAVY800) else (NAVY500 if slot else s['soft'])
        self.shapes.append(
            '<p:sp><p:nvSpPr><p:cNvPr id="%d" name="%s"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="pic" idx="%d"/></p:nvPr></p:nvSpPr><p:spPr>%s<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>%s</p:spPr>'
            '<p:txBody><a:bodyPr lIns="%d" tIns="%d" rIns="%d" bIns="%d" anchor="ctr"><a:noAutofit/></a:bodyPr><a:lstStyle>%s</a:lstStyle>'
            '<a:p><a:r><a:rPr lang="en-US"/><a:t>%s</a:t></a:r></a:p></p:txBody></p:sp>'
            % (sid, escape(role), idx, xfrm(x, y, w, h), sp_fill, 24 * EMU, 24 * EMU, 24 * EMU, 24 * EMU,
               level(1, LABEL, lab, align='ctr'), escape(prompt)))
        self.index.append(dict(role=role, type='pic', idx=idx, prompt=prompt))

    def page_number(self, x=W - M - 100, align='r', color=None):
        sid = self.nid()
        self.shapes.append(
            '<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Slide number"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="sldNum" sz="quarter" idx="12"/></p:nvPr></p:nvSpPr><p:spPr>%s<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            '<p:txBody><a:bodyPr vert="horz" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="b"><a:noAutofit/></a:bodyPr><a:lstStyle>%s</a:lstStyle>'
            '<a:p><a:fld id="{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}" type="slidenum"><a:rPr lang="en-US"/><a:t>&#8249;#&#8250;</a:t></a:fld>'
            '<a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>'
            % (sid, xfrm(x, 1004, 100, 28), level(1, 10, color or self.s['page'], align=align)))

    # -- static art -----------------------------------------------------------
    def rect(self, x, y, w, h, color, name='Shape'):
        self.shapes.append(
            '<p:sp><p:nvSpPr><p:cNvPr id="%d" name="%s"/><p:cNvSpPr/><p:nvPr userDrawn="1"/></p:nvSpPr>'
            '<p:spPr>%s<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>%s<a:ln><a:noFill/></a:ln></p:spPr></p:sp>'
            % (self.nid(), name, xfrm(x, y, w, h), fill(color)))

    def image(self, filename, x, y, w, h, name):
        if filename not in self.media:
            self.media.append(filename)
        rid = 'rId%d' % (self.media.index(filename) + 2)
        self.shapes.append(
            '<p:pic><p:nvPicPr><p:cNvPr id="%d" name="%s" descr="%s"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>'
            '<p:nvPr userDrawn="1"/></p:nvPicPr><p:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            '<p:spPr>%s<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
            % (self.nid(), name, name, rid, xfrm(x, y, w, h)))

    def logo(self, x=M, y=964):
        self.image('logo-horizontal-%s.png' % self.s['logo'], x, y, 204, 44, 'The Hoffman Agency')

    def storyline(self):
        self.image('storyline-line-lime.png', 0, 0, W, H, 'Storyline')

    # -- shared text recipes --------------------------------------------------
    def eyebrow(self, x=M, y=M, w=1200, color=None, prompt='EYEBROW · 2-4 WORDS'):
        self.text('Eyebrow', 'body', x, y, w, 30, level(1, LABEL, color or self.s['label'], bold=True, caps=True, spc=150),
                  prompt, idx=13, words=4)

    def title(self, x, y, w, h, size=TITLE, color=None, anchor='t', ph='title', align='l',
              prompt='Headline with a point of view, max 8 words', box=None, inset=(0, 0, 0, 0), alpha=None, ln=82):
        track = -size * (3.0 if size >= 80 else 2.5 if size >= 50 else 2.0)
        self.text('Title', ph, x, y, w, h,
                  level(1, size, color or self.s['fg'], bold=True, spc=track, font='+mj-lt', ln=ln, align=align),
                  prompt, anchor=anchor, box=box, inset=inset, alpha=alpha, words=8)

    def header(self, w=1500, prompt='Headline with a point of view, max 8 words'):
        self.eyebrow()
        self.title(M, 116, w, 200, prompt=prompt)

    def body_levels(self, color=None, soft=None, size=BODY, listed=False, lead=False, after=8):
        """lvl1 paragraph (or bullet when `listed`, or bold lead when `lead`); lvl2 is the brand bullet / supporting line."""
        s = self.s
        color, soft = color or s['body'], soft or s['soft']
        if lead:
            return (level(1, size, color, bold=True, ln=95, after=6)
                    + level(2, size, soft, after=after + 8)
                    + level(3, size, soft, bullet='•', bullet_color=s['accent'], indent=30, after=after))
        if listed:
            return (level(1, size, color, bullet='•', bullet_color=s['accent'], indent=30, after=after + 4)
                    + level(2, size, soft, bullet='–', bullet_color=s['accent'], indent=30, after=after))
        return (level(1, size, color, after=after + 4)
                + level(2, size, color, bullet='•', bullet_color=s['accent'], indent=30, after=after)
                + level(3, size, soft, bullet='–', bullet_color=s['accent'], indent=30, after=after))

    # -- output ---------------------------------------------------------------
    def xml(self):
        t = ' type="%s"' % self.kind if self.kind else ''
        return (XML + '<p:sldLayout %s %s %s%s preserve="1" userDrawn="1"><p:cSld name="%s">'
                '<p:bg><p:bgPr>%s<a:effectLst/></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                '%s</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
                % (A, R, P, t, escape(self.name), fill(self.s['bg']), ''.join(self.shapes)))

    def rels(self):
        out = '<Relationship Id="rId1" Type="%s/slideMaster" Target="../slideMasters/slideMaster1.xml"/>' % REL
        for i, f in enumerate(self.media):
            out += '<Relationship Id="rId%d" Type="%s/image" Target="../media/%s"/>' % (i + 2, REL, f)
        return XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % out


# ============================================================ SPEC: the layouts
IMG = {  # art-direction prompt per slot shape: Type · Aspect · generate WxHpx (CLAUDE.md §4)
    'tall':   'Image · 4:5 · generate 1080×1350px — candid, natural light, warm grade, business-casual',
    'narrow': 'Image · 3:4 · generate 1080×1440px — candid, natural light, warm grade, business-casual',
    'half':   'Image · 1:1 · generate 1280×1280px — candid, natural light, warm grade, business-casual',
    'wide':   'Image · 16:9 · generate 1920×1080px — candid, natural light, warm grade, business-casual',
    'emoji':  'Fluent emoji',
}
COLS = [M, 680, 1288]  # three-column grid, 560 wide, 48 gutter


def build_layouts():
    L = []

    def add(name, surface, use, kind=None, base=None):
        lay = Layout(name, surface, use, kind, base)
        L.append(lay)
        return lay

    # ---- Covers -------------------------------------------------------------
    for surface in ('navy', 'lime'):
        y = add('L01 Cover · %s' % surface, surface, 'Open the deck. One idea, huge. No agenda, no body copy.', 'title')
        if surface == 'navy':
            y.storyline()
        else:
            y.picture('Emoji', 20, 1624, 84, 200, 200, IMG['emoji'], slot=False)
        y.eyebrow(prompt='CLIENT · ENGAGEMENT · DATE')
        y.title(M, 190, 1776, 520, COVER, anchor='b', ph='ctrTitle', prompt='The deck’s one idea.')
        y.text('Subtitle', 'subTitle', M, 742, 940, 140, level(1, BODY, y.s['soft'], after=0),
               'One line that frames the idea, max 14 words', idx=1, words=14)
        y.logo()
        y.page_number()

    # ---- Section dividers: one per colour, so each part of a deck owns a surface
    for surface in ('lime', 'purple', 'teal', 'lavender', 'cyan'):
        y = add('L02 Section · %s' % surface, surface, 'Start a new part. Rotate the colour from section to section.', 'secHead')
        y.picture('Emoji', 20, 1624, 84, 200, 200, IMG['emoji'], slot=False)
        y.text('Part', 'body', M, 372, 800, 34, level(1, LABEL, y.s['label'], bold=True, caps=True, spc=150), 'PART 01', idx=13, words=2)
        y.title(M, 424, 1560, 380, DIVIDER, prompt='Section name.')
        y.page_number()
    y = add('L32 Section · navy bar', 'navy', 'Start a new part with the spectrum edge bar instead of a colour flood.', 'secHead')
    for i, c in enumerate((LIME, CYAN, TEAL, PURPLE, LAV)):
        y.rect(0, i * 216, 16, 216, c, 'Spectrum bar')
    y.picture('Emoji', 20, 1624, 84, 200, 200, IMG['emoji'], slot=False)
    y.text('Part', 'body', 160, 372, 800, 34, level(1, LABEL, LIME, bold=True, caps=True, spc=150), 'PART 01', idx=13, words=2)
    y.title(160, 424, 1480, 380, DIVIDER, prompt='Section name.')
    y.page_number()

    # ---- Agenda -------------------------------------------------------------
    y = add('L03 Agenda · paper', 'paper', 'Table of contents. 3-5 items, titles only.')
    y.eyebrow(prompt='IN THIS DECK')
    y.text('Agenda items', 'body', M, 230, 940, 660,
           level(1, 24, NAVY, bold=True, bullet='num', bullet_color=PURPLE, indent=76, after=34, ln=92),
           'Agenda item, max 4 words', idx=1, anchor='ctr', words=20)
    y.title(1060, 380, 788, 320, 75, anchor='ctr', prompt='Agenda')
    y.page_number()

    # ---- Statements ---------------------------------------------------------
    y = add('L08 Statement + image · paper', 'paper', 'Land one point of view beside one emotive image.')
    y.picture('Image', 20, 1075, 0, 845, H, IMG['tall'])
    y.eyebrow(y=170, w=900)
    y.title(M, 218, 940, 500, 50, prompt='One claim, one italic word.')
    y.text('Support', 'body', M, 790, 800, 160, level(1, SUBHEAD, NAVY500, ln=95), 'Punchy support, max 14 words', idx=1, anchor='b', words=14)
    y.page_number(x=M, align='l')
    for surface in ('navy', 'purple'):
        y = add('L08 Statement · %s' % surface, surface, 'One bold claim on a full colour surface. Type-led; an emoji can carry the feeling.')
        y.picture('Emoji', 20, 1624, 84, 200, 200, IMG['emoji'], slot=False)
        y.eyebrow()
        y.title(M, 190, 1500, 560, STATEMENT, anchor='ctr', prompt='One bold claim.')
        y.text('Support', 'body', M, 790, 1200, 160, level(1, SUBHEAD, y.s['soft'], ln=95), 'Support line, max 14 words', idx=1, anchor='b', words=14)
        y.page_number()

    y = add('L09 Big-idea split · paper', 'paper', 'A campaign idea or strategic what-if, with a feeling beside it and one role line.')
    y.picture('Image', 20, 1152, 0, 768, H, IMG['narrow'])
    y.eyebrow(y=104, w=900)
    y.title(M, 152, 1000, 384, prompt='A provocative question or claim?')
    y.text('Setup', 'body', M, 560, 980, 210, level(1, BODY, NAVY500), 'The setup, max 30 words', idx=1, words=30)
    y.text('Role box', 'body', M, 800, 980, 136, level(1, BODY, NAVY, bold=True), 'Our role: one line', idx=14, anchor='ctr',
           box=LIME, inset=(32, 16, 32, 16), words=14)
    y.page_number(x=M, align='l')

    # ---- Image-led ----------------------------------------------------------
    y = add('L28 Split · navy, image left', 'navy', 'A claim and an image with equal weight.')
    y.picture('Image', 20, 0, 0, 960, H, IMG['half'])
    y.eyebrow(x=1032, y=220, w=800)
    y.title(1032, 268, 816, 300, prompt='A claim worth half the frame.')
    y.text('Body', 'body', 1032, 660, 800, 290, y.body_levels(color=NAVY200), 'Lead with the punchline, max 30 words', idx=1, anchor='b', words=30)
    y.page_number()
    y = add('L28 Split · paper, image right', 'paper', 'A claim and an image with equal weight (mirrored, light).')
    y.picture('Image', 20, 960, 0, 960, H, IMG['half'])
    y.eyebrow(y=220, w=800)
    y.title(M, 268, 816, 300, prompt='A claim worth half the frame.')
    y.text('Body', 'body', M, 660, 800, 290, y.body_levels(color=NAVY500), 'Lead with the punchline, max 30 words', idx=1, anchor='b', words=30)
    y.page_number(x=M, align='l')

    y = add('L27 Full-bleed image + panel', 'navy', 'One emotive beat carried by a photo. One line of type on a navy panel.')
    y.picture('Image', 20, 0, 0, W, H, IMG['wide'])
    y.title(0, 560, 1180, 520, 55, color=PAPER, prompt='One line over the image.', box=NAVY, alpha=90,
            inset=(M, 112, 64, 96))
    y.eyebrow(y=616, w=1000, color=LIME)
    y.page_number(x=M, align='l', color=NAVY200)

    for surface, attr in (('teal', CYAN), ('purple', LIME)):
        y = add('L29 Pull quote · %s' % surface, surface, 'A client voice that proves the work. One quote, max 20 words.')
        y.eyebrow(prompt='IN THEIR WORDS')
        y.text('Quote', 'body', M, 180, 1640, 620,
               level(1, 46, PAPER, italic=True, font='Libre Baskerville', ln=108), '“The quote, in their words.”',
               idx=1, anchor='ctr', words=20)
        y.text('Attribution', 'body', M, 840, 1200, 60, level(1, LABEL, attr, bold=True, caps=True, spc=150),
               'NAME · ROLE, COMPANY', idx=14, words=8)
        y.page_number()

    # ---- Content workhorses -------------------------------------------------
    y = add('L17 Title + body + image · paper', 'paper', 'The default content slide: a headline, a short argument, one image.')
    y.picture('Image', 20, 1200, 0, 720, H, IMG['narrow'])
    y.header(w=1050)
    y.text('Body', 'body', M, 350, 1040, 618, y.body_levels(), 'Lead with the punchline. Tab for bullets (max 3, 6 words each).', idx=1, words=45)
    y.page_number(x=M, align='l')

    y = add('L48 Photo + list · paper', 'paper', 'The workhorse plan slide: a full-height photo beside a short list and one highlighted line.')
    y.picture('Image', 20, 0, 0, 768, H, IMG['narrow'])
    y.eyebrow(x=840, w=1000)
    y.title(840, 116, 1008, 200)
    y.text('List', 'body', 840, 350, 1008, 460, y.body_levels(lead=True), 'Heading. Tab for supporting lines and bullets.', idx=1, words=45)
    y.text('Highlight', 'body', 840, 838, 1008, 122, level(1, BODY, NAVY, bold=True), 'One highlighted line, max 14 words', idx=14,
           anchor='ctr', box=LIME, inset=(32, 12, 32, 12), words=14)
    y.page_number()

    y = add('L11 Three columns + images · paper', 'paper', 'Three parallel points, each with a picture. Equal weight.')
    y.header()
    for i, x in enumerate(COLS):
        y.picture('Image %d' % (i + 1), 20 + i, x, 350, 560, 350, IMG['wide'])
        y.text('Column %d' % (i + 1), 'body', x, 728, 560, 240, y.body_levels(lead=True), 'Bold lead. Tab for one supporting line.',
               idx=(1, 14, 15)[i], words=24)
    y.page_number()

    for surface in ('paper', 'navy'):
        y = add('L37 Three numbered points · %s' % surface, surface, 'Three parallel points with a lighter touch than cards.')
        y.header()
        for i, x in enumerate(COLS):
            if i:
                y.rect(x - 49, 380, 2, 570, y.s['rule'], 'Rule')
            y.text('Number %d' % (i + 1), 'body', x, 372, 400, 200, level(1, 80, y.s['accent'], bold=True, spc=-240, ln=82),
                   '0%d' % (i + 1), idx=16 + i, words=1)
            y.text('Point %d' % (i + 1), 'body', x, 600, 520, 360, y.body_levels(lead=True), 'Point title. Tab for one line.',
                   idx=(1, 14, 15)[i], words=18)
        y.page_number()

    y = add('L18 Two cards · purple', 'purple', 'Two parallel stories or options on a colour surface. Equal weight.')
    y.eyebrow()
    y.title(M, 116, 1500, 200)
    y.text('Card A', 'body', M, 350, 864, 618, Layout('x', 'paper', '').body_levels(lead=True), 'Card title. Tab for the premise.',
           idx=1, box=WHITE, inset=(52, 48, 52, 48), words=40)
    y.text('Card B', 'body', 984, 350, 864, 618, Layout('x', 'navy', '').body_levels(lead=True), 'Card title. Tab for the premise.',
           idx=14, box=NAVY, inset=(52, 48, 52, 48), words=40)
    y.page_number()

    y = add('L26 Values · teal', 'teal', 'Partnership principles or ways of working. 3-4 one-line statements.')
    y.eyebrow(y=372, w=760)
    y.title(M, 420, 800, 330, prompt='The relationship we promise.')
    y.text('Values', 'body', 960, 190, 888, 700, level(1, SUBHEAD, PAPER, after=36, ln=95), 'One value per paragraph, one line each', idx=1,
           anchor='ctr', words=48)
    y.page_number()

    # ---- Data ---------------------------------------------------------------
    for surface in ('paper', 'navy'):
        y = add('L19 Stat strip · %s' % surface, surface, 'Prove it with numbers. Max 3 stats; the biggest is the one that matters.')
        y.header()
        num = NAVY if surface == 'paper' else LIME
        for i, x in enumerate(COLS):
            if i:
                y.rect(x - 49, 380, 2, 520, y.s['rule'], 'Rule')
            y.text('Stat %d' % (i + 1), 'body', x, 350, 540, 280, level(1, STAT, num, bold=True, spc=-228, ln=82), '2.3×', idx=16 + i,
                   anchor='b', words=1)
            y.text('Label %d' % (i + 1), 'body', x, 656, 520, 244, level(1, LABEL, y.s['label'], bold=True, caps=True, spc=150, after=10)
                   + level(2, BODY, y.s['soft']), 'STAT LABEL, MAX 4 WORDS', idx=(1, 14, 15)[i], words=4)
        y.page_number()

    y = add('L41 Chart + takeaway · paper', 'paper', 'One chart or table and the finding it proves.')
    y.header(prompt='The finding, not the chart title')
    y.text('Chart or table', 'obj', M, 350, 1120, 618, y.body_levels(), 'Insert a native chart or table', idx=1)
    y.text('Takeaway', 'body', 1240, 350, 608, 618, y.body_levels(lead=True), 'What this means. Tab for up to 3 short points.', idx=14,
           box=WHITE, inset=(44, 44, 44, 44), words=40)
    y.page_number()

    y = add('L24 Table · paper', 'paper', 'A reference table or full-width chart, when the artefact itself is the point.')
    y.header()
    y.text('Table or chart', 'obj', M, 350, 1776, 618, y.body_levels(), 'Insert a native table or chart', idx=1)
    y.page_number()

    # ---- Punchline, Q&A, closing ---------------------------------------------
    y = add('L45 Punchline · navy', 'navy', 'One hinge word, set enormous. The loudest moment in the deck.')
    y.picture('Emoji', 20, 1600, 760, 220, 220, IMG['emoji'], slot=False)
    y.text('Setup', 'body', M, 226, 1400, 70, level(1, SUBHEAD, PAPER, bold=True), 'The setup, max 5 words', idx=1, words=5)
    y.title(M, 306, 1500, 480, GIANT, color=LIME, prompt='BUT')
    y.page_number()

    y = add('L51 Q&A · purple', 'purple', 'The questions moment. Almost no text; the emoji carry the energy.')
    y.title(160, 290, 1600, 320, 100, anchor='ctr', align='ctr', prompt='Q&A')
    for i in range(3):
        y.picture('Emoji %d' % (i + 1), 20 + i, 645 + i * 230, 680, 170, 170, IMG['emoji'], slot=False)
    y.page_number()

    y = add('L30 Closing · navy', 'navy', 'Sign off with a giant word or short imperative, plus how to reach you.')
    y.storyline()
    y.title(M, 210, 1250, 520, CLOSING, anchor='b', prompt='Let’s talk.')
    y.text('Contact', 'body', M, 764, 900, 120, level(1, BODY, NAVY200, after=4), 'name@hoffman.com · hoffman.com', idx=1, words=10)
    y.logo()
    y.page_number()

    # ---- Utilities ----------------------------------------------------------
    for surface in ('paper', 'navy'):
        y = add('Title only · %s' % surface, surface, 'A headline over a diagram or composition you build by hand.', 'titleOnly', base='Title only')
        y.header()
        y.page_number()
    y = add('Blank · paper', 'paper', 'Empty canvas with page number only.', 'blank', base='Blank')
    y.page_number()
    return L


# ============================================================ package parts
def theme_xml():
    colours = ''.join('<a:%s><a:srgbClr val="%s"/></a:%s>' % (k, v, k) for k, v in THEME)
    fonts = ''.join('<a:%sFont><a:latin typeface="Poppins"/><a:ea typeface=""/><a:cs typeface=""/></a:%sFont>' % (k, k) for k in ('major', 'minor'))
    custom = ''.join('<a:custClr name="%s"><a:srgbClr val="%s"/></a:custClr>' % (escape(n), v) for n, v in CUSTOM)
    fmt = ('<a:fmtScheme name="Hoffman"><a:fillStyleLst>' + '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' * 3 + '</a:fillStyleLst>'
           '<a:lnStyleLst>' + ''.join('<a:ln w="%d" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:prstDash val="solid"/></a:ln>' % w for w in (9525, 19050, 28575)) + '</a:lnStyleLst>'
           '<a:effectStyleLst>' + '<a:effectStyle><a:effectLst/></a:effectStyle>' * 3 + '</a:effectStyleLst>'
           '<a:bgFillStyleLst>' + '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' * 3 + '</a:bgFillStyleLst></a:fmtScheme>')
    # Default shape: flat navy, no outline or shadow, paper text. Default line: navy hairline.
    defaults = ('<a:objectDefaults><a:spDef><a:spPr><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:ln><a:noFill/></a:ln></a:spPr>'
                '<a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle><a:defPPr algn="l"><a:defRPr sz="1600"><a:solidFill><a:schemeClr val="bg1"/></a:solidFill></a:defRPr></a:defPPr></a:lstStyle></a:spDef>'
                '<a:lnDef><a:spPr><a:ln w="19050"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill></a:ln></a:spPr><a:bodyPr/><a:lstStyle/></a:lnDef>'
                '<a:txDef><a:spPr><a:noFill/></a:spPr><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0"><a:noAutofit/></a:bodyPr>'
                '<a:lstStyle><a:defPPr algn="l"><a:defRPr sz="1600"/></a:defPPr></a:lstStyle></a:txDef></a:objectDefaults>')
    return (XML + '<a:theme %s name="The Hoffman Agency"><a:themeElements><a:clrScheme name="Hoffman">%s</a:clrScheme>'
            '<a:fontScheme name="Hoffman">%s</a:fontScheme>%s</a:themeElements>%s<a:extraClrSchemeLst/><a:custClrLst>%s</a:custClrLst></a:theme>'
            % (A, colours, fonts, fmt, defaults, custom))


def master_xml(n_layouts):
    paper = Layout('master', 'paper', '')

    def ph(sid, name, attr, x, y, w, h, anchor, levels, prompt, field=None):
        run = ('<a:fld id="{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}" type="slidenum"><a:rPr lang="en-US"/><a:t>&#8249;#&#8250;</a:t></a:fld><a:endParaRPr lang="en-US"/>'
               if field else '<a:r><a:rPr lang="en-US"/><a:t>%s</a:t></a:r>' % escape(prompt))
        return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="%s"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph %s/></p:nvPr></p:nvSpPr>'
                '<p:spPr>%s<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr><p:txBody><a:bodyPr vert="horz" wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="%s"><a:noAutofit/></a:bodyPr>'
                '<a:lstStyle>%s</a:lstStyle><a:p>%s</a:p></p:txBody></p:sp>' % (sid, name, attr, xfrm(x, y, w, h), anchor, levels, run))

    shapes = (ph(2, 'Title', 'type="title"', M, 116, 1500, 200, 't', '', 'Headline with a point of view')
              + ph(3, 'Body', 'type="body" idx="1"', M, 350, 1776, 618, 't', '', 'Body copy')
              + ph(4, 'Slide number', 'type="sldNum" sz="quarter" idx="12"', W - M - 100, 1004, 100, 28, 'b',
                   level(1, 10, NAVY400, align='r'), '', field=True))
    title_style = level(1, TITLE, NAVY, bold=True, spc=-TITLE * 2.0, font='+mj-lt', ln=82)
    body_style = paper.body_levels() + ''.join(level(n, BODY, NAVY500, bullet='–', bullet_color=PURPLE, indent=30, after=8) for n in range(4, 10))
    other = '<a:defPPr><a:defRPr lang="en-US"/></a:defPPr>' + ''.join(
        '<a:lvl%dpPr marL="0" algn="l"><a:defRPr sz="1600"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/></a:defRPr></a:lvl%dpPr>' % (n, n) for n in range(1, 10))
    ids = ''.join('<p:sldLayoutId id="%d" r:id="rId%d"/>' % (2147483649 + i, i + 1) for i in range(n_layouts))
    return (XML + '<p:sldMaster %s %s %s><p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg><p:spTree>'
            '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            '%s</p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
            '<p:sldLayoutIdLst>%s</p:sldLayoutIdLst><p:txStyles><p:titleStyle>%s</p:titleStyle><p:bodyStyle>%s</p:bodyStyle><p:otherStyle>%s</p:otherStyle></p:txStyles></p:sldMaster>'
            % (A, R, P, shapes, ids, title_style, body_style, other))


def presentation_xml():
    levels = ''.join('<a:lvl%dpPr marL="0" algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1"><a:defRPr sz="1600" kern="1200">'
                     '<a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl%dpPr>' % (n, n)
                     for n in range(1, 10))
    return (XML + '<p:presentation %s %s %s saveSubsetFonts="1"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
            '<p:sldIdLst><p:sldId id="256" r:id="rId6"/></p:sldIdLst><p:sldSz cx="%d" cy="%d"/><p:notesSz cx="6858000" cy="9144000"/>'
            '<p:defaultTextStyle><a:defPPr><a:defRPr lang="en-US"/></a:defPPr>%s</p:defaultTextStyle></p:presentation>'
            % (A, R, P, W * EMU, H * EMU, levels))


def first_slide_xml(cover):
    """One empty cover slide so a new deck opens on the Hoffman cover."""
    shapes, sid = '', 1
    for item in cover.index:
        sid += 1
        attr = 'type="%s"' % item['type'] if item['idx'] is None else 'type="%s" idx="%d"' % (item['type'], item['idx'])
        shapes += ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="%s"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph %s/></p:nvPr></p:nvSpPr>'
                   '<p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>' % (sid, escape(item['role']), attr))
    return (XML + '<p:sld %s %s %s><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>%s</p:spTree></p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>' % (A, R, P, shapes))


def rels(items):
    return XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % ''.join(
        '<Relationship Id="%s" Type="%s" Target="%s"/>' % i for i in items)


def write_package(path, layouts, template):
    main = 'template' if template else 'presentation'
    ct = ('<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
          '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.%s.main+xml"/>'
          '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
          '<Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
          '<Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>'
          '<Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>'
          '<Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>'
          '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>' % main)
    ct += ''.join('<Override PartName="/ppt/slideLayouts/slideLayout%d.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>' % (i + 1)
                  for i in range(len(layouts)))
    parts = {
        '[Content_Types].xml': XML + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">%s</Types>' % ct,
        '_rels/.rels': rels([('rId1', REL + '/officeDocument', 'ppt/presentation.xml'),
                             ('rId2', 'http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties', 'docProps/core.xml'),
                             ('rId3', REL + '/extended-properties', 'docProps/app.xml')]),
        'docProps/core.xml': XML + ('<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" '
                                    'xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>The Hoffman Agency — presentation template</dc:title>'
                                    '<dc:creator>The Hoffman Agency</dc:creator></cp:coreProperties>'),
        'docProps/app.xml': XML + ('<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office PowerPoint</Application>'
                                   '<PresentationFormat>Widescreen</PresentationFormat><Slides>1</Slides><AppVersion>16.0000</AppVersion></Properties>'),
        'ppt/presentation.xml': presentation_xml(),
        'ppt/_rels/presentation.xml.rels': rels([('rId1', REL + '/slideMaster', 'slideMasters/slideMaster1.xml'), ('rId2', REL + '/presProps', 'presProps.xml'),
                                                 ('rId3', REL + '/viewProps', 'viewProps.xml'), ('rId4', REL + '/theme', 'theme/theme1.xml'),
                                                 ('rId5', REL + '/tableStyles', 'tableStyles.xml'), ('rId6', REL + '/slide', 'slides/slide1.xml')]),
        'ppt/presProps.xml': XML + '<p:presentationPr %s %s %s/>' % (A, R, P),
        'ppt/viewProps.xml': XML + ('<p:viewPr %s %s %s><p:normalViewPr><p:restoredLeft sz="15620"/><p:restoredTop sz="94660"/></p:normalViewPr>'
                                    '<p:slideViewPr><p:cSldViewPr snapToGrid="0"><p:cViewPr varScale="1"><p:scale><a:sx n="100" d="100"/><a:sy n="100" d="100"/></p:scale><p:origin x="0" y="0"/></p:cViewPr>'
                                    '<p:guideLst/></p:cSldViewPr></p:slideViewPr><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>' % (A, R, P)),
        'ppt/tableStyles.xml': XML + '<a:tblStyleLst %s def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>' % A,
        'ppt/theme/theme1.xml': theme_xml(),
        'ppt/slideMasters/slideMaster1.xml': master_xml(len(layouts)),
        'ppt/slideMasters/_rels/slideMaster1.xml.rels': rels(
            [('rId%d' % (i + 1), REL + '/slideLayout', '../slideLayouts/slideLayout%d.xml' % (i + 1)) for i in range(len(layouts))]
            + [('rId%d' % (len(layouts) + 1), REL + '/theme', '../theme/theme1.xml')]),
        'ppt/slides/slide1.xml': first_slide_xml(layouts[0]),
        'ppt/slides/_rels/slide1.xml.rels': rels([('rId1', REL + '/slideLayout', '../slideLayouts/slideLayout1.xml')]),
    }
    media = set()
    for i, lay in enumerate(layouts):
        parts['ppt/slideLayouts/slideLayout%d.xml' % (i + 1)] = lay.xml()
        parts['ppt/slideLayouts/_rels/slideLayout%d.xml.rels' % (i + 1)] = lay.rels()
        media.update(lay.media)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in ['[Content_Types].xml'] + sorted(k for k in parts if k != '[Content_Types].xml'):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))  # fixed stamp: rebuilds are byte-stable
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, parts[name].encode('utf-8'))
        for f in sorted(media):
            info = zipfile.ZipInfo('ppt/media/' + f, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(os.path.join(MEDIA_DIR, f), 'rb') as fh:
                z.writestr(info, fh.read())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--pptx', help='also write a .pptx copy of the template to this path (for python-pptx / LibreOffice QA)')
    args = ap.parse_args()
    layouts = build_layouts()
    names = [l.name for l in layouts]
    assert len(names) == len(set(names)), 'duplicate layout name'
    potx = os.path.join(OUT_DIR, 'Hoffman.potx')
    write_package(potx, layouts, template=True)
    if args.pptx:
        write_package(args.pptx, layouts, template=False)
    index = dict(
        template='templates/powerpoint/Hoffman.potx', canvas='13.333in x 7.5in (1920x1080 px, 1pt = 2px)', fonts=['Poppins', 'Libre Baskerville (italic only)'],
        theme_colors={k: '#' + v for k, v in THEME},
        type_scale_pt=dict(label=LABEL, body=BODY, subhead=SUBHEAD, title=TITLE, statement=STATEMENT, divider=DIVIDER, cover=COVER, closing=CLOSING),
        layouts=[dict(name=l.name, base=l.base, surface=l.surface, use=l.use, placeholders=l.index) for l in layouts])
    with open(os.path.join(OUT_DIR, 'layouts.json'), 'w', encoding='utf-8') as fh:
        json.dump(index, fh, indent=2, ensure_ascii=False)
        fh.write('\n')
    print('Wrote %s (%d layouts) and layouts.json' % (os.path.relpath(potx, ROOT), len(layouts)))


if __name__ == '__main__':
    main()
