"""Build the Clarette evidence-led, editable ABC review dossier.

The sole visual inputs are this project's preserved source slide and the approved
six-page Claramae structural reference. No artwork is imported from older runs.
"""
from __future__ import annotations

import base64
import hashlib
import html
import json
import math
import runpy
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
OUT = ROOT / "deliverables"
ART = ROOT / "artwork"
OUT.mkdir(exist_ok=True)
ART.mkdir(exist_ok=True)
W, H = 842, 595


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def uri(path: Path) -> str:
    mt = "image/jpeg" if path.suffix.lower() == ".jpg" else "image/png"
    return f"data:{mt};base64,{base64.b64encode(path.read_bytes()).decode()}"


def img(path: Path, x, y, w, h, label="", fit="contain") -> str:
    # image placement remains explicit so effective PPI can be audited
    native_w,native_h=Image.open(path).size
    factor=min(w/native_w,h/native_h)
    shown_w,shown_h=native_w*factor,native_h*factor
    shown_x,shown_y=x+(w-shown_w)/2,y+(h-shown_h)/2
    s = f'<image href="{uri(path)}" x="{shown_x}" y="{shown_y}" width="{shown_w}" height="{shown_h}"/>'
    if label:
        s += txt(x, y + h + 11, label, 8, "middle", x + w / 2)
    return s


def txt(x, y, value, size=10, anchor="start", center=None, cls=""):
    target = x if center is None else center
    return f'<text x="{target}" y="{y}" text-anchor="{anchor}" font-size="{size}" class="{cls}">{html.escape(str(value))}</text>'


def lines(x, y, contents, size=10, step=14, cls=""):
    return "".join(txt(x, y + i * step, v, size, cls=cls) for i, v in enumerate(contents))


