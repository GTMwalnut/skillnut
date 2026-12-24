"""Turns a filled-in copy of icp-questionnaire-template.md into a Word file the client can complete.

    python build_icp_questionnaire.py questions.md "Client - ICP Questionnaire.docx" [--google] [--blank]

--google  options in a three-column table, ready to upload to Google Docs and turn into checklists
--blank   allow leftover [placeholders], for a blank master copy
Needs python-docx. Reads one file, writes one file, uses no network.

Lines: "# title", "## section", "? question (hint)", "[] option | option", "_ label" (a blank line to write on).
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

NAVY, GREY = RGBColor(0x1F, 0x2A, 0x44), RGBColor(0x59, 0x59, 0x59)
NS = nsdecls("w", "w14")
FONT = '<w:rFonts w:ascii="MS Gothic" w:eastAsia="MS Gothic" w:hAnsi="MS Gothic" w:hint="eastAsia"/>'
BOX = (f'<w:sdt {NS}><w:sdtPr><w14:checkbox><w14:checked w14:val="0"/>'
       '<w14:checkedState w14:val="2612" w14:font="MS Gothic"/><w14:uncheckedState w14:val="2610" w14:font="MS Gothic"/>'
       f'</w14:checkbox></w:sdtPr><w:sdtContent><w:r><w:rPr>{FONT}</w:rPr><w:t>&#x2610;</w:t></w:r></w:sdtContent></w:sdt>')
WIDTH = 70  # characters on one answer line


def parse(text):
    """[(kind, value)] in document order; stops on a line it does not understand."""
    items = []
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            items.append(("section", line[3:]))
        elif line.startswith("# "):
            items.append(("title", line[2:]))
        elif line.startswith("? "):
            m = re.match(r"(.+?\?)\s*(\(.+\))?$", line[2:])
            if not m:
                sys.exit(f"line {n}: write a question as '? Question? (hint)'")
            items.append(("question", (m[1], m[2])))
        elif line.startswith("[] "):
            items.append(("options", [o.strip() for o in line[3:].split("|") if o.strip()]))
        elif line == "_" or line.startswith("_ "):
            items.append(("blank", line[1:].strip()))
        elif not any(k == "section" for k, _ in items):
            items.append(("text", line))
        else:
            sys.exit(f"line {n}: not a question, option or blank: {line[:60]}")
    asked = False
    for i, (kind, _) in enumerate(items):
        if kind == "question" and (i + 1 == len(items) or items[i + 1][0] not in ("options", "blank")):
            sys.exit(f"no way to answer: {items[i][1][0]}")
        asked = asked or kind == "question"
    if not asked or items[0][0] != "title":
        sys.exit("the file needs a '# title' first and at least one question")
    return items


def style(doc, name, size, bold=False, color=None, before=0, after=0, keep=False):
    st = doc.styles[name]
    st.font.name, st.font.size, st.font.bold = "Calibri", Pt(size), bold
    fonts = st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in [a for a in fonts.attrib if "Theme" in a]:
        del fonts.attrib[a]
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(a), "Calibri")
    if color is not None:
        st.font.color.rgb = color
    f = st.paragraph_format
    f.space_before, f.space_after, f.keep_with_next = Pt(before), Pt(after), keep


def build(items, google):
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2)
    s.top_margin = s.bottom_margin = Cm(1.9)
    style(doc, "Normal", 11, after=4)
    style(doc, "Title", 22, True, NAVY, after=4)
    style(doc, "Heading 1", 14, True, NAVY, before=22, keep=True)
    border = doc.styles["Title"].element.pPr.find(qn("w:pBdr"))
    if border is not None:
        doc.styles["Title"].element.pPr.remove(border)
    indent = Cm(0) if google else Cm(0.8)
    number = 0
    for i, (kind, value) in enumerate(items):
        more = i + 1 < len(items) and items[i + 1][0] in ("options", "blank")   # keep an answer on one page
        if kind == "title":
            doc.add_paragraph(value, style="Title")
            doc.core_properties.title, doc.core_properties.author = value, ""
        elif kind == "section":
            doc.add_heading(value, 1)
        elif kind == "text":
            doc.add_paragraph(value)
        elif kind == "question":
            number += 1
            p = doc.add_paragraph()
            f = p.paragraph_format
            f.space_before, f.space_after, f.keep_with_next = Pt(15), Pt(5), True
            if not google:
                f.left_indent, f.first_line_indent = indent, -indent
                f.tab_stops.add_tab_stop(indent)
            p.add_run(f"{number}.{' ' if google else chr(9)}{value[0]}").bold = True
            if value[1]:
                r = p.add_run("  " + value[1])
                r.font.color.rgb, r.font.size = GREY, Pt(10)
        elif kind == "options" and google:
            t = doc.add_table(rows=(len(value) + 2) // 3, cols=3)
            t.autofit = False
            for j, option in enumerate(value):
                t.cell(j // 3, j % 3).paragraphs[0].add_run(option)
            for row in t.rows:
                for c in row.cells:
                    c.width = Cm(5.6)
                    c.paragraphs[0].paragraph_format.space_after = Pt(1)
                    c.paragraphs[0].paragraph_format.keep_with_next = more
        else:
            p = doc.add_paragraph()
            f = p.paragraph_format
            f.left_indent, f.space_after, f.line_spacing, f.keep_with_next = indent, Pt(7), 1.25, more
            if kind == "options":
                for option in value:
                    p._p.append(parse_xml(BOX))
                    p.add_run("\u00a0" + option.replace(" ", "\u00a0") + "     ")
            else:
                line = "_" * max(12, WIDTH - len(value))
                if value:
                    p.add_run(value + " ")
                if google:
                    p.add_run(line)
                else:
                    p._p.append(parse_xml(
                        f'<w:sdt {NS}><w:sdtPr><w:showingPlcHdr/><w:text/></w:sdtPr><w:sdtContent><w:r><w:rPr>'
                        f'<w:color w:val="8A8A8A"/></w:rPr><w:t>{line}</w:t></w:r></w:sdtContent></w:sdt>'))
    p = doc.add_paragraph("Completed by: " + "_" * 28 + "     Date: " + "_" * 18)
    p.paragraph_format.space_before = Pt(26)
    return doc, number


def main():
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2 or flags - {"--google", "--blank"}:
        sys.exit(__doc__)
    text, out = Path(args[0]).read_text(encoding="utf-8-sig"), Path(args[1])
    left = sorted(set(re.findall(r"\[[^\]]+\]", text)))
    if left and "--blank" not in flags:
        sys.exit("fill these in first: " + ", ".join(left))
    if out.exists():
        sys.exit(f"{out.name} already exists; it may hold the client's answers. Use a new name.")
    doc, count = build(parse(text), "--google" in flags)
    doc.save(str(out))
    print(f"{count} questions written to {out.name}")


if __name__ == "__main__":
    main()
