#!/usr/bin/env python3
"""Build the layout gallery deck (templates/powerpoint/Hoffman-layout-gallery.pptx).

One slide per layout in Hoffman.potx, filled with sample copy, so a person or an
LLM can see every layout and so rendering checks have real content to measure.
Needs python-pptx and Pillow (the template itself builds with the standard library).

    python3 tools/build_powerpoint_gallery.py
"""

import os
import re
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml import parse_xml
from pptx.util import Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_powerpoint_template as B  # noqa: E402

FONT = os.path.join(B.ROOT, 'fonts', 'Poppins-SemiBold.ttf')
EMOJI = os.path.join(B.ROOT, 'assets', 'powerpoint', 'emoji')

# Sample copy per layout base. Keys are placeholder roles; "\n" starts a paragraph,
# a leading "\t" indents one level, *word* is the Baskerville-italic emphasis.
COPY = {
    'L01': {'Eyebrow': 'Client · engagement · 2026', 'Title': 'Complexity in.\n*Clarity* out.', 'Subtitle': 'A short, confident line that frames the single idea of this deck.', 'Emoji': 'sparkles'},
    'L02': {'Part': 'Part 01', 'Title': 'The *situation.*', 'Emoji': 'compass'},
    'L32': {'Part': 'Part 02', 'Title': 'The *opportunity.*', 'Emoji': 'rocket'},
    'L03': {'Eyebrow': 'In this deck', 'Agenda items': 'The landscape\nYour audience\nOur ideas\nWhat success looks like', 'Title': 'Agenda'},
    'L08 Statement + image': {'Eyebrow': 'Point of view', 'Title': 'Trust matters more than *attention.*', 'Support': 'Anyone can be loud. We make you worth listening to.'},
    'L08 Statement': {'Eyebrow': 'Point of view', 'Title': 'Counsel without conviction is just *consulting.*', 'Support': 'We turn opinion into the influence that moves markets.', 'Emoji': 'direct-hit'},
    'L09': {'Eyebrow': 'Builders', 'Title': 'What if the category’s hardest idea became the one people *repeat?*',
            'Setup': 'The category hides in specs and acronyms, so the audience tunes out — and the better story sits unspoken, quietly losing ground.',
            'Role box': 'Our role: find the story buried in the product and make it impossible to ignore.'},
    'L28': {'Eyebrow': 'The approach', 'Title': 'From complex to *compelling.*', 'Body': 'We make sense of complexity, turning the technical and the nuanced into stories that earn attention.'},
    'L27': {'Eyebrow': 'The approach', 'Title': 'Put the story *in* the room.'},
    'L29': {'Eyebrow': 'In their words', 'Quote': '“They didn’t make us louder. They made us worth quoting.”', 'Attribution': 'Mira Chen · VP Brand & Infrastructure'},
    'L17': {'Eyebrow': 'Builders · Idea 01', 'Title': 'The Build *Story.*', 'Body': 'Take the unseen work behind the product and turn it into a story the market actually wants to read.\n\tHero feature story and data hook\n\tOriginal research report\n\tAnalyst and media toolkit'},
    'L48': {'Eyebrow': 'The plan', 'Title': 'Momentum across *three* fronts.',
            'List': 'Thought leadership\n\tLeaders’ insights shaping a unique point of view\nProduct launches\n\tFlagship launches in new markets\nCreative campaigns\n\tMultimarket, culture-led work',
            'Highlight': 'More partnerships and brand stages coming soon.'},
    'L11': {'Eyebrow': 'What we heard', 'Title': 'Same behaviour. *Different* hunger.',
            'Column 1': 'Practitioners want proof\n\tPrice still decides the shortlist.', 'Column 2': 'Buying is a team sport\n\tConsensus is the real lead.',
            'Column 3': 'The category is consolidating\n\tDemand for platform people can standardise on.'},
    'L37': {'Eyebrow': 'Our approach', 'Title': 'Three beats, *one* rhythm.', 'Number 1': '01', 'Number 2': '02', 'Number 3': '03',
            'Point 1': 'Listen first\n\tStart from the market, not the brief.', 'Point 2': 'Sharpen the idea\n\tCut until one thing is unmistakable.',
            'Point 3': 'Make it travel\n\tBuild it to move across every market.'},
    'L18': {'Eyebrow': 'Ongoing stories', 'Title': 'Two stories already in *motion.*',
            'Card A': 'When the old way breaks down\n\tAs the old approach stops keeping up, teams quietly lose time, budget and momentum to workarounds no one signed off.',
            'Card B': 'What good looks like\n\tBuyers now time decisions around the trend — watching the market and deciding when to commit.'},
    'L26': {'Eyebrow': 'How we work', 'Title': 'Your brand × Hoffman *partnership.*',
            'Values': 'A partnership built on trust and candour.\nRespect and professionalism in every interaction.\nA collaborative partner in your success.\nCommunication above all — proactive, clear, consistent.'},
    'L19': {'Eyebrow': 'The proof', 'Title': 'Outcomes, not *outputs.*', 'Stat 1': '2.3×', 'Stat 2': '38.2M', 'Stat 3': '14',
            'Label 1': 'Tier-1 pickup', 'Label 2': 'Earned reach', 'Label 3': 'Markets live'},
    'L41': {'Eyebrow': 'By the numbers', 'Title': 'Nine in ten already reach for *AI.*', 'Takeaway': 'What this means\n\tAdoption is no longer the story. Trust is.\n\t\tDaily use leads weekly use\n\t\tOnly 2% never use it'},
    'L24': {'Eyebrow': 'Scope of work · Jul–Dec 2026', 'Title': 'What we *commit* to.'},
    'L45': {'Setup': 'Yes. There’s always a', 'Title': 'BUT', 'Emoji': 'eyes'},
    'L51': {'Title': 'Q&A', 'Emoji 1': 'raising-hands', 'Emoji 2': 'person-raising-hand', 'Emoji 3': 'speech-balloon'},
    'L30': {'Title': 'Let’s *talk.*', 'Contact': 'hello@hoffman.com · hoffman.com'},
    'Title only': {'Eyebrow': 'How it works', 'Title': 'From scattered noise to a *single* signal.'},
    'Blank': {},
}


