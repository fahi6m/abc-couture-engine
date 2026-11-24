"""Build the Nelle Page 3 technical review from the three exact-SKU photographs."""
import base64
from html import escape
from io import BytesIO
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
FRONT = "713982"
BACK = "713983"
MACRO = "713977"
RED = "#bf182d"
DARK = "#871326"
INK = "#251a20"
RULE = "#d8c9c8"

parts = ['''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 width="420mm" height="297mm" viewBox="0 0 1190.551 841.89">
 <title>Nelle Rouge AP12654600600 — Design, Materials &amp; Technical Flats</title>
 <desc>Editable photographic reconstruction. Fabric samples and details are native-pixel photographic crops.</desc>
 <defs>
   <pattern id="tulle" width="7" height="5" patternUnits="userSpaceOnUse">
     <rect width="7" height="5" fill="#fff0ef"/>
     <path d="M0 2.5L3.5 0 7 2.5 3.5 5Z" fill="none" stroke="#cc6473" stroke-width=".65"/>
   </pattern>
   <pattern id="net" width="9" height="7" patternUnits="userSpaceOnUse">
     <rect width="9" height="7" fill="#e55d68"/>
     <path d="M0 0L9 7M0 7L9 0" stroke="#b8273e" stroke-width=".6" opacity=".65"/>
   </pattern>
 </defs>''']
photo_metrics = []


def group(identifier, transform=""):
    parts.append(f'<g id="{identifier}" transform="{transform}">')


def close():
    parts.append("</g>")


def rect(x, y, w, h, fill, stroke="none", rx=0):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>')


def path(d, fill="none", stroke=RED, width=5, extra=""):
    parts.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def label(x, y, value, size=11, weight=400, fill=INK, anchor="start", serif=False):
    family = "Liberation Serif" if serif else "DejaVu Sans"
    parts.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(value)}</text>')


def lines(x, y, values, size=11, leading=16, fill=INK):
    for index, value in enumerate(values):
        label(x, y + index * leading, value, size, fill=fill)


def heading(x, y, width, value):
    rect(x, y - 15, width, 21, "#f4e9e4")
    label(x+8, y, value, 14, 700, DARK)


def photograph(name, bounds, x, y, w, h, note):
    with Image.open(HERE / "source" / f"{name}.jpg") as original:
        image = original.crop(bounds)
        encoded = BytesIO()
        image.save(encoded, "PNG")
    native_w, native_h = image.size
    scale = min(w / native_w, h / native_h)
    actual_w, actual_h = native_w * scale, native_h * scale
    x += (w - actual_w) / 2
    y += (h - actual_h) / 2
    data = base64.b64encode(encoded.getvalue()).decode()
    parts.append(f'<image x="{x:.3f}" y="{y:.3f}" width="{actual_w:.3f}" height="{actual_h:.3f}" xlink:href="data:image/png;base64,{data}"/>')
    photo_metrics.append((note, name, bounds, int(72 / scale)))


# Drawn in the retailer packshot coordinate system. The opposite cup is
# mirrored for the flat. Its embroidery placement varies in the photograph.
UPPER = "M117 526 Q144 520 166 535 Q185 516 208 516 L218 545 Q247 520 275 534 Q301 541 307 562 Q330 531 363 549 Q391 559 409 584 Q435 571 453 592 Q486 605 507 640 L517 650 L498 752 Q397 695 345 662 Q253 611 147 665 Q122 621 117 526Z"
LOWER = "M147 665 Q241 609 345 662 Q413 692 498 752 C466 803 407 869 344 886 C214 912 160 824 147 665Z"
WIRE = "M147 665 C161 792 193 877 282 887 C367 905 445 846 498 752"
WING = "M116 676 L147 665 C167 797 199 872 282 887 Q203 903 137 876Z"
STRAP_F = "M146 131H171 C163 243 139 413 141 490 L122 503 C117 421 137 245 146 131Z"
STRAP_B = "M139 133H162 C143 248 139 390 147 487 Q151 574 177 663 L156 670 Q134 609 125 526 C116 403 122 248 139 133Z"
WING_B = "M113 696 Q153 717 154 691 L153 669 Q163 685 179 669 Q195 690 217 705 C297 774 390 824 493 828 L493 894 C397 901 223 915 133 877Z"
GORE = "M498 744Q512 761 524 765Q537 762 551 744 Q570 804 631 879 Q590 901 557 899 Q523 933 491 907 Q456 903 417 886 Q464 845 498 744Z"

