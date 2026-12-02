"""Build editable institutional-style syllabus from syllabus.qmd."""
from pathlib import Path
import re, subprocess, shutil, tempfile, zipfile, argparse, os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import yaml
ROOT=Path(__file__).resolve().parents[1]
BLUE='002060'
def shade(p, color):
    e=OxmlElement('w:shd'); e.set(qn('w:fill'),color); p.append(e)
def field(p,name):
    e=OxmlElement('w:fldSimple'); e.set(qn('w:instr'),name); p._p.append(e)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT/"output")
    args=parser.parse_args()
    raw=(ROOT/'syllabus.qmd').read_text(); _,head,body=raw.split('---',2); meta=yaml.safe_load(head)
    lines=body.splitlines(); start=next(i for i,l in enumerate(lines) if l.startswith('| Course information')); end=next(i for i in range(start,len(lines)) if not lines[i].startswith('|'))
    info={r.split('|')[1].strip():r.split('|')[2].strip().replace('\\[','[').replace('\\]',']') for r in lines[start+2:end]}
    body='\n'.join(lines[end:]); output=args.output_dir.resolve(); output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        md=tmp/'body.md'; md.write_text(body)
        dest=output/'BIOS5204_Syllabus_2027.docx'
        cmd=['pandoc'] if shutil.which('pandoc') else [os.environ.get('QUARTO') or shutil.which('quarto') or '/Applications/quarto/bin/quarto','pandoc']
        subprocess.run(cmd+[str(md),'-f','markdown','-t','docx','-o',str(dest)],check=True)
    d=Document(dest); sec=d.sections[0]; sec.page_width=Inches(8.5); sec.page_height=Inches(11); sec.top_margin=Inches(.75); sec.bottom_margin=Inches(.75); sec.left_margin=sec.right_margin=Inches(.7)
    sec.header_distance=sec.footer_distance=Inches(.35)
    for name in ['Normal','Body Text','First Paragraph','Compact']:
        if name in d.styles:
            st=d.styles[name]; st.font.name='Arial'; st.font.size=Pt(10.5); st.paragraph_format.space_after=Pt(5); st.paragraph_format.line_spacing=1.04
    for p in d.paragraphs:
        if p.style.name.startswith('Heading'):
            level=int(p.style.name[-1]); p.paragraph_format.keep_with_next=True; p.paragraph_format.space_before=Pt(9); p.paragraph_format.space_after=Pt(5)
            for r in p.runs: r.font.name='Arial'; r.font.size=Pt(11 if level<=2 else 10.5); r.bold=True; r.font.color.rgb=RGBColor.from_string('FFFFFF' if level<=2 else BLUE)
            if level<=2: shade(p._p.get_or_add_pPr(),BLUE)
    def style_table(t):
        t.autofit=True
        borders=OxmlElement("w:tblBorders")
        for edge in ("top","left","bottom","right","insideH","insideV"):
            e=OxmlElement("w:"+edge); e.set(qn("w:val"),"single"); e.set(qn("w:sz"),"4"); e.set(qn("w:color"),"A5B8D3"); borders.append(e)
        old=t._tbl.tblPr.find(qn("w:tblBorders"))
        if old is not None: t._tbl.tblPr.remove(old)
        t._tbl.tblPr.append(borders)
        for i,row in enumerate(t.rows):
            pr=row._tr.get_or_add_trPr(); pr.append(OxmlElement('w:cantSplit'))
            if i==0: pr.append(OxmlElement('w:tblHeader'))
            for c in row.cells:
                if i==0: shade(c._tc.get_or_add_tcPr(),BLUE)
                for p in c.paragraphs:
                    p.paragraph_format.space_after=Pt(4); p.paragraph_format.space_before=Pt(3)
                    for r in p.runs:
                        r.font.name='Arial'; r.font.size=Pt(9.5)
                        if i==0: r.bold=True; r.font.color.rgb=RGBColor(255,255,255)
    for t in d.tables: style_table(t)
    first=d._element.body[0]
    def front(text='',size=11,bold=False):
        p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run(text); r.font.name='Arial'; r.font.size=Pt(size); r.bold=bold; first.addprevious(p._p); return p
    p=front(); p.add_run().add_picture(str(ROOT/'images/downstate-logo.png'),width=Inches(3.4))
    front('School of Public Health',12); front('Department of Epidemiology and Biostatistics',15,True); front(meta['title'],16,True)
    front(meta['subtitle'],11,True)
    t=d.add_table(rows=3,cols=2)
    for row,vals in zip(t.rows,[('Course type / credits: '+info['Course type / credits'],'CRN: '+info['CRN']),('Course dates: '+info['Course dates'],'Instructional time: '+info['Instructional time']),('Mode of instruction: '+info['Instruction'],'Location: Online')]):
        for c,v in zip(row.cells,vals): c.text=v
    first.addprevious(t._tbl)
    front('Mode of Instruction: '+info['Instruction'],11,True)
    t=d.add_table(rows=2,cols=3)
    for row,vals in zip(t.rows,[('COURSE DIRECTOR','CONTACT INFORMATION','OFFICE HOURS'),(info['Instructor'],'Email: '+info['Contact'],'Office / hours: '+info['Office / office hours'])]):
        for c,v in zip(row.cells,vals): c.text=v
    style_table(t); first.addprevious(t._tbl)
    h=sec.header.paragraphs[0]; h.alignment=WD_ALIGN_PARAGRAPH.RIGHT; h.text=meta['title']+' | '+meta['subtitle'].split('|')[0].strip()
    f=sec.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER; f.add_run(info['Instructor']+'  •  '+meta['subtitle']+'\nPage '); field(f,'PAGE'); f.add_run(' of '); field(f,'NUMPAGES')
    d.core_properties.author=meta['author']; d.core_properties.title=meta['title']; d.save(dest); print(dest)
if __name__=='__main__': main()