def copy_for(layout):
    name = layout['name'].split(' · ')[0]
    return COPY.get(name) or COPY[layout['base']]


def placeholder_card(w, h, label, dark):
    """The standard image placeholder (CLAUDE.md §4): dashed frame + Type · Aspect · generate WxH label."""
    scale = 960 / max(w, h)
    cw, ch = int(w * scale), int(h * scale)
    bg, ink = ((18, 37, 58), (200, 210, 221)) if dark else ((243, 242, 237), (53, 82, 111))
    img = Image.new('RGB', (cw, ch), bg)
    d = ImageDraw.Draw(img)
    inset, dash = 18, 14
    for x in range(inset, cw - inset, dash * 2):
        d.line([(x, inset), (min(x + dash, cw - inset), inset)], fill=ink, width=2)
        d.line([(x, ch - inset), (min(x + dash, cw - inset), ch - inset)], fill=ink, width=2)
    for y in range(inset, ch - inset, dash * 2):
        d.line([(inset, y), (inset, min(y + dash, ch - inset))], fill=ink, width=2)
        d.line([(cw - inset, y), (cw - inset, min(y + dash, ch - inset))], fill=ink, width=2)
    font = ImageFont.truetype(FONT, 22)
    head, _, hint = label.partition(' — ')
    for i, line in enumerate([head, hint]):
        tw = d.textlength(line, font=font)
        while tw > cw - 80 and len(line) > 8:
            line = line[:-2]
            tw = d.textlength(line + '…', font=font)
        d.text(((cw - d.textlength(line, font=font)) / 2, ch / 2 - 30 + i * 34), line, fill=ink, font=font)
    return img


def write_text(ph, text, accent):
    tf = ph.text_frame
    for i, line in enumerate(text.split('\n')):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.level = len(line) - len(line.lstrip('\t'))
        for j, seg in enumerate(re.split(r'\*(.+?)\*', line.lstrip('\t'))):
            if not seg:
                continue
            run = para.add_run()
            run.text = seg
            if j % 2:  # the one italic word: Libre Baskerville italic, regular weight, accent colour
                run.font.name, run.font.italic, run.font.bold = 'Libre Baskerville', True, False
                run.font.color.rgb = RGBColor.from_string(accent)