CROWN_CURVES = [
    "M153 650 C135 610 132 553 158 552 C181 555 171 597 160 622",
    "M164 622 C163 590 178 532 196 535 C219 540 195 581 182 599",
    "M174 637 C204 586 233 536 268 551 C300 568 280 594 252 599 C220 605 195 622 180 648",
    "M216 635 C240 619 290 597 322 613 C346 624 342 647 332 656",
    "M407 687 C401 625 370 603 328 590 C305 582 315 549 339 556 C382 561 412 601 426 669",
    "M430 679 C430 655 429 611 444 604 C462 595 478 614 473 632 C468 650 451 666 445 674",
    "M439 701 C454 668 488 663 485 693 C483 712 452 720 430 725",
]
PETALS = [
    "M-10 -12 C-30 -27 -48 -74 -79 -62 C-112 -50 -105 -18 -75 -13 C-51 -9 -28 -5 -11 -3",
    "M-2 -14 C-21 -35 -38 -80 -15 -86 C14 -93 32 -55 11 -31 L6 -13",
    "M11 -10 C32 -35 71 -46 77 -23 C84 5 43 20 14 7",
    "M12 9 C41 15 79 42 61 62 C43 80 11 64 5 19",
    "M2 16 C19 48 18 93 -11 90 C-43 86 -37 53 -12 16",
    "M-12 10 C-31 30 -67 48 -79 31 C-97 8 -53 -8 -18 1",
]


def daisy(identifier, transform):
    group(identifier, transform)
    for petal in PETALS:
        path(petal, width=7)
        path(petal, stroke="#e84b57", width=2, extra='stroke-dasharray="2 4"')
    path("M-15 2C-13 -15 7 -17 16 -5 C26 11 0 22 -14 12Z", "#e64a58", DARK, 3)
    close()


def bow(identifier, transform):
    group(identifier, transform)
    path("M0 0Q-29 -36 -53 -24 L-56 0 Q-36 19 -5 10 Q-31 19 -47 54 L-20 46 0 13 Q22 31 38 52 L40 27 12 9 Q36 11 55 -2 L50 -24 Q29 -24 0 0Z", "#d32a38", DARK, 3)
    path("M-13 3Q-37 -10 -49 -15 M9 3Q34 -9 48 -14", stroke="#ed6571", width=3)
    rect(-10, -8, 20, 20, "#a6152a", DARK, 5)
    close()


def upper(identifier):
    group(identifier)
    path(UPPER, "url(#tulle)", RED, 5, extra='stroke-dasharray="3 2"')
    for curve in CROWN_CURVES:
        path(curve, width=7)
        path(curve, stroke="#ed5260", width=2, extra='stroke-dasharray="2 4"')
    close()


def lower(identifier):
    group(identifier)
    path(LOWER, "url(#tulle)", RED, 5)
    parts.append(f'<clipPath id="{identifier}-outline"><path d="{LOWER}"/></clipPath>')
    parts.append(f'<g clip-path="url(#{identifier}-outline)">')
    daisy(identifier + "-main-daisy", "translate(277 746) rotate(-12) scale(1.08 .95)")
    daisy(identifier + "-medial-daisy", "translate(426 831) rotate(49) scale(.84 1.03)")
    daisy(identifier + "-side-daisy", "translate(160 803) rotate(-20) scale(.75)")
    close()
    path("M253 634 C262 712 271 790 335 881", stroke=DARK, width=11)
    path("M147 665 Q241 609 345 662 Q413 692 498 752", stroke=DARK, width=12)
    path("M147 665 Q241 609 345 662 Q413 692 498 752", stroke="#ed5565", width=2, extra='stroke-dasharray="5 4"')
    close()


