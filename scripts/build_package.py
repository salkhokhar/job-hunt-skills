#!/usr/bin/env python3
"""Build a tailored 1-page resume + cover letter (DOCX and PDF) from JSON specs.

Usage:
  python build_package.py --config profile_config.json spec.json [outdir]
  python build_package.py --lint spec.json [answers.md ...]

Dependencies:
  pip install python-docx pypdf
  LibreOffice (soffice) in PATH for DOCX -> PDF conversion (optional: passes --docx-only if absent)

Includes banned-term enforcement and a Humanizer AI-writing linter.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

ACCENT = "1F3864"

AI_STRONG = [
    (r"\bnot (?:just|only|merely|simply)\b[^.;]{0,90}?\bbut\b", "§1 not-just-X-but-Y contrast"),
    (r"\b(?:it|this|that)(?:'s| is) not\b[^.;]{0,60}?[,;]\s*(?:it|this|that)(?:'s| is)\b", "§1 it's-not-X-it's-Y contrast"),
    (r"—|(?<=\S) (?:–|-{1,2}) |(?<!\d)–(?!\d)", "§8 dash used as a connector"),
    (r"\b(?:delv\w*|tapestry|testament|showcas\w*|underscor\w*|pivotal|meticulous\w*|vibrant|interplay|intricac\w*|intricate|garner\w*|bolster\w*|deep dive)\b", "§12 stock AI word"),
    (r"\b(?:let's dive|dive into|without further ado|here's the thing|here's what you need)\b", "§4 staged run-up"),
    (r"\b(?:at its core|the real question|what really matters|the heart of the matter|fundamentally)\b", "§3 deep-sounding saying"),
    (r"\b(?:plays? an? (?:key|crucial|pivotal|vital|critical) role|marking a\b|setting the stage|evolving landscape|indelible|lasting legacy|enduring legacy)\b", "§13 inflated significance"),
    (r"\b(?:nestled|breathtaking|world-class|cutting-edge|game-chang\w*|revolutioni[sz]\w*|seamless\w*|unparalleled|best-in-class)\b", "§16 sales language"),
    (r"\b(?:i hope this helps|let me know if|great question|certainly!|of course!)", "§22 chatbot residue"),
]

AI_SOFT = [
    (r"\w+ rather than \w+ing\b", "§1 X-rather-than-Y contrast"),
    (r",\s*(?:ensuring|highlighting|emphasizing|reflecting|symbolizing|fostering|cultivating|contributing to|enabling|driving|empowering|resulting in)\b", "§15 -ing rider bolted onto a fact"),
    (r"\b(?:crucial|enhanc\w*|robust|valuable|additionally|align(?:s|ed)? with|landscape)\b", "§12 overused AI word"),
    (r"(?<!api )\bkey\b(?! vault)", '§12 "key" as an adjective'),
    (r"\b(?:leverag\w*|spearhead\w*|passionate|synerg\w*|holistic|innovative|dynamic|transformative|state-of-the-art|results-driven|detail-oriented|proven track record|thrilled|esteemed|excited to)\b", "resume stock word"),
    (r"\b(?:serves as|stands as|functions as|acts as|boasts)\b", "§18 avoids is/has"),
    (r"\b(?:could potentially|might arguably|possibly|it is possible that)\b", "§9 stacked qualifier"),
    (r"[“”]", "§21 curly quotes"),
]


def ai_tells(labelled):
    strong, soft = [], []
    for label, text in labelled:
        if not text:
            continue
        for pats, out in ((AI_STRONG, strong), (AI_SOFT, soft)):
            for pat, name in pats:
                for m in re.finditer(pat, text, re.I):
                    a, b = max(0, m.start() - 30), min(len(text), m.end() + 30)
                    out.append(f"{name} [{label}]: ...{text[a:b].strip()}...")
    return strong, soft


def repeated_openings(resume_spec, letter_spec):
    flags = []
    for exp in resume_spec.get("experience", []):
        bullets = exp.get("bullets", [])
        firsts = [b.split()[0].lower().strip(",") for b in bullets if b.strip()]
        org = exp.get("company", "role")
        for w in sorted(set(firsts)):
            if firsts.count(w) > 2:
                flags.append(f'§7 {firsts.count(w)} {org} bullets start with "{w.capitalize()}": vary verbs')
    sents = [
        x.strip()
        for p in letter_spec.get("paragraphs", [])
        for x in re.split(r"(?<=[.!?])\s+", p)
        if x.strip()
    ]
    run = 1
    for i in range(1, len(sents)):
        run = run + 1 if sents[i].split()[0].lower() == sents[i - 1].split()[0].lower() else 1
        if run == 3:
            flags.append(f'§7 three sentences in a row in letter start with "{sents[i].split()[0]}"')
    return flags


def check(spec, cfg):
    r, L = spec["resume"], spec.get("letter") or {}
    prose = [r.get("summary", "")]
    for exp in r.get("experience", []):
        prose.extend(exp.get("bullets", []))
        if exp.get("note"):
            prose.append(exp["note"])
    prose.extend(L.get("paragraphs", []))

    every = list(prose)
    for label, vals in r.get("skills", []):
        every.append(f"{label} {vals}")
    text = " ".join(every).lower()

    banned = cfg.get("banned_terms", [])
    hits = [
        b
        for b in banned
        if (re.search(r"\b" + re.escape(b.lower()) + r"\b", text) if b.isalnum() and b.isupper() else b.lower() in text)
    ]
    company = (spec.get("company") or "").lower()
    for client in cfg.get("confidential_clients", []):
        if re.search(r"\b" + re.escape(client.lower()) + r"\b", text) and client.lower() not in company:
            hits.append(client)
    for sk in cfg.get("skills_only_terms", []):
        if sk.lower() in " ".join(prose).lower():
            hits.append(f"{sk} (outside Skills)")
    if cfg.get("no_percent_in_summary", True) and "%" in r.get("summary", ""):
        hits.append("percentage in summary")
    if hits:
        raise SystemExit(f"Banned content: {hits}")

    labelled = [("summary", r.get("summary", ""))]
    for exp in r.get("experience", []):
        org = exp.get("company", "exp")
        for i, b in enumerate(exp.get("bullets", []), 1):
            labelled.append((f"{org} #{i}", b))
    for i, p in enumerate(L.get("paragraphs", []), 1):
        labelled.append((f"letter p{i}", p))

    role = (spec.get("role") or "").strip()
    if role:
        labelled = [(k, v.replace(role, "the role")) for k, v in labelled]

    strong, soft = ai_tells(labelled)
    soft += repeated_openings(r, L)
    if strong:
        raise SystemExit("AI-writing tells (humanizer) - rewrite and rebuild:\n  " + "\n  ".join(strong))
    return soft


def _border_bottom(par):
    ppr = par._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", ACCENT)):
        b.set(qn(k), v)
    bdr.append(b)
    ppr.append(bdr)


def _link(par, text, url, size=None):
    rid = par.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    c = OxmlElement("w:color")
    c.set(qn("w:val"), ACCENT)
    rpr.append(c)
    if size:
        for tag in ("w:sz", "w:szCs"):
            s = OxmlElement(tag)
            s.set(qn("w:val"), str(int(round(size * 2))))
            rpr.append(s)
    r.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    h.append(r)
    par._p.append(h)


class ResumeDoc:
    def __init__(self, pt=10.5, tight=False):
        self.pt, self.tight = pt, tight
        margin = 0.55 if tight else 0.6
        d = self.d = Document()
        sec = d.sections[0]
        sec.page_width, sec.page_height = Inches(8.5), Inches(11)
        sec.left_margin = sec.right_margin = Inches(margin)
        sec.top_margin = sec.bottom_margin = Inches(0.45 if tight else 0.5)
        self.width = 8.5 - 2 * margin
        st = d.styles["Normal"]
        st.font.name = "Calibri"
        st.font.size = Pt(pt)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        pf = st.paragraph_format
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.line_spacing = 1.0
        for name in ("List Bullet", "List Number"):
            d.styles[name].font.size = Pt(pt)

    def p(self, text="", bold=False, italic=False, size=None, align=None, after=0, before=0, color=None, keep=False):
        par = self.d.add_paragraph()
        if text:
            r = par.add_run(text)
            r.bold = bold
            r.italic = italic
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = RGBColor.from_string(color)
        pf = par.paragraph_format
        pf.space_after = Pt(after)
        pf.space_before = Pt(before)
        pf.keep_with_next = keep
        if align is not None:
            par.alignment = align
        return par

    def section(self, title):
        _border_bottom(
            self.p(
                title.upper(),
                bold=True,
                size=11,
                before=5 if self.tight else 7,
                after=2 if self.tight else 3,
                color=ACCENT,
                keep=True,
            )
        )

    def bullet(self, text):
        par = self.d.add_paragraph(style="List Bullet")
        par.add_run(text)
        pf = par.paragraph_format
        pf.left_indent = Inches(0.22)
        pf.first_line_indent = Inches(-0.16)
        pf.space_after = Pt(0.5 if self.tight else 1.5)

    def role_header(self, org, place, dates, title):
        par = self.p(before=3 if self.tight else 4, keep=True)
        par.paragraph_format.tab_stops.add_tab_stop(Inches(self.width), WD_TAB_ALIGNMENT.RIGHT)
        r = par.add_run(org)
        r.bold = True
        if place:
            par.add_run(", " + place)
        r2 = par.add_run("\t" + dates)
        r2.bold = True
        self.p(title, italic=True, after=1, keep=True)

    def build(self, spec_resume, cfg):
        name = cfg["full_name"]
        self.p(name.upper(), bold=True, size=20, align=WD_ALIGN_PARAGRAPH.CENTER, after=1, color=ACCENT)

        par = self.p(align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
        for i, item in enumerate(cfg.get("contact_items", [])):
            if i:
                par.add_run(" | ").font.size = Pt(9)
            label, url = item["label"], item.get("url")
            if url:
                _link(par, label, url, size=9)
            else:
                par.add_run(label).font.size = Pt(9)

        if spec_resume.get("summary"):
            self.section("Summary")
            self.p(spec_resume["summary"], after=1)

        if spec_resume.get("skills"):
            self.section("Skills")
            for label, text in spec_resume["skills"]:
                p_sk = self.p(after=0.5)
                p_sk.add_run(label + ": ").bold = True
                p_sk.add_run(text)

        self.section("Experience")
        for exp in spec_resume.get("experience", []):
            self.role_header(exp["company"], exp.get("location", ""), exp["dates"], exp["title"])
            if exp.get("note"):
                note = self.p(exp["note"], italic=True, after=1)
                note.paragraph_format.left_indent = Inches(0.22)
            for b in exp.get("bullets", []):
                self.bullet(b)

        edu = spec_resume.get("education") or cfg.get("education", [])
        if edu:
            self.section("Education")
            for item in edu:
                yr = item.get("year", "")
                note = item.get("note")
                p_ed = self.p(before=1, keep=bool(note))
                if yr:
                    p_ed.paragraph_format.tab_stops.add_tab_stop(Inches(self.width), WD_TAB_ALIGNMENT.RIGHT)
                p_ed.add_run(item["degree"]).bold = True
                if item.get("school"):
                    p_ed.add_run(", " + item["school"])
                if yr:
                    p_ed.add_run("\t" + yr).bold = True
                if note:
                    self.p(note, italic=True).paragraph_format.left_indent = Inches(0.22)

        pubs = spec_resume.get("publications") if "publications" in spec_resume else cfg.get("publications", [])
        if pubs:
            self.section("Publications")
            s = self.pt - 0.5
            for pub in pubs:
                p_pub = self.d.add_paragraph(style="List Number")
                pf = p_pub.paragraph_format
                pf.left_indent = Inches(0.25)
                pf.first_line_indent = Inches(-0.2)
                pf.space_after = Pt(0.5 if self.tight else 1.5)
                r_auth = p_pub.add_run(pub["authors"] + ". ")
                r_auth.font.size = Pt(s)
                r_title = p_pub.add_run(f'"{pub["title"]}." ')
                r_title.font.size = Pt(s)
                r_venue = p_pub.add_run(pub["venue"] + ". ")
                r_venue.italic = True
                r_venue.font.size = Pt(s)
                if pub.get("url"):
                    _link(p_pub, pub.get("link_label", "Link"), pub["url"], size=s)

        cp = self.d.core_properties
        cp.author = cp.last_modified_by = name
        cp.title = f"{name} - Resume"
        cp.comments = ""
        return self.d


def to_pdf(docx_path, outdir):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        for cand in (
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        ):
            if os.path.exists(cand):
                soffice = cand
                break
    if not soffice:
        return None
    subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", outdir, docx_path],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=240,
        check=False,
    )
    pdf = os.path.join(outdir, os.path.splitext(os.path.basename(docx_path))[0] + ".pdf")
    return pdf if os.path.exists(pdf) else None


def count_pages(pdf_path):
    if PdfReader is not None:
        return len(PdfReader(pdf_path).pages)
    if shutil.which("pdfinfo"):
        out = subprocess.run(["pdfinfo", pdf_path], capture_output=True, text=True).stdout
        m = re.search(r"Pages:\s+(\d+)", out)
        if m:
            return int(m.group(1))
    return None


def build_resume(spec_resume, cfg, path, work, docx_only=False):
    n = None
    pt_used, tight_used = 10.5, False
    for pt, tight in [(10.5, False), (10.5, True), (10.0, False), (10.0, True)]:
        pt_used, tight_used = pt, tight
        ResumeDoc(pt, tight).build(spec_resume, cfg).save(path)
        if docx_only:
            return None, pt, tight, None
        pdf = to_pdf(path, work)
        if pdf is None:
            return None, pt, tight, None
        n = count_pages(pdf)
        if n == 1 or n is None:
            return n, pt, tight, pdf
    return n, pt_used, tight_used, pdf


def build_letter(spec, cfg, path):
    L = spec["letter"]
    name = cfg["full_name"]
    d = Document()
    sec = d.sections[0]
    sec.left_margin = sec.right_margin = Inches(0.9)
    sec.top_margin = sec.bottom_margin = Inches(0.8)
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)

    def para(t, bold=False, size=None, after=8):
        p = d.add_paragraph()
        r = p.add_run(t)
        r.bold = bold
        if size:
            r.font.size = Pt(size)
        p.paragraph_format.space_after = Pt(after)

    para(name.upper(), True, 16, 0)
    para(cfg.get("letter_contact", ""), size=9.5, after=14)
    para(L["date"], after=10)
    para(f"Hiring Team\n{spec['company']}", after=10)
    para(f"Re: {spec['role']}" + (f" ({L['id']})" if L.get("id") else ""), True, after=10)
    para("Dear Hiring Team,")
    for t in L["paragraphs"]:
        para(t)
    para("Sincerely,", after=2)
    para(name)

    cp = d.core_properties
    cp.author = cp.last_modified_by = name
    cp.title = f"Cover Letter - {spec['company']}"
    cp.comments = ""
    d.save(path)


def lint(path, cfg):
    if path.lower().endswith(".json"):
        with open(path, encoding="utf-8") as fh:
            spec = json.load(fh)
        try:
            soft = check(spec, cfg)
        except SystemExit as e:
            print(e)
            return
    else:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip() and not p.lstrip().startswith("#")]
        strong, soft = ai_tells([(f"para {i + 1}", p) for i, p in enumerate(paras)])
        if strong:
            print("AI-writing tells (humanizer) - rewrite these:\n  " + "\n  ".join(strong))
    print(f"humanizer: {len(soft)} soft flag(s)" + (":" if soft else ""))
    for f in soft:
        print("  " + f)


def build_one(spec_path, cfg, outdir, docx_only=False):
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    soft = check(spec, cfg)
    os.makedirs(outdir, exist_ok=True)
    name = cfg["full_name"]
    work = tempfile.mkdtemp()
    res_docx = os.path.join(outdir, f"{name} - Resume - {spec['short']}.docx")
    n, pt, tight, pdf = build_resume(spec["resume"], cfg, res_docx, work, docx_only=docx_only)

    if pdf:
        shutil.copy2(pdf, res_docx[:-5] + ".pdf")
        msg = f"resume: {n if n is not None else '?'} page(s) at {pt:g}pt{' tight' if tight else ''} (DOCX + PDF)"
        if n and n > 1:
            msg += "  <-- over 1 page: trim bullets"
    else:
        msg = f"resume: DOCX only at {pt:g}pt{' tight' if tight else ''} (LibreOffice not found for PDF)"

    if spec.get("letter"):
        let_docx = os.path.join(outdir, f"{name} - Cover Letter - {spec['short']}.docx")
        build_letter(spec, cfg, let_docx)
        words = sum(len(t.split()) for t in spec["letter"]["paragraphs"])
        l_pdf = None if docx_only else to_pdf(let_docx, work)
        if l_pdf:
            m = count_pages(l_pdf)
            shutil.copy2(l_pdf, let_docx[:-5] + ".pdf")
            msg += f"; letter: {m if m is not None else '?'} page(s), {words} words (DOCX + PDF)"
        else:
            msg += f"; letter: DOCX only, {words} words"

    shutil.rmtree(work, ignore_errors=True)
    print("ok", spec["short"], "->", msg)
    if soft:
        print(f"humanizer: {len(soft)} soft flag(s):")
        for f in soft:
            print("  " + f)
    else:
        print("humanizer: clean")


def main():
    p = argparse.ArgumentParser(description="Build tailored Resume & Cover Letter from JSON spec")
    p.add_argument("target", nargs="+", help="spec.json [outdir], or files to --lint")
    p.add_argument("--config", help="Path to profile_config.json")
    p.add_argument("--lint", action="store_true", help="Run banned-term + humanizer lint without building")
    p.add_argument("--docx-only", action="store_true", help="Skip LibreOffice PDF conversion")
    args = p.parse_args()

    cfg = {}
    if args.config:
        with open(args.config, encoding="utf-8") as fh:
            cfg = json.load(fh)

    if args.lint:
        for t in args.target:
            print("==", t)
            lint(t, cfg)
        return

    if not args.config:
        raise SystemExit("--config profile_config.json is required when building documents")

    spec_path = args.target[0]
    outdir = args.target[1] if len(args.target) > 1 else "."
    build_one(spec_path, cfg, outdir, docx_only=args.docx_only)


if __name__ == "__main__":
    main()