def rect(x, y, w, h, fill="none", stroke="#a8a3a0", sw=.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def rule(x1, y1, x2, y2, color="#655d59", sw=.6, dash=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}" stroke-dasharray="{dash}"/>'


def box_title(x, y, label, width=170):
    return rect(x, y - 12, width, 16, "#efe6db", "none") + txt(x + 5, y, label, 11, cls="serif")


def page(n, title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="841.89" height="595.276" viewBox="0 0 842 595">
<style>text{{font-family:Arial,Helvetica,sans-serif;fill:#211d1d}}.serif{{font-family:Georgia,serif;font-style:italic}}.small{{font-size:8px}}.caption{{font-size:7px;letter-spacing:.7px}}</style>
<rect width="842" height="595" fill="white"/>
<text x="23" y="22" font-size="17" class="serif">ABC-AP-CLARETTE | SOURCE LED</text>
<text x="23" y="34" font-size="7.5">Clarette Plunge Underwired Bra · AP12768400001 · {html.escape(title)}</text>
<text x="818" y="19" text-anchor="end" font-size="8">{n} / 7</text>
<line x1="23" y1="42" x2="819" y2="42" stroke="#2e2928" stroke-width=".8"/>
{body}
</svg>'''


def motif(cx, cy, scale=1, flip=1):
    # Floral scroll mapped from the visible cup overlay, not a repeated daisy.
    s=f'<g transform="translate({cx} {cy}) scale({scale*flip} {scale})" fill="none" stroke="#201f25" stroke-linecap="round">'
    s+='<path d="M-49 30 C-29 3 -31 -25 -5 -32 C17 -38 28 -22 21 -8 C14 6 -3 4 -5 -8 C-6 -15 2 -19 7 -13 M-8 3 C8 22 30 28 47 18" stroke-width="2.3"/>'
    for x,y,ang in [(-36,16,-35),(-28,-2,15),(-15,-20,-32),(23,15,30),(35,22,-35)]:
        s+=f'<ellipse cx="{x}" cy="{y}" rx="9" ry="4.5" transform="rotate({ang} {x} {y})" fill="#29272d" stroke-width=".5"/>'
    for x,y in [(-11,-13),(17,-24),(31,3)]:
        s+=f'<path d="M{x} {y} c-7 -12 -14 -8 -10 -1 c-10 -7 -13 3 -3 7 c-9 6 0 12 6 4 c6 11 14 3 7 -4 c11 -4 7 -13 -3 -8Z" fill="#252329" stroke-width=".8"/>'
    return s+'</g>'


def front_flat(x=0, y=0, scale=1):
    s=f'<g transform="translate({x} {y}) scale({scale})" stroke="#28252b" stroke-linejoin="round" stroke-linecap="round">'
    # Fully editable garment anatomy. Main boundaries follow the provided front product view.
    s+='<path d="M67 52 L78 52 L81 155 L68 160Z M422 52 L434 52 L438 158 L423 155Z" fill="#24232a" stroke-width="1.5"/>'
    s+='<path d="M67 153 C72 145 82 140 93 145 C135 137 181 157 242 219 L250 230 C311 157 363 137 409 145 C423 141 430 145 438 156 L430 329 C386 343 336 337 294 321 L250 314 L206 321 C164 337 115 343 70 329Z" fill="#aab9c7" stroke-width="2"/>'
    s+='<path d="M67 153 C71 148 82 143 93 145 C130 142 193 173 242 219 L250 230 L250 308 C212 327 160 340 70 329Z" fill="#aebdc9" stroke-width="1.2"/>'
    s+='<path d="M433 153 C429 148 419 143 408 145 C371 142 307 173 258 219 L250 230 L250 308 C288 327 341 340 430 329Z" fill="#aebdc9" stroke-width="1.2"/>'
    s+='<path d="M68 152 C94 119 123 139 156 151 C185 158 211 177 250 226 C288 177 314 158 344 151 C377 139 406 119 432 152 L419 179 C380 153 331 173 288 235 C269 265 257 292 250 300 C243 292 231 265 212 235 C169 173 120 153 81 179Z" fill="#24232a" fill-opacity=".82" stroke-width="1.2"/>'
    s+=(ART/'source_embroidery_trace_fragment.xml').read_text()
    s+='<path d="M70 326 C125 339 185 335 232 313 L250 314 L268 313 C315 335 375 339 430 326" fill="none" stroke="#1b1920" stroke-width="8"/>'
    s+='<path d="M73 316 C164 344 224 317 247 284 M427 316 C336 344 276 317 253 284" fill="none" stroke="#25232a" stroke-width="3"/>'
    s+='<path d="M138 145 C144 208 159 258 193 306 M362 145 C356 208 341 258 307 306" fill="none" stroke="#323038" stroke-width="1.5"/>'
    s+='<path d="M83 152 C125 126 189 164 246 224 M417 152 C375 126 311 164 254 224" fill="none" stroke="#1c1b21" stroke-width="3" stroke-dasharray="3 2"/>'
    s+='<path d="M236 285 Q250 272 264 285 Q250 297 236 285Z" fill="#17161a" stroke-width=".5"/>'
    for px in (74,426):
        s+=f'<rect x="{px-5}" y="141" width="10" height="12" rx="2" fill="#c9a55a" stroke="#332c2a" stroke-width="1"/>'
    return s+'</g>'


def back_flat(x=0,y=0,scale=1):
    s=f'<g transform="translate({x} {y}) scale({scale})" stroke="#29252b" stroke-linejoin="round">'
    s+='<path d="M70 53 L82 53 L85 157 L70 165Z M418 53 L430 53 L432 165 L417 157Z" fill="#222229" stroke-width="1.6"/>'
    s+='<path d="M74 179 Q91 151 135 154 Q190 165 248 258 Q310 165 365 154 Q409 151 426 179 L420 322 Q340 345 250 321 Q160 345 80 322Z" fill="#c4d8e1" stroke-width="2"/>'
    s+='<path d="M74 182 Q86 154 119 163 Q162 190 183 251 Q208 277 250 307 Q292 277 317 251 Q338 190 381 163 Q414 154 426 182 L420 322 Q340 345 250 321 Q160 345 80 322Z" fill="#4a484c" fill-opacity=".72" stroke-width="1.6"/>'
    s+='<path d="M75 176 Q105 161 147 181 Q197 212 250 292 Q303 212 353 181 Q395 161 425 176" fill="none" stroke="#28252c" stroke-width="6"/>'
    s+='<path d="M77 322 Q154 340 230 323 M270 323 Q346 340 423 322" fill="none" stroke="#222027" stroke-width="7"/>'
    s+='<path d="M250 293 L250 328 M174 184 Q172 250 203 283 M326 184 Q328 250 297 283" fill="none" stroke="#8795a1" stroke-width="1"/>'
    s+='<rect x="230" y="296" width="40" height="33" rx="2" fill="#25232b" stroke-width="1"/>'
    for i in (0,1):
        for j in (0,1,2):
            s+=f'<path d="M{238+i*22} {303+j*9} q-4 -3 -4 2 q1 3 4 1" fill="none" stroke="#c8a361" stroke-width="1.2"/>'
    for px in (78,422):
        s+=f'<rect x="{px-5}" y="153" width="10" height="11" rx="2" fill="#c9a55a" stroke-width="1"/>'
    return s+'</g>'


def components(x=0,y=0):
    s=f'<g transform="translate({x} {y}) scale(.83)" stroke="#29252b" stroke-linejoin="round">'
    # Distinct editable pieces, arranged apart from each other for inspection.
    cup_d='M0 59 Q10 1 92 21 Q114 45 101 90 Q48 113 0 89Z'
    for px,flip in [(8,1),(218,-1)]:
        s+=f'<g transform="translate({px} 19) scale({flip} 1)">'
        s+=f'<path d="{cup_d}" fill="#b5c9d3" stroke-width="1.2"/>'
        s+='<path d="M0 60 Q28 18 90 21 Q107 34 104 60 Q59 36 0 72Z" fill="#302e35" fill-opacity=".8"/>'
        s+='</g>'
    s+='<path d="M9 146 Q37 133 91 139 L110 147 L128 139 Q173 133 210 146 L210 166 Q160 156 128 161 L110 159 L91 161 Q52 156 9 166Z" fill="#4d494e" stroke-width="1"/>'
    s+='<path d="M15 112 Q41 134 98 116 M119 116 Q174 134 205 112" fill="none" stroke="#242127" stroke-width="3"/>'
    for px in (8,202):
        s+=f'<rect x="{px}" y="0" width="7" height="35" fill="#252229"/>'
        s+=f'<rect x="{px-1}" y="31" width="9" height="8" rx="2" fill="#b69661"/>'
    s+='<path d="M103 111 Q111 104 119 111 Q111 119 103 111Z" fill="#27232a"/>'
    return s+'</g>'


def prepare_assets():
    # The PNG extracted by pdfimages is the source RGB stream decoded; apply
    # each original soft mask only for page presentation, preserving both files.
    for tag, rgb, mask in [("front", 3, 4), ("back", 5, 6)]:
        a=Image.open(SOURCE/f"image-001-{rgb:03d}.png").convert("RGB")
        m=Image.open(SOURCE/f"image-001-{mask:03d}.png").convert("L")
        a.putalpha(m)
        a.save(ART/f"source_{tag}_composite.png")
        a.crop((55,120,520,545)).save(ART/f"source_{tag}_detail_crop.png")
    im=Image.open(ART/"source_front_composite.png")
    for name, crop in {"cup_overlay":(100,302,235,510),"edge":(75,291,243,394),"strap_hardware":(65,110,147,320),"cradle":(180,443,380,535)}.items():
        im.crop(crop).save(ART/f"swatch_{name}.png")
    im=Image.open(ART/"source_back_composite.png")
    im.crop((213,455,355,538)).save(ART/"swatch_closure.png")


def build():
    prepare_assets()
    runpy.run_path(str(ROOT/'trace_source_embroidery.py'))
    front=ART/"source_front_composite.png"
    back=ART/"source_back_composite.png"
    p1=SOURCE/"image-001-000.jpg"
    p2=SOURCE/"image-001-001.jpg"
    p3=SOURCE/"image-001-002.jpg"
    pages=[]
    # A protocol cover, followed by boards in the Golden Reference's order.
    b=box_title(23,69,"ABC PROTOCOL | CLARETTE",310)
    b+=txt(23,103,"PLUNGE UNDERWIRED BRA",26,cls="serif")
    b+=lines(24,129,["ONE LOOK · SEVEN PAGES · SOURCE SLIDE 1","Agent Provocateur · AP12768400001 · AED 765"],9,16)
    b+=img(p1,24,162,280,350)
    b+=img(front,331,156,225,310)
    b+=img(back,568,156,225,310)
    b+=lines(332,489,["Original source photos and extracted product views.","Colour, cut and visible construction from supplied slide.","Hidden specifications and dimensions: TBC."],9,15)
    b+=txt(24,561,"INDEX   2 LOOK VIEWS   /   3 DESIGN & MATERIALS   /   4 WORKMANSHIP   /   5 PATTERN STUDY   /   6 REGISTER   /   7 ORIGINAL IMAGES",8)
    pages.append(page(1,"COVER",b))

    b=box_title(24,69,"LOOK VIEWS FROM SOURCE",260)
    b+=lines(24,91,["Actual source evidence: model front, full look, three-quarter side and product rear.","No rear-on-model photograph is supplied; the rear view below is the original product image."],8,12)
    for path,x,label in [(p1,24,"MODEL FRONT"),(p2,225,"FULL LOOK / FRONT"),(p3,426,"THREE-QUARTER SIDE"),(back,627,"PRODUCT REAR")]:
        b+=img(path,x,122,190,382)
        b+=txt(x+95,518,label,8,"middle")
    b+=rule(23,536,819,536)
    b+=lines(24,553,["OBSERVED: low plunge, padded cups under floral embroidered overlay, dark wings, contrast straps, rear hook-and-eye closure.","MODEL BACK VIEW: TBC — not provided in the source slide. The full-look source also shows briefs; this dossier concerns the bra only."],8,14)
    pages.append(page(2,"LOOK VIEWS",b))

    # Page 3: dense materials board, borrowing the Golden's visual hierarchy.
    b=box_title(23,67,"DESIGN AND MATERIALS",234)
    b+=lines(26,87,["Plunge padded cup with darted floral", "overlay; silk-covered cup and silk cradle", "are stated by the source slide.", "Observed: lace edge, gold-tone hardware,", "dark wings, adjustable straps, centre bow."],9,13)
    b+=lines(28,166,["• Underwired (source title)","• Silk and fibre percentages: TBC", "• Cup/wing pattern measurements: TBC"],8,12)
    b+=front_flat(245,64,.48)+back_flat(535,64,.48)
    b+=txt(365,238,"FRONT FLAT · EDITABLE VECTOR",8,"middle")+txt(655,238,"BACK FLAT · EDITABLE VECTOR",8,"middle")
    b+=box_title(23,260,"COMPONENT BREAKDOWN",215)
    b+=components(28,274)
    b+=lines(250,296,["01 Padded cup / silk cover — stated", "02 Floral embroidered overlay — stated / visible", "03 Lace-wrapped cradle and sheer wings — stated / visible", "04 Contrast straps, gold-tone adjusters — visible", "05 Rear hook-and-eye closure — visible"],8,18)
    b+=box_title(460,260,"DETAIL STUDIES (ENLARGED)",235)
    b+=img(ART/"swatch_cup_overlay.png",462,278,142,124)
    b+=img(ART/"swatch_strap_hardware.png",610,278,89,124)
    b+=img(ART/"swatch_closure.png",705,278,110,124)
    b+=txt(533,413,"FLORAL / EDGE",7,"middle")+txt(654,413,"STRAP",7,"middle")+txt(760,413,"CLOSURE",7,"middle")
    b+=box_title(23,440,"FABRIC, TRIM & COLOUR REGISTER",300)
    b+=img(p1,23,454,89,104)
    b+=rect(125,454,690,104,"#fff","#aaa",.5)
    for cx in (158,350,512,677):b+=rule(cx,454,cx,558,"#aaa",.4)
    for ry in (476,496,516,536):b+=rule(125,ry,815,ry,"#aaa",.4)
    for xx,label in [(130,"CODE"),(165,"MATERIAL / TRIM"),(355,"POSITION"),(518,"EVIDENCE / STATUS"),(683,"COLOUR")]:b+=txt(xx,469,label,7)
    rows=[("F01","Silk-covered cup","Cup face","Slide text; fibre % TBC","Pale blue"),("F02","Floral embroidery","Cup overlay","Visible; thread / base TBC","Near-black"),("F03","Lace / sheer wing","Cradle / back","Visible; composition TBC","Charcoal"),("T01","Strap / hardware","Shoulder / back","Visible; size / metal TBC","Black / gold")]
    for i,row in enumerate(rows):
        yy=489+i*20
        for xx,value in zip((130,165,355,518,683),row):b+=txt(xx,yy,value,7)
    b+=rect(751,560,18,13,"#b6cbd5","#444",.3)+rect(772,560,18,13,"#252329","#444",.3)+rect(793,560,18,13,"#b3955b","#444",.3)
    pages.append(page(3,"DESIGN AND MATERIALS",b))

    b=box_title(23,68,"WORKMANSHIP AND DECORATION",330)
    b+=txt(25,89,"Factory study: the photographic source controls shape and motif; hidden layers remain TBC.",9)
    b+=img(ART/"source_front_detail_crop.png",22,100,380,280)+img(ART/"source_back_detail_crop.png",416,100,380,280)
    b+=txt(212,390,"ORIGINAL FRONT · SOURCE EVIDENCE",8,"middle")+txt(606,390,"ORIGINAL BACK · SOURCE EVIDENCE",8,"middle")
    b+=box_title(23,419,"D1  FLORAL OVERLAY / CUP EDGE",276)
    b+=img(ART/"swatch_cup_overlay.png",24,431,164,119)
    b+=lines(192,441,["Dark scrolling floral embroidery", "over pale blue cup face.","Scalloped top edge visible.","Embroidery thread / repeat: TBC."],8,15)
    b+=box_title(429,419,"D2  STRAP / HARDWARE / CLOSURE",343)
    b+=img(ART/"swatch_strap_hardware.png",430,433,91,116)+img(ART/"swatch_closure.png",529,433,121,116)
    b+=lines(657,442,["Gold-tone rings and sliders.","Black adjustable straps.","Hook-and-eye rear closure.","Metal grade / sizes: TBC."],8,15)
    pages.append(page(4,"WORKMANSHIP",b))

    b=box_title(23,68,"PATTERN AND ASSEMBLY · STUDY ONLY",340)
    b+=lines(24,88,["Unscaled vectors trace visible garment relationships. Pattern dimensions, seam allowances, underwire grade and hidden seams: TBC.","The rear product image displays the inside face. All cutting lines require a physical sample before production."],8,13)
    b+=front_flat(24,113,.79)+back_flat(429,113,.79)
    b+=txt(218,401,"FRONT GEOMETRY / EMBROIDERY",8,"middle")+txt(626,401,"REAR GEOMETRY / CLOSURE",8,"middle")
    b+=box_title(23,429,"ASSEMBLY RELATIONSHIPS (PROPOSED / TBC)",340)
    b+=lines(26,451,["1   Confirm actual cup, lace, mesh and strap materials on physical sample.","2   Establish cup and cradle patterns; mark observed overlay placement and low bridge.","3   Verify underwire channel, dart and lining construction; none are exposed sufficiently in the slide.","4   Validate band, strap hardware and hook-and-eye attachment on a fitted sample."],9,19)
    b+=rect(23,541,796,33,"#f5f0ec","#c8bdb4",.4)
    b+=txt(30,555,"FIT / QUALITY CHECK",8,cls="serif")+txt(30,568,"Symmetry, edge comfort, cup support, stretch, hardware strength and exact dimensions all require sample verification.",8)
    pages.append(page(5,"PATTERN STUDY",b))

    b=box_title(23,70,"ATELIER VERIFICATION REGISTER",345)
    b+=txt(25,91,"Source slide statements are distinguished from visual observation and unverified specifications.",9)
    entries=[
        ("M01","Cup cover","Pale blue","Silk-covered padded cup stated by slide; fibre %, weight, weave and supplier TBC."),
        ("M02","Floral overlay","Near-black","Darted embroidered overlay stated; exact thread, lace base, repeat and dart geometry TBC."),
        ("M03","Cradle / wings","Charcoal / black","Silk cradle wrapped in all-over lace stated; sheer wings visible; compositions TBC."),
        ("T01","Straps / elastic","Black","Contrast silk straps and fancy elastics stated; actual fibre and width TBC."),
        ("T02","Bow / hardware","Black / gold-tone","Satin bows and AP hardware stated; plated metal, dimensions and attachment TBC."),
        ("T03","Back closure","Black / gold-tone","Hook-and-eye visible on source back image; exact count / construction verify on sample."),
    ]
    y=110
    for code,name,col,description in entries:
        b+=rect(23,y,796,50,"#f5f1ed" if int(code[-1])%2 else "#fff","none")
        b+=txt(31,y+15,code,10)+txt(83,y+15,name,10)+txt(213,y+15,col,9)+txt(338,y+15,description,8)
        b+=rule(23,y+50,819,y+50,"#c8c0bc",.4)
        y+=55
    b+=box_title(23,466,"MEASUREMENT / COLOUR CONTROL",330)
    b+=lines(25,488,["All measurements, grading, size range, tolerances, Pantone values, fibre percentages and production machine settings: TBC.","Visual colour estimates: pale ice blue, near-black embroidery / lace, black straps, gold-tone hardware.","The slide's AED 765 is a source listing price, not a manufacturing cost or technical specification."],9,20)
    b+=txt(25,568,"STATUS: REVIEW DOSSIER · NOT PRODUCTION READY WITHOUT PHYSICAL SAMPLE",9)
    pages.append(page(6,"VERIFICATION REGISTER",b))

    b=box_title(23,70,"ORIGINAL PHOTOGRAPHS · SOURCE SLIDE 1",405)
    b+=txt(25,91,"Five image objects from the user-supplied slide. No external product imagery is used.",9)
    for path,x,y,w,h,label in [(p1,23,108,184,322,"SOURCE IMAGE 01 · MODEL FRONT"),(p2,216,108,184,322,"SOURCE IMAGE 02 · FULL LOOK"),(p3,409,108,184,322,"SOURCE IMAGE 03 · SIDE"),(front,602,108,216,210,"SOURCE IMAGE 04 · PRODUCT FRONT"),(back,602,331,216,210,"SOURCE IMAGE 05 · PRODUCT BACK")]:
        b+=img(path,x,y,w,h)
        b+=txt(x+w/2,y+h+10,label,7,"middle")
    b+=lines(24,463,["The model photographs also show matching briefs. They are outside this bra dossier's garment scope.","Product images are extracted directly from slide 1; alpha masks were combined for transparent presentation.","Native source image dimensions: 576 × 720 px each. The source PDF and extracted objects remain in source/."],8,16)
    pages.append(page(7,"ORIGINAL SOURCE IMAGES",b))

    doc=fitz.open()
    for i,s in enumerate(pages,1):
        path=ART/f"clarette_page_{i:02d}.svg"
        path.write_text(s)
        svg=fitz.open("svg",s.encode())
        pdf=fitz.open("pdf",svg.convert_to_pdf())
        doc.insert_pdf(pdf)
    pdfpath=OUT/"ABC_Clarette_AP12768400001_Dossier.pdf"
    doc.save(pdfpath,garbage=4,deflate=True)
    doc.close()
    (OUT/"build_manifest.json").write_text(json.dumps({"pdf":str(pdfpath.relative_to(ROOT)),"page_count":7,"pdf_sha256":sha(pdfpath),"source_pdf_sha256":sha(SOURCE/"canva_reference.pdf"),"editable_svgs":[p.name for p in sorted(ART.glob("clarette_page_*.svg"))]},indent=2)+"\n")
    return pdfpath


if __name__=="__main__":
    print(build())