def front_half(identifier, transform):
    group(identifier, transform)
    path(WING, "url(#net)", DARK, 6)
    path(STRAP_F, "#e13243", DARK, 3)
    path("M150 139Q134 311 129 470", stroke="#f47880", width=3, extra='stroke-dasharray="5 4"')
    upper(identifier + "-upper")
    lower(identifier + "-lower")
    path(WIRE, stroke=DARK, width=15)
    path(WIRE, stroke="#e35362", width=3, extra='stroke-dasharray="5 4"')
    bow(identifier + "-strap-bow", "translate(130 505) rotate(-11) scale(.62)")
    close()


def rear_half(identifier, transform):
    group(identifier, transform)
    path(STRAP_B, "#df3444", DARK, 3)
    path("M144 140 Q118 352 134 499 Q139 586 166 654", stroke="#f46f7a", width=3, extra='stroke-dasharray="5 5"')
    path(WING_B, "url(#net)", DARK, 5)
    path("M115 702Q153 723 158 693L157 681Q170 695 178 679Q198 701 217 715C300 782 398 833 490 835 M137 871Q226 904 490 890", stroke=RED, width=8)
    rect(124, 498, 26, 43, "none", "#b08646", 8)
    path("M126 502H148 M126 537H146", stroke="#e1be73", width=5)
    parts.append('<ellipse cx="167" cy="670" rx="13" ry="9" fill="#fff" stroke="#b58b4b" stroke-width="4"/>')
    close()


def mark(x, y, value):
    parts.append(f'<circle cx="{x}" cy="{y}" r="8.5" fill="#fff" stroke="{DARK}" stroke-width="1.4"/>')
    label(x, y+3, value, 9, 700, DARK, "middle")


rect(0, 0, 1190.551, 841.89, "white")
label(32, 40, "NELLE ROUGE", 31, 700, DARK, serif=True)
label(34, 63, "DESIGN, MATERIALS & TECHNICAL FLATS", 15, 700)
label(1158, 39, "AP12654600600  /  DOSSIER PAGE 3", 12, 700, anchor="end")
label(1158, 62, "A3 LANDSCAPE  /  REVIEW CANDIDATE", 11, fill=DARK, anchor="end")
path("M32 76H1158", stroke=INK, width=1)

heading(32, 101, 209, "DESIGN AND MATERIALS")
lines(35, 124, ["Agent Provocateur Nelle Rouge", "Underwired demi / balconette", "Three-part embroidered cups", "Open centre above the gore bow", "Adjustable red shoulder straps", "U-back with hook-and-eye tape"], 10.5, 16)
photograph(FRONT, (91, 449, 953, 926), 34, 222, 191, 107, "Front evidence")
label(35, 342, "SKU-MATCHED RETAILER PHOTO", 8.7, 700, DARK)

group("front-flat", "translate(222 69) scale(.313)")
path(GORE, "url(#tulle)", RED, 6)
path("M450 884H595 M481 887Q518 925 559 887", stroke=RED, width=8)
front_half("front-left", "")
front_half("front-right", "translate(1050 6) scale(-1 1)")
bow("centre-bow", "translate(524 778) scale(1.1)")
close()
mark(277, 235, "A")
mark(384, 295, "B")
label(386, 378, "FRONT", 12, 700, anchor="middle")

group("back-flat", "translate(557 69) scale(.313)")
rear_half("back-left", "")
rear_half("back-right", "translate(1048) scale(-1 1)")
path("M488 829H558V892H488Z", "#cf2438", DARK, 4)
path("M555 829H608V896L555 892Z", "#bd182c", DARK, 4)
for y in (848, 874):
    path(f"M497 {y-5}H505V{y+5}H497 M547 {y}H556", stroke="#d9b26c", width=3)
close()
mark(615, 230, "C")
mark(743, 330, "D")
label(721, 378, "BACK", 12, 700, anchor="middle")

heading(902, 101, 256, "EVIDENCE NOTES")
lines(905, 124, [
    "OBSERVED · exact-SKU exterior imagery",
    "RETAILER · catalog description only",
    "TBC · sample, supplier or lab check",
], 10.5, 17)
path("M905 176H1158", stroke=RULE, width=1)
lines(905, 195, [
    "A  ·  Embroidered scalloped cup edge",
    "B  ·  Cup seams and wire channel",
    "C  ·  Rear slider and strap ring",
    "D  ·  Hook-and-eye closure tape",
], 10.5, 17)
path("M905 259H1158", stroke=RULE, width=1)
lines(905, 279, [
    "Exterior outlines traced by eye.",
    "Mirrored flats regularise the silhouette.",
    "Daisy placement varies across the cups.",
    "NOT TO SCALE — NON IN SCALA",
], 10, 17)

