"""Build a source-backed Bordelle A3 owner-review dossier."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
OUTPUT = ROOT / "output"
PAGE = (1190.55, 841.89)
INK = (0.22, 0.15, 0.20)
PINK = (0.68, 0.22, 0.43)
GOLD = (0.67, 0.51, 0.29)
SOFT = (0.96, 0.93, 0.94)
PHOTOS = {path.stem.split("_")[0]: path for path in SOURCE.glob("*.jpeg")}


def text(page, x, y, value, size=11, color=INK, bold=False):
    page.insert_text((x, y), value, fontsize=size, fontname="hebo" if bold else "helv", color=color)


def box(page, rect, value, size=10):
    result = page.insert_textbox(fitz.Rect(rect), value, fontsize=size, fontname="helv",
                                 color=INK, lineheight=1.35)
    if result < 0:
        raise ValueError("Text overflow: " + value[:40])


def page(doc, number, title):
    p = doc.new_page(width=PAGE[0], height=PAGE[1])
    text(p, 42, 46, "ABC  /  BORDELLE  /  SS27B14RA", 17, bold=True)
    text(p, 1147, 46, f"{number} / 7", 12)
    p.draw_line((42, 60), (1148, 60), color=INK, width=0.8)
    text(p, 42, 88, title, 20, color=PINK, bold=True)
    p.draw_line((42, 800), (1148, 800), color=INK, width=0.5)
    text(p, 42, 819, "THE ESSENTIALS MESH PLUNGE WIRE BRA  /  RASPBERRY", 9)
    text(p, 895, 819, "OWNER REVIEW  /  NOT APPROVED", 9, color=PINK)
    return p


def photo(p, number, rect, caption):
    path = PHOTOS[number]
    r = fitz.Rect(rect)
    p.draw_rect(r, color=(0.85, 0.81, 0.83), width=0.6)
    p.insert_image(r, filename=str(path), keep_proportion=True)
    text(p, r.x0, r.y1 + 15, caption, 9, color=PINK)


def line(p, a, b, color=PINK, width=2):
    p.draw_line(a, b, color=color, width=width)


def curve(p, points, color=PINK, width=2):
    shape = p.new_shape()
    shape.draw_bezier(*[fitz.Point(x, y) for x, y in points])
    shape.finish(color=color, width=width)
    shape.commit()


def bra(p, x, y, scale=1, rear=False):
    """Editable vector exterior study of the observed product packshots."""
    def pt(a, b): return (x + scale*a, y + scale*b)
    if rear:
        # Exterior contour follows the source product back: crossover rings,
        # four adjustable strap runs, open rear band and central swan hooks.
        for a,b in [((118,-113),(205,-54)),((292,-113),(205,-54)),
                    ((205,-54),(60,123)),((205,-54),(350,123))]:
            line(p,pt(*a),pt(*b),width=8)
        for q in [(205,-54),(60,123),(350,123)]:
            p.draw_circle(pt(*q),7*scale,color=GOLD,width=2)
        for q in [(150,-91),(258,-91),(120,35),(290,35)]:
            line(p,pt(q[0]-9,q[1]),pt(q[0]+9,q[1]),color=GOLD,width=3)
        line(p,pt(32,123),pt(385,123),width=2)
        line(p,pt(35,128),pt(35,182),width=5)
        line(p,pt(382,128),pt(382,182),width=5)
        line(p,pt(35,182),pt(382,182),width=5)
        for yy in (128,160,182):
            line(p,pt(75,yy),pt(335,yy),width=4)
        for xx in (132,160,260,288):
            line(p,pt(xx,130),pt(xx,181),color=GOLD,width=2)
        line(p,pt(204,128),pt(204,181),color=GOLD,width=6)
        text(p,x+scale*70,y+scale*220,"Cross-back straps, open band, central hooks / OBSERVED",8)
        return
    # Source packshot outlines: deep V mesh cups, narrow bridge, curved
    # underwire and broad lower cradle. Unseen internal layers remain TBC.
    for side in (-1,1):
        if side == -1:
            outer, apex, inner = 20,75,203
            curve(p,[pt(outer,100),pt(10,18),pt(42,-34),pt(apex,-44)],width=2)
            curve(p,[pt(apex,-44),pt(74,28),pt(153,111),pt(inner,139)],width=5)
            curve(p,[pt(outer,100),pt(24,182),pt(154,191),pt(inner,139)],width=5)
            curve(p,[pt(55,105),pt(42,160),pt(116,192),pt(167,159)],width=2)
            line(p,pt(outer,100),pt(outer+16,170),width=3)
            line(p,pt(apex,-44),pt(114,-115),width=9)
            line(p,pt(114,-64),pt(132,-64),color=GOLD,width=3)
        else:
            outer, apex, inner = 400,345,217
            curve(p,[pt(outer,100),pt(410,18),pt(378,-34),pt(apex,-44)],width=2)
            curve(p,[pt(apex,-44),pt(346,28),pt(267,111),pt(inner,139)],width=5)
            curve(p,[pt(outer,100),pt(396,182),pt(266,191),pt(inner,139)],width=5)
            curve(p,[pt(365,105),pt(378,160),pt(304,192),pt(253,159)],width=2)
            line(p,pt(outer,100),pt(outer-16,170),width=3)
            line(p,pt(apex,-44),pt(306,-115),width=9)
            line(p,pt(288,-64),pt(306,-64),color=GOLD,width=3)
    line(p,pt(203,139),pt(217,139),width=5)
    curve(p,[pt(36,170),pt(86,215),pt(175,170),pt(210,174)],width=6)
    curve(p,[pt(210,174),pt(245,170),pt(334,215),pt(384,170)],width=6)
    text(p,x+scale*65,y+scale*220,"Mesh plunge, wire curve, satin strapping / OBSERVED",8)


def detail_crop(p, number, crop, rect, caption):
    """Place an unenhanced crop; the source pixels are never upsampled."""
    image = Image.open(PHOTOS[number])
    derived = OUTPUT / f"DETAIL_{number}_{crop[0]}_{crop[1]}.png"
    image.crop(crop).save(derived)
    r=fitz.Rect(rect)
    p.draw_rect(r,color=(.85,.81,.83),width=.6)
    p.insert_image(r,filename=str(derived),keep_proportion=True)
    text(p,r.x0,r.y1+15,caption,9,color=PINK)


def heading(p, x, y, title, width=510):
    p.draw_rect(fitz.Rect(x, y-17, x+width, y+7), fill=SOFT, color=None)
    text(p, x+6, y, title, 12, color=PINK, bold=True)


def build():
    OUTPUT.mkdir(exist_ok=True)
    doc = fitz.open()
    p = page(doc, 1, "SOURCE GARMENT / PROJECT REGISTER")
    photo(p, "08", (55, 120, 405, 646), "Source PDF / model front detail")
    photo(p, "06", (448, 165, 730, 587), "Source PDF / product front")
    heading(p, 770, 143, "IDENTITY", 360)
    box(p, (770, 165, 1132, 315), "The Essentials Mesh Plunge Wire Bra\nBordelle UK  /  SS27B14RA\nColour: Raspberry  /  listed price: GBP 228\nSource: one-page PDF supplied by owner", 12)
    heading(p, 770, 360, "EVIDENCE", 360)
    box(p, (770, 384, 1132, 680), "Eight original PDF image streams preserved. Visible bra details: sheer pink mesh plunge cups, underwire, satin strapping, gold apex hardware, cross-back strap geometry and swan-hook closure.\n\nMatching suspender and briefs in model photography are styling, separate from the bra.\n\nAll internal construction, measurements, fibre percentages and Pantone values require sample or supplier verification.", 11)

    p = page(doc, 2, "FOUR-VIEW SOURCE ATLAS / ILLUSTRATION REVIEW")
    for i, (number, title) in enumerate(zip(("07", "01", "03", "02"),
                                             ("FRONT", "SIDE", "THREE-QUARTER", "BACK"))):
        x = 47 + i*285
        heading(p, x, 130, title, 260)
        photo(p, number, (x, 155, x+250, 540), f"Original PDF image {number}")
    heading(p, 47, 603, "FOUR-VIEW ARTWORK STATUS", 1090)
    box(p, (53, 626, 1125, 770), "The photographs document the available angles. A garment-faithful four-view couture illustration has not been approved. The side image includes a suspender and the back image includes a brief; those pieces are separate styling. True-side garment geometry and model-to-model pose consistency require illustration review. Release: PARTIAL / ARTWORK BLOCKED.", 11)

    p = page(doc, 3, "DESIGN, MATERIALS & TECHNICAL FLATS")
    heading(p, 48, 125, "FRONT / EXTERIOR VECTOR STUDY", 505)
    heading(p, 620, 125, "BACK / EXTERIOR VECTOR STUDY", 520)
    bra(p, 72, 274, .92)
    bra(p, 664, 274, .92, rear=True)
    photo(p, "06", (52, 482, 227, 744), "Product front / original")
    photo(p, "05", (246, 482, 421, 744), "Product back / original")
    heading(p, 452, 514, "COMPONENT REGISTER", 685)
    box(p, (459, 535, 1120, 760), "F01  Sheer mesh cup ground  /  raspberry  /  OBSERVED; fibre TBC\nF02  Opaque wing and band textile  /  raspberry  /  OBSERVED; stretch TBC\nT01  Satin finish strap and edge binding  /  OBSERVED; composition TBC\nH01  Gold-tone apex components and sliders  /  OBSERVED; alloy TBC\nH02  Swan-hook rear fastening  /  retailer description; gauge TBC\nT02  Underwire/channel  /  visible wire curve; internal channel TBC\n\nPantone and physical swatches TBC. Technical outlines are editable vector paths, not measured patterns.", 10)

    p = page(doc, 4, "WORKMANSHIP / EDGE & HARDWARE STUDIES")
    detail_crop(p,"06",(102,230,500,620),(50,137,350,590),"A / plunge edge, apex and mesh")
    detail_crop(p,"05",(115,230,485,615),(380,137,680,590),"B / strap geometry and rear hooks")
    detail_crop(p,"06",(105,440,495,625),(710,137,1010,590),"C / curved wire and lower cradle")
    heading(p, 50, 645, "OBSERVED EXTERIOR / CONSTRUCTION TO CONFIRM", 1090)
    box(p, (57, 669, 1128, 777), "A  Mesh cup meets satin edge at the plunge line; seam stitch class TBC.  B  Cross-back straps terminate at gold-tone rings/adjusters; attachment reinforcement TBC.  C  Plunge wire curve runs beneath each cup; wire gauge, channel layer and seam allowance TBC. Swan-hook specification and hidden fastening layers require physical inspection.", 10)

    p = page(doc, 5, "PATTERN & ASSEMBLY / CONCEPT ONLY")
    heading(p, 50, 130, "SEPARATE CONCEPT PIECES / NOT TO SCALE", 1090)
    pieces = [("01  LEFT CUP MESH", [(95, 355), (205, 220), (335, 355), (245, 435)]),
              ("02  RIGHT CUP MESH", [(375, 355), (505, 220), (635, 355), (535, 435)]),
              ("03  LEFT WING", [(85, 625), (330, 545), (345, 665), (100, 685)]),
              ("04  RIGHT WING", [(475, 545), (720, 625), (705, 685), (460, 665)])]
    for title, pts in pieces:
        s=p.new_shape(); s.draw_polyline([fitz.Point(*v) for v in pts+[pts[0]]]);s.finish(color=PINK, fill=SOFT, width=2);s.commit()
        text(p, min(a for a,b in pts), min(b for a,b in pts)-13, title, 10, bold=True)
    heading(p, 765, 220, "ASSEMBLY REVIEW", 365)
    box(p, (772, 245, 1123, 650), "1  Confirm cup piece count and mesh orientation on physical sample.\n\n2  Confirm cup-to-wire channel seam and allowance.\n\n3  Confirm wing elasticity and attachment to cradle.\n\n4  Confirm strap, rings, sliders and swan-hook order.\n\n5  Fit and measure graded sizes before cutting.\n\nThese shapes indicate visible relationships only. Cut lines, stitch lines, notches, grain, stretch direction and seam allowances are TBC.", 11)

    p = page(doc, 6, "ATELIER / EVIDENCE & VERIFICATION REGISTER")
    rows = [("SOURCE", "One-page owner PDF / SHA-256 recorded in manifest", "PASS"),
            ("SILHOUETTE", "Plunge underwire bra; front/back photos", "OBSERVED"),
            ("MESH", "Sheer cup ground; Italian mesh in supplied copy", "FIBRE TBC"),
            ("STRAPS", "Adjustable satin strapping, gold-tone apex", "SPEC TBC"),
            ("FASTENING", "Swan hooks listed; exact hardware gauge", "TBC"),
            ("COLOUR", "Raspberry from source text; Pantone and swatch", "TBC"),
            ("PATTERN", "Physical cut pieces, grading and fit", "BLOCKED"),
            ("ILLUSTRATION", "Four-view couture artwork visual approval", "BLOCKED")]
    for i, (name, detail, status) in enumerate(rows):
        y=140+i*73
        p.draw_rect(fitz.Rect(50,y-24,1140,y+43),fill=SOFT if i%2==0 else (1,1,1),color=(.84,.79,.82),width=.5)
        text(p,65,y,name,11,bold=True)
        text(p,290,y,detail,11)
        text(p,1020,y,status,10,color=PINK,bold=True)
    heading(p, 50, 754, "18 ITALIAN PROTOCOL SECTIONS / OWNER REVIEW PENDING", 1090)
    text(p, 56, 778, "Document completeness and physical manufacturing approval require evidence for every section.", 10)

    p = page(doc, 7, "ORIGINAL SOURCE IMAGES / BYTE-PRESERVED")
    for i, (number, path) in enumerate(sorted(PHOTOS.items())):
        x=51+(i%4)*284; y=122+(i//4)*335
        photo(p, number, (x,y,x+225,y+300), f"Image {number} / {hashlib.sha256(path.read_bytes()).hexdigest()[:12]}")
    pdf=OUTPUT/"BORDELLE_SS27B14RA_A3_REVIEW_NOT_APPROVED.pdf"
    doc.save(pdf, garbage=4, deflate=True)
    doc.close()
    source_pdf=ROOT/"Bordelle - Bras - 5no.pdf"
    manifest={"source_pdf_sha256":hashlib.sha256(source_pdf.read_bytes()).hexdigest(),
              "product":"Bordelle The Essentials Mesh Plunge Wire Bra",
              "style_number":"SS27B14RA","colour":"Raspberry",
              "source_images":[{"file":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
                                "native_pixels":[600,900]} for p in sorted(PHOTOS.values())],
              "status":"PARTIAL / OWNER REVIEW REQUIRED"}
    (OUTPUT/"SOURCE_MANIFEST.json").write_text(json.dumps(manifest,indent=2)+"\n")
    with zipfile.ZipFile(OUTPUT/"BORDELLE_SS27B14RA_REVIEW_PACKAGE.zip","w",zipfile.ZIP_DEFLATED) as archive:
        for f in [source_pdf,*SOURCE.glob("*.jpeg"),pdf,OUTPUT/"SOURCE_MANIFEST.json"]:
            archive.write(f,f.relative_to(ROOT))
    return pdf


if __name__ == "__main__":
    print(build())