def add_chart(slide, ph):
    """A native, editable chart in the placeholder's frame. Series colour comes from the theme (accent 1 = navy)."""
    data = CategoryChartData()
    data.categories = ['Daily', 'Weekly', 'Monthly', 'Never']
    data.add_series('How often you reach for AI (%)', (86, 10, 2, 2))
    frame = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, ph.left, ph.top, ph.width, ph.height, data)
    chart = frame.chart
    chart.has_legend, chart.has_title = False, False
    chart.font.size = Pt(14)
    chart.value_axis.visible = False
    chart.value_axis.has_major_gridlines = False
    chart.category_axis.reverse_order = True
    chart.category_axis.format.line.fill.background()
    plot = chart.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.font.bold = True
    ph._element.getparent().remove(ph._element)


def add_table(slide, ph):
    """A native table; the default table style picks up navy from the theme."""
    rows = [('Deliverable', 'Market A', 'Market B'), ('Strategic counsel and account management', 'Monthly', 'Monthly'),
            ('Media engagements', '6', '6'), ('Content development and pitching', '4', '3'), ('Quarterly measurement report', 'Yes', 'Yes')]
    frame = slide.shapes.add_table(len(rows), 3, ph.left, ph.top, ph.width, int(ph.height * 0.72))
    table = frame.table
    table.columns[0].width = int(ph.width * 0.6)
    table.columns[1].width = table.columns[2].width = int(ph.width * 0.2)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = value
            cell.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
    ph._element.getparent().remove(ph._element)


def add_page_number(slide):
    slide.shapes._spTree.append(parse_xml(
        '<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<p:nvSpPr><p:cNvPr id="99" name="Slide number"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldNum" sz="quarter" idx="12"/></p:nvPr></p:nvSpPr>'
        '<p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:fld id="{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}" type="slidenum"><a:rPr lang="en-US"/><a:t>&#8249;#&#8250;</a:t></a:fld>'
        '<a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>'))


def main():
    layouts = B.build_layouts()
    index = [dict(name=l.name, base=l.base, surface=l.surface, placeholders=l.index) for l in layouts]
    tmp = tempfile.mkdtemp()
    src = os.path.join(tmp, 'template.pptx')
    B.write_package(src, layouts, template=False)
    prs = Presentation(src)
    # drop the starter cover slide; the gallery adds one slide per layout
    sld = prs.slides._sldIdLst[0]
    prs.part.drop_rel(sld.rId)
    prs.slides._sldIdLst.remove(sld)

    for n, (meta, layout) in enumerate(zip(index, prs.slide_layouts)):
        assert layout.name == meta['name'], (layout.name, meta['name'])
        slide = prs.slides.add_slide(layout)
        copy = copy_for(meta)
        surface = B.SURFACES[meta['surface']]
        by_idx = {(p.placeholder_format.idx): p for p in slide.placeholders}
        for item in meta['placeholders']:
            ph = by_idx.get(item['idx'] if item['idx'] is not None else 0)
            if ph is None:
                continue
            value = copy.get(item['role'])
            if item['type'] == 'pic':
                if 'Emoji' in item['role']:
                    path = os.path.join(EMOJI, '%s.png' % (value or 'sparkles'))
                else:
                    path = os.path.join(tmp, 'ph-%d-%d.png' % (n, item['idx']))
                    placeholder_card(ph.width, ph.height, item['prompt'], surface['slot'] == B.NAVY800).save(path)
                ph.insert_picture(path)
            elif item['type'] == 'obj':
                (add_chart if meta['base'] == 'L41' else add_table)(slide, ph)
            elif value:
                card = {'Card A': B.PURPLE, 'Card B': B.LIME}.get(item['role'])
                write_text(ph, value, card or surface['accent'])
        add_page_number(slide)
        slide.notes_slide.notes_text_frame.text = '%s — %s' % (meta['name'], next(l.use for l in layouts if l.name == meta['name']))

    out = os.path.join(B.OUT_DIR, 'Hoffman-layout-gallery.pptx')
    prs.save(out)
    print('Wrote %s (%d slides)' % (os.path.relpath(out, B.ROOT), len(prs.slides)))


if __name__ == '__main__':
    main()