path("M32 391H1158", stroke=RULE, width=1)
heading(32, 414, 463, "EXPLODED COMPONENTS")
heading(511, 414, 647, "DETAIL STUDIES · PHOTO EVIDENCE")
# Each drawn part is separate and carries the same material codes as the register.
group("exploded-cup-crown", "translate(24 313) scale(.216)")
upper("crown-panel")
close()
group("exploded-lower-cup", "translate(5 379) scale(.192)")
lower("lower-panel-pair")
close()
group("exploded-lower-panel-division", "translate(134 493)")
path("M0 0Q11 -5 24 -2 Q27 21 40 39 Q9 43 0 0Z", "url(#tulle)", RED, 1.5)
path("M31 -1Q45 2 65 16 Q53 35 45 38 Q36 28 31 -1Z", "url(#tulle)", RED, 1.5)
close()
group("exploded-cradle", "translate(177 337) scale(.21)")
path(WIRE, stroke=DARK, width=15)
close()
group("exploded-wing", "translate(269 330) scale(.205)")
path(WING_B, "url(#net)", DARK, 6)
close()
group("exploded-strap", "translate(349 440)")
path("M0 3H62V11H0Z", "#d3273c", DARK, 1.6)
rect(35, 0, 13, 14, "none", "#aa8245", 3)
parts.append('<ellipse cx="70" cy="7" rx="6" ry="5" fill="none" stroke="#aa8245" stroke-width="2"/>')
close()
group("exploded-gore-and-bow", "translate(434 492)")
path("M-11 -9Q0 1 11 -9L19 14Q0 26 -19 14Z", "url(#tulle)", RED, 2)
bow("exploded-gore-bow", "scale(.16)")
close()
group("exploded-closure", "translate(387 514)")
rect(0, 0, 29, 17, "#d64251", DARK, 2)
rect(34, 0, 30, 17, "#b52135", DARK, 2)
path("M7 5H12V8H7M7 11H12V14H7M34 5H38M34 12H38", stroke="#edc775", width=1.1)
close()
for x,y,text in [
    (36, 489, "Upper cup · F01 / T01"), (36, 557, "Lower cup and seam-derived zones · F01 / T01"),
    (215, 542, "Wire path · T03"), (290, 534, "U-wing · F02 / T02"),
    (349, 466, "Strap + adjuster · T04 / H01"), (405, 478, "Gore · T05"),
    (387, 546, "Closure · H02"),
]:
    label(x,y,text,8.6,700)
path("M95 492V497 M107 520H129 M203 519H213 M282 505H289 M373 507L393 490", stroke="#91747b", width=1, extra='stroke-dasharray="3 3"')
label(34, 582, "One side shown. Left/right pairs meet at the gore and rear closure.", 9.5, fill=DARK)
label(34, 595, "Visible panel relationships only. Internal layers and cutting shapes TBC.", 9.5, fill=DARK)

details = [
    (511, "A  Embroidery & scalloped edge", MACRO, (16, 149, 601, 689)),
    (729, "B  Cup seam & wire channel", FRONT, (119, 595, 506, 899)),
    (947, "C  Slider, ring & attachment", BACK, (82, 459, 265, 737)),
]
for x, title, source, bounds in details:
    rect(x, 430, 211, 145, "#fcf9f8", RULE)
    # A slimmer contact print retains >300 PPI for the tight crop.
    photograph(source, bounds, x+2, 438 if source == MACRO else 432, 207, 128 if source == MACRO else 141 if source == FRONT else 64, title)
    if source == BACK:
        photograph(BACK, (421, 752, 625, 900), x+3, 501, 205, 67, "D Hook-and-eye closure")
        label(x+11, 556, "D", 12, 700, DARK)
    label(x+2, 592, title, 10, 700)
label(949, 605, "D  Rear closure shown below slider and ring", 8.5, fill=DARK)

