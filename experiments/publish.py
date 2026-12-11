"""Render the same structured pages to Markdown and a typeset PDF."""
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
from PIL import Image as Raster
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether)
from .common import ROOT

NAVY = colors.HexColor("#17374a")
TEAL = colors.HexColor("#12647a")
TEXT = colors.HexColor("#22373e")


def render(pages):
    docdir = ROOT/"documentation"
    doc = SimpleDocTemplate(str(docdir/"technical_report.pdf"),pagesize=A4,
                            rightMargin=43,leftMargin=43,topMargin=47,bottomMargin=44,
                            title="Reversible telemetry error detection",author="AI-assisted quantum workstream")
    title=ParagraphStyle("title",fontName="Helvetica-Bold",fontSize=23,leading=27,textColor=NAVY,spaceAfter=12)
    heading=ParagraphStyle("heading",fontName="Helvetica-Bold",fontSize=14,leading=17,
                           textColor=TEAL,spaceBefore=9,spaceAfter=6,keepWithNext=True)
    body=ParagraphStyle("body",fontName="Helvetica",fontSize=10,leading=14.5,textColor=TEXT,spaceAfter=7)
    small=ParagraphStyle("small",parent=body,fontSize=8,leading=10,spaceAfter=3)
    story,md=[],[]
    for number,page in enumerate(pages):
        if number: story.append(PageBreak())
        for kind,args in page:
            if kind in ("title","h","p"):
                style={"title":title,"h":heading,"p":body}[kind]
                story.append(Paragraph(escape(args),style))
                md.append({"title":"# ","h":"## ","p":""}[kind]+args)
            elif kind=="table":
                head,rows=args
                data=[[Paragraph(escape(str(x)),small) for x in r] for r in [head,*rows]]
                widths=[doc.width/len(head)]*len(head)
                table=Table(data,colWidths=widths,repeatRows=1,hAlign="LEFT")
                table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#bcdce1")),
                    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f1f6f7")]),
                    ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),5),
                    ("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),2)]))
                story.extend([table,Spacer(1,8)])
                md.append("\n".join("| "+" | ".join(map(str,r))+" |" for r in [head,["---"]*len(head),*rows]))
            elif kind=="img":
                rel,caption,maxh=args
                path=ROOT/rel
                with Raster.open(path) as im: w,h=im.size
                scale=min(doc.width/w,maxh/h)
                story.append(KeepTogether([Image(str(path),width=w*scale,height=h*scale),
                                           Paragraph(escape(caption),small),Spacer(1,5)]))
                md.append(f"![{caption}](../{rel})")
            elif kind=="ref":
                label,url=args
                story.append(Paragraph('<link href='+quoteattr(url)+' color="#12647a">'+escape(label)+'</link>',small))
                md.append("- ["+label+"]("+url+")")
    def footer(canvas,document):
        w,h=A4
        canvas.setFont("Helvetica-Bold",8)
        canvas.setFillColor(TEAL)
        canvas.drawString(43,h-27,"QUANTUM CIRCUIT VALIDATION   /   TELEMETRY")
        canvas.setStrokeColor(colors.HexColor("#bcdce1"))
        canvas.line(43,33,w-43,33)
        canvas.setFont("Helvetica",8)
        canvas.drawString(43,20,"Independent engineering study  |  Local simulation  |  11 December 2026")
        canvas.drawRightString(w-43,20,str(document.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    (docdir/"technical_report.md").write_text("\n\n".join(md)+"\n",encoding="utf-8")
