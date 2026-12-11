"""Inspect final PDF pagination and render a contact sheet for visual review."""
from pathlib import Path
import tempfile
import pymupdf
from PIL import Image, ImageDraw
from .common import ROOT,write_json


def run():
    with pymupdf.open(ROOT/"documentation/technical_report.pdf") as pdf:
        pages = []
        sheet = Image.new("RGB", (3*320, ((len(pdf)+2)//3)*460), "white")
        for i,page in enumerate(pdf):
            text = page.get_text()
            assert len(text.strip())>140,(i,len(text))
            pix=page.get_pixmap(matrix=pymupdf.Matrix(.5,.5),alpha=False)
            im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
            x,y=(i%3)*320,(i//3)*460
            sheet.paste(im,(x+8,y+8))
            ImageDraw.Draw(sheet).text((x+10,y+433),f"Page {i+1}",fill="black")
            pages.append(dict(page=i+1,text_chars=len(text),embedded_images=len(page.get_images()),
                              external_links=sum(bool(link.get("uri")) for link in page.get_links())))
        combined="\n".join(page.get_text() for page in pdf)
        for marker in ("1. Abstract","8. Simulation methodology","18. Appendices","8,704"):
            assert marker in combined,marker
    sheet.save(Path(tempfile.gettempdir())/"quantum-telemetry-report-preview.png")
    write_json(ROOT/"logs/pdf_check.json",dict(pages=pages,status="PASS"))
    print(len(pages),"pages rendered, all expected headings present")


if __name__=="__main__":
    run()