heading(32, 626, 1126, "FABRIC, TRIM & COLOUR REGISTER")
headers = ["CODE", "PHOTO", "MATERIAL / LOCATION", "APPEARANCE", "COLOUR", "EVIDENCE / SAMPLE CHECK"]
columns = (32, 82, 135, 385, 589, 720, 1158)
rect(32, 636, 1126, 20, "#f2e7e5")
for index, header in enumerate(headers):
    label(columns[index]+6, 650, header, 9, 700, DARK)
rows = [
    ("F01", MACRO, (310, 426, 392, 494), "Tulle ground · cups / gore", "Sheer, fine net", "Red", "Observed ground. Retailer specifies Italian tulle. Weight and layer composition TBC."),
    ("F02", BACK, (280, 814, 408, 884), "Wing mesh · U-back", "Semi-sheer, fine net", "Red", "Observed. Stretch, recovery, layer composition and weight TBC."),
    ("T01", MACRO, (64, 217, 217, 353), "Daisy embroidery · cups / gore", "Raised thread, open scallops", "Red", "Observed. Thread type, repeat dimensions and exact artwork TBC."),
    ("T02", BACK, (251, 744, 390, 820), "Edge binding · wings / underband", "Dense red edge", "Red", "Observed. Elastic specification, seam and stitch class TBC."),
    ("T03", FRONT, (169, 785, 297, 897), "Wire channel / side support", "Bound wire curve", "Red", "Channel observed. Retailer lists wire and boning. Internal specs TBC."),
    ("T04", BACK, (118, 341, 180, 483), "Adjustable strap tape", "Narrow, opaque tape", "Red", "Observed. Width, fibre and stretch specification TBC."),
    ("T05", FRONT, (451, 731, 599, 850), "Bows · strap bases / gore", "Satin sheen", "Red", "Observed. Fibre and attachment method TBC."),
    ("H01", BACK, (108, 484, 172, 553), "Slider and ring · rear strap", "Gold-tone metal appearance", "Gold tone", "Observed. Base metal, finish and dimensions TBC."),
    ("H02", BACK, (480, 826, 570, 893), "Hook-and-eye · centre back", "Red tape / gold-tone points", "Red / gold tone", "Observed. Retailer confirms fastening type. Gauge and tape specs TBC."),
]
for i, (code, source, bounds, material, appearance, colour, evidence) in enumerate(rows):
    y = 656 + 16.4*i
    rect(32, y, 1126, 16.4, "white" if i % 2 == 0 else "#faf5f3")
    label(39, y+11.9, code, 9.2, 700, DARK)
    photograph(source, bounds, 84, y+.6, 47, 15.2, code + " photo swatch")
    for x, content in zip(columns[2:6], [material, appearance, colour, evidence]):
        label(x+(20 if x == columns[4] else 6), y+11.9, content, 9.1)
    chip = "#bc2739" if colour.startswith("Red") else "#ba945a"
    rect(595, y+4, 9, 9, chip, RULE, 1)
    if colour == "Red / gold tone":
        rect(599.5, y+4, 4.5, 9, "#ba945a", rx=1)
for x in columns:
    path(f"M{x} 636V803.6", stroke=RULE, width=.55)
path("M32 803.6H1158", stroke=RULE, width=.65)
label(32, 818, "COLOUR  ·  Approximate visual match. Physical swatch and Pantone TBC.", 8.8, 700, DARK)
label(32, 831, "COMPOSITION TBC — LAB / SUPPLIER TO CONFIRM  ·  Retailer lists 100% polyester at product level.", 8.8, fill=DARK)
label(1158, 831, "Retailer source images 713982 / 713983 / 713977", 8.8, fill=DARK, anchor="end")


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "NELLE_PAGE3_EDITABLE.svg").write_text("\n".join([*parts, "</svg>"]) + "\n", encoding="utf-8")
    report = ["Placement\tSource\tCrop bounds in native pixels\tMinimum effective PPI (rounded down)"]
    report += [f"{note}\t{source}\t{bounds}\t{ppi}" for note, source, bounds, ppi in photo_metrics]
    (args.output / "NELLE_PAGE3_IMAGE_PPI.tsv").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
