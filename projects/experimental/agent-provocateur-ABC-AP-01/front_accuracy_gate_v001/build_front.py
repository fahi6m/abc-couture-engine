"""One front flat: manually registered contours in source-image coordinates.

SVG is the single geometry source; the PNG and PDF render that SVG unchanged.
All coordinates describe the 408 x 342 photographic projection, not millimetres.
"""

import hashlib
import json
from pathlib import Path

import fitz
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "v004/reference_original/photo_02_product_front.png"
SVG = ROOT / "Claramae_FRONT_RECONSTRUCTION.svg"
PNG = ROOT / "Claramae_FRONT_PREVIEW.png"
PDF = ROOT / "Claramae_FRONT_SOURCE_COMPARISON.pdf"

FEATURES = [
    (
        "E01",
        "Outer silhouette",
        "Product front: (9,174)-(398,337); model front",
        "OBSERVED",
        "Projected shape traced; no flattening into a production block.",
    ),
    (
        "E02",
        "Cup mesh and transparency",
        "Product front lower cups; model front and three-quarter",
        "OBSERVED",
        "Black sheer ground; pale display fill is schematic, not opaque lining.",
    ),
    (
        "E03",
        "Curved underwire/cradle",
        "Product front: (25,181)-(195,216), (213,216)-(376,179)",
        "OBSERVED",
        "Continuous U channels connect to gore and underband; wire gauge unknown.",
    ),
    (
        "E04",
        "Vertical cup seams",
        "Product front: (128,194)-(119,311), (279,194)-(287,312)",
        "OBSERVED",
        "Two visible black seam tracks; internal panel construction TBC.",
    ),
    (
        "E05",
        "Centre gore and bow",
        "Product front centre: (182,201)-(225,315)",
        "OBSERVED",
        "Gore connects both cups; bow loops and tails follow visible placement.",
    ),
    (
        "E06",
        "Lace and heart embroidery",
        "Product front: left (23,174)-(160,220); right (247,184)-(379,219)",
        "OBSERVED",
        "Uneven scalloped contour and individually placed heart/leaf outlines; fine repeat TBC.",
    ),
    (
        "E07",
        "Gathered pale ruffle",
        "Product front: (12,198)-(183,246), (222,220)-(393,241)",
        "OBSERVED",
        "Uneven folds follow source distribution; exact fold topology unresolved.",
    ),
    (
        "E08",
        "Shoulder straps and two outer bows",
        "Product front: (20,3)-(40,179), (367,3)-(385,179)",
        "OBSERVED",
        "Straps connect at outer cup peaks; no invented front adjuster.",
    ),
    (
        "E09",
        "Side wings and lower elastic",
        "Product front lower perimeter; model side view",
        "OBSERVED",
        "Wings share edges with cup/cradle. Picot edge drawn as a visual approximation.",
    ),
    (
        "E10",
        "Texture and internal construction",
        "Thread-scale detail not resolved in available 408 x 342 source",
        "PROPOSED / TBC",
        "Hatching indicates transparency only. Fibre, stitch class and all dimensions: LAB MUST CONFIRM.",
    ),
]


def make_svg():
    out = [
        """<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1632" height="1368" viewBox="0 0 408 342">
<title>Claramae balconette bra — front photographic reconstruction — review only</title>
<desc>Manually reconstructed from unchanged AP-01 product front, corroborated by model front, three-quarter and side photographs. Editable vector paths. Coordinates are image units, not garment measurements. OBSERVED feature placements; fine embroidery, textile hatching and projection regularisation PROPOSED / TBC. LAB MUST CONFIRM hidden construction.</desc>
<defs>
 <pattern id="mesh" width="1.55" height="1.55" patternUnits="userSpaceOnUse"><path d="M0 0L1.55 1.55M0 1.55L1.55 0" fill="none" stroke="#46433f" stroke-width=".15" opacity=".22"/></pattern>
 <pattern id="ribbon" width="1" height="1" patternUnits="userSpaceOnUse"><path d="M0 0L1 1" stroke="#9c9690" stroke-width=".15" opacity=".24"/></pattern>
 <clipPath id="cups-clip"><path d="M25 178 C61 170 102 183 140 192 C161 195 179 203 195 216 C183 252 168 295 121 313 C74 331 36 278 25 178Z M213 216 C236 197 258 192 279 189 C318 172 346 173 376 178 C372 249 346 295 287 314 C244 313 224 268 213 216Z"/></clipPath>
</defs>
<g id="E01-E09-band-and-wings" stroke="#242321" stroke-width=".75" stroke-linejoin="round">
 <path id="wing-silhouette" fill="#77716b" fill-opacity=".28" d="M13 181 C12 217 8 276 13 329 C58 337 107 328 156 317 C179 312 191 312 204 313 C249 312 301 334 391 331 C398 282 399 224 389 180 L376 179 C371 254 347 296 287 314 C248 315 225 268 213 216 L195 216 C184 258 168 300 120 314 C67 326 33 278 25 180Z"/>
 <path fill="url(#mesh)" d="M13 181 C12 220 8 278 13 329 L391 331 C398 282 399 224 389 180 L376 179 C371 254 347 296 287 314 C248 315 225 268 213 216 L195 216 C184 258 168 300 120 314 C67 326 33 278 25 180Z"/>
 <path id="gore" fill="#343330" d="M195 216 C192 253 179 284 159 304 C184 300 192 301 204 301 C217 301 232 304 248 307 C227 283 216 252 213 216Z"/>
 <path id="underband" fill="#282725" d="M13 319 C64 327 117 315 156 307 C183 300 197 300 205 301 C253 300 306 322 392 320 L391 334 C307 336 250 315 205 314 C186 311 171 315 155 319 C101 333 56 340 14 334Z"/>
 <path d="M18 323 C69 331 118 318 157 311 C181 305 197 305 205 306 C254 304 308 326 388 325" fill="none" stroke="#66605a" stroke-width=".6"/>
</g>
<g id="E02-cup-ground" stroke="#625e58" stroke-width=".45">
 <path fill="#ece9e1" fill-opacity=".42" d="M25 178 C61 170 102 183 140 192 C161 195 179 203 195 216 C183 252 168 295 121 313 C74 331 36 278 25 178Z"/>
 <path fill="#ece9e1" fill-opacity=".42" d="M213 216 C236 197 258 192 279 189 C318 172 346 173 376 178 C372 249 346 295 287 314 C244 313 224 268 213 216Z"/>
 <path d="M18 168H393V320H18Z" fill="url(#mesh)" clip-path="url(#cups-clip)" stroke="none"/>
</g>
<g id="E03-continuous-underwire-channels" fill="none" stroke-linecap="round">
 <path d="M25 178 C31 241 55 298 119 315 C156 307 184 260 195 216 M213 216 C224 265 249 309 287 315 C346 298 371 242 376 178" stroke="#262624" stroke-width="6.5"/>
 <path d="M25 178 C31 241 55 298 119 315 C156 307 184 260 195 216 M213 216 C224 265 249 309 287 315 C346 298 371 242 376 178" stroke="#66615b" stroke-width=".65"/>
 <path d="M17 206 C20 259 34 296 60 316 M389 207 C387 258 377 294 353 318" stroke="#292827" stroke-width="4.7"/>
</g>
<g id="E04-vertical-cup-seam-tracks" fill="#292827" stroke="#514d49" stroke-width=".4">
 <path d="M124 192 L130 194 C125 230 122 272 122 313 L116 311 C116 267 121 225 124 192Z"/>
 <path d="M276 193 L282 191 C283 231 287 272 290 313 L284 313 C281 273 279 231 276 193Z"/>
</g>
<g id="E06-scalloped-upper-lace" stroke="#b5ad9f" stroke-width=".65" fill="#f5f0e4" fill-opacity=".23">
 <path d="M14 193 C15 184 20 186 23 181 C28 174 32 182 38 178 C44 170 48 176 54 177 C62 178 62 171 69 175 C75 181 82 174 86 179 C94 186 97 177 104 181 C109 188 116 181 120 188 C129 194 133 184 140 192 C149 190 151 199 160 198 C172 198 181 208 193 213 L184 239 C164 231 149 227 132 224 C102 220 73 210 48 211 C31 210 21 220 12 211Z"/>
 <path d="M216 213 C226 207 235 201 246 199 C253 191 257 198 264 191 C273 188 277 194 282 185 C291 184 294 178 302 181 C309 185 314 175 322 180 C330 185 332 175 340 178 C348 182 350 176 357 179 C364 176 368 183 374 180 C382 180 385 188 390 191 L395 212 C380 219 367 210 354 211 C327 213 305 220 282 222 C257 227 242 231 225 240Z"/>
 <path d="M15 198 C42 181 69 187 95 191 C130 194 159 207 190 219 M219 218 C246 204 272 198 300 192 C333 183 365 184 389 199" fill="none" stroke="#eee7d9" stroke-width="1.35"/>
 <path d="M17 202 C43 187 68 191 94 195 C130 198 158 210 188 222 M220 222 C245 209 273 202 302 197 C333 189 363 188 390 203" fill="none" stroke="#c8c0b2" stroke-width=".55"/>
</g>"""
    ]
    # Hand-placed irregular heart contours: source distribution has a gap at gore.
    hearts = [
        "M36 195 C31 188 30 185 34 184 C38 182 40 187 41 189 C44 182 50 184 49 189 C47 195 43 198 41 201Z",
        "M57 196 C51 190 50 186 54 185 C57 184 59 188 60 189 C63 183 69 186 67 191 C66 195 63 198 61 201Z",
        "M79 198 C72 191 72 188 76 187 C80 186 82 190 83 191 C86 186 92 188 90 193 C88 198 85 201 83 204Z",
        "M100 203 C94 197 94 192 98 192 C101 190 104 195 104 196 C108 192 113 194 110 200 C108 203 105 206 104 208Z",
        "M118 208 C114 203 115 198 118 198 C122 198 122 202 123 203 C127 200 130 202 128 206 L123 213Z",
        "M288 207 C282 202 281 197 285 195 C289 194 291 198 292 199 C296 192 302 196 299 202 L293 211Z",
        "M311 202 C305 197 304 190 309 189 C313 188 314 193 315 194 C320 187 326 191 323 197 L317 206Z",
        "M335 200 C329 193 330 188 333 187 C337 186 339 190 340 192 C344 185 350 189 347 195 L341 204Z",
        "M357 199 C352 194 352 188 355 187 C359 186 361 190 362 191 C366 187 371 190 368 195 L363 203Z",
    ]
    out.append(
        '<g id="E06-individually-placed-heart-embroidery" fill="none" stroke="#d8d0c1" stroke-width="1.05" stroke-linejoin="round">'
    )
    out.extend(f'<path d="{d}"/>' for d in hearts)
    out.append("</g>")
    # Floral connectors and tendrils are a visual interpretation of visible filigree.
    out.append(
        '<g id="E06-filigree-interpretation-TBC" fill="none" stroke="#c6bdaa" stroke-width=".55">'
    )
    out.extend(
        f'<path d="{d}"/>'
        for d in [
            "M28 200 C23 194 29 190 32 194 C37 201 26 209 22 206 M48 209 C44 202 50 198 53 201 C58 207 52 214 49 213",
            "M69 215 C64 207 72 202 76 206 C79 211 73 218 69 215 M89 219 C82 210 92 205 95 212 C99 219 92 222 89 219",
            "M111 223 C103 217 112 209 116 216 M135 228 C129 222 138 215 142 220 C144 225 139 232 135 228",
            "M273 226 C278 219 271 213 267 218 M299 223 C293 216 300 208 305 213 C309 221 303 225 299 223",
            "M325 217 C319 209 327 202 331 209 C334 214 329 219 325 217 M348 214 C343 207 350 202 354 207 M372 210 C365 201 374 197 378 204",
        ]
    )
    out.append("</g>")
    out.append("""<g id="E07-gathered-ruffle" stroke="#aaa395" stroke-width=".6" stroke-linejoin="round">
 <path fill="#f1ede4" fill-opacity=".72" d="M14 200 L18 208 25 204 27 217 36 212 39 226 47 219 51 229 58 222 65 233 71 224 80 235 86 225 95 237 102 228 110 240 117 231 125 241 133 231 142 242 149 231 159 243 166 232 176 242 183 225 C147 215 116 211 86 207 C57 203 35 197 14 200Z"/>
 <path fill="#f1ede4" fill-opacity=".72" d="M225 224 L228 239 235 230 243 242 252 232 259 243 268 231 277 241 284 228 293 239 301 227 310 235 318 224 326 235 333 221 342 232 350 219 359 229 366 216 375 224 382 211 391 216 395 201 C360 199 334 205 309 208 C280 212 251 217 225 224Z"/>
 <path d="M24 203 L25 215 M34 204 L38 222 M44 205 L49 224 M55 206 L62 229 M69 207 L77 229 M82 209 L91 231 M97 210 L107 234 M111 212 L122 236 M127 215 L139 237 M143 217 L156 237 M160 220 L173 237 M233 222 L234 235 M244 220 L250 236 M257 217 L264 237 M271 215 L278 235 M285 212 L291 233 M299 210 L306 229 M313 207 L323 229 M328 205 L337 226 M342 202 L353 224 M358 202 L368 219 M376 201 L384 213" fill="none" stroke="#c5bdad"/>
</g>
<g id="E08-connected-straps" fill="#282725" stroke="#171716" stroke-width=".7">
 <path d="M20 5 Q28 1 36 4 L35 105 C35 123 29 137 30 153 L24 180 L16 180 L20 152 C17 124 18 96 19 67Z"/>
 <path d="M367 4 Q376 1 383 5 L384 110 C384 129 380 145 383 158 L387 180 L378 182 L370 154 C368 127 367 104 367 78Z"/>
 <path d="M23 8 L22 103 M370 8 L372 108" fill="none" stroke="#68615a" stroke-width=".8"/>
</g>
<g id="E05-E08-three-satin-bows" fill="#292826" stroke="#141413" stroke-width=".65" stroke-linejoin="round">
 <path d="M23 144 C14 140 9 135 8 139 L6 151 C11 153 17 150 23 148 L18 163 10 180 21 176 30 151 C36 149 42 143 42 138 L35 130 C29 132 26 139 23 144Z"/>
 <path d="M27 148 L35 161 43 174 31 166 23 152Z"/>
 <path d="M373 143 C366 136 362 128 358 128 L351 137 C355 146 363 149 371 149 L358 168 354 180 367 174 378 152 C388 158 398 159 404 151 L401 141 C390 141 382 144 378 147 L385 163 395 174 388 155Z"/>
 <path d="M201 216 C193 210 186 200 182 201 L177 215 C181 223 191 225 200 223 L188 244 191 257 202 235 207 224 C216 229 225 230 227 224 L224 210 C216 210 211 216 207 219 L218 243 227 249 215 225Z"/>
 <path d="M22 145 L28 150 M371 144 L378 151 M201 217 L208 224" stroke="#69635b" stroke-width="2.8"/>
 <path d="M10 143 L21 147 M35 136 L27 146 M356 136 L371 147 M397 147 L379 150 M182 207 L200 220 M221 215 L210 221" fill="none" stroke="#5f5951" stroke-width=".55"/>
</g>
<g id="E09-lower-picot-interpretation-TBC" fill="none" stroke="#4b4740" stroke-width=".55">""")
    # Edge loops follow the lower contour; represent observed picot character only.
    import math

    for x in range(17, 390, 4):
        y = 333 - 20 * math.exp(-(((x - 203) / 75) ** 2))
        out.append(f'<path d="M{x} {y:.2f} q2 4 4 0"/>')
    out.append("</g></svg>")
    svg = "\n".join(out)
    # MuPDF does not render SVG pattern paint reliably. Explicit hatch paths keep
    # the same editable detail in SVG, PNG and PDF without black fallback fills.
    svg = svg.replace('fill="url(#mesh)"', 'fill="none"')
    hatch = [
        '<g id="E02-mesh-visualisation-TBC" stroke="#7e796f" stroke-width=".12" opacity=".25">'
    ]

    def bezier(a, b, c, d):
        return [
            tuple(
                (1 - t) ** 3 * a[k]
                + 3 * (1 - t) ** 2 * t * b[k]
                + 3 * (1 - t) * t * t * c[k]
                + t**3 * d[k]
                for k in (0, 1)
            )
            for t in [i / 35 for i in range(36)]
        ]

    contours = [
        bezier((25, 178), (61, 170), (102, 183), (140, 192))
        + bezier((140, 192), (161, 195), (179, 203), (195, 216))
        + bezier((195, 216), (183, 252), (168, 295), (121, 313))
        + bezier((121, 313), (74, 331), (36, 278), (25, 178)),
        bezier((213, 216), (236, 197), (258, 192), (279, 189))
        + bezier((279, 189), (318, 172), (346, 173), (376, 178))
        + bezier((376, 178), (372, 249), (346, 295), (287, 314))
        + bezier((287, 314), (244, 313), (224, 268), (213, 216)),
    ]
    # Intersect each mesh stroke with the sampled cup contour before emitting
    # it. No renderer-specific clipping or pattern paint is required.
    for poly in contours:
        for slope in (-0.65, 0.65):
            for intercept in range(-200, 600, 2):
                hits = []
                for a, b in zip(poly, poly[1:] + poly[:1]):
                    fa = a[0] - slope * a[1] - intercept
                    fb = b[0] - slope * b[1] - intercept
                    if fa * fb < 0:
                        t = fa / (fa - fb)
                        hits.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
                hits.sort(key=lambda p: p[1])
                for a, b in zip(hits[::2], hits[1::2]):
                    hatch.append(
                        f'<path d="M{a[0]:.3f} {a[1]:.3f} L{b[0]:.3f} {b[1]:.3f}" fill="none"/>'
                    )
    hatch.append("</g>")
    svg = svg.replace(
        '<g id="E03-continuous-underwire-channels"',
        "".join(hatch) + '<g id="E03-continuous-underwire-channels"',
    )
    # Round folded lower-edge vertices, preserving their irregular source
    # placement while avoiding the triangular teeth of the initial QA draft.
    import re

    def rounded_ruffle(match):
        d = match.group(1)
        head, tail = d.split(" C", 1)
        pts = [tuple(map(float, p)) for p in re.findall(r"(\d+) (\d+)", head)]
        if len(pts) < 5:
            return match.group(0)
        result = f"M{pts[0][0]} {pts[0][1]}"
        for i, p in enumerate(pts[1:-1], 1):
            prev, nxt = pts[i - 1], pts[i + 1]
            a = tuple(0.7 * p[k] + 0.3 * prev[k] for k in (0, 1))
            b = tuple(0.7 * p[k] + 0.3 * nxt[k] for k in (0, 1))
            result += f" L{a[0]:.2f} {a[1]:.2f} Q{p[0]} {p[1]} {b[0]:.2f} {b[1]:.2f}"
        result += f" L{pts[-1][0]} {pts[-1][1]} C" + tail
        return 'd="' + result + '"'

    svg = re.sub(r'd="(M14 200 L[^\"]+|M225 224 L[^\"]+)"', rounded_ruffle, svg)
    return svg


def build():
    if any(p.exists() for p in (SVG, PNG, PDF)):
        raise FileExistsError("Preserve earlier builds; choose a new review directory")
    SVG.write_text(make_svg())
    svg_doc = fitz.open(stream=SVG.read_bytes(), filetype="svg")
    vector_pdf = fitz.open(stream=svg_doc.convert_to_pdf(), filetype="pdf")
    vector_pdf[0].get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(PNG)
    # ONE comparison page, same aspect and display scale for photo and SVG.
    comparison = ROOT / "comparison_layout.pdf"
    c = Canvas(str(comparison), pagesize=landscape(A3))
    w, h = landscape(A3)

    def text(s, x, y, size=9, bold=False):
        c.setFillColor(colors.HexColor("#282623"))
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, s)

    text("CLARAMAE / FRONT ACCURACY GATE", 32, h - 36, 20, True)
    text(
        "ABC-AP-01  |  Experimental reconstruction  |  Independent approval required",
        33,
        h - 55,
        10,
    )
    c.line(32, h - 68, w - 32, h - 68)
    text("ORIGINAL PRODUCT PHOTOGRAPH / UNCHANGED", 37, h - 91, 10, True)
    text("EDITABLE VECTOR / SAME PHOTOGRAPHIC PROJECTION", 610, h - 91, 10, True)
    # Width 540 pt = raster source 54.4 effective PPI. Enlargement is for inspection only.
    c.drawImage(ImageReader(str(SOURCE)), 35, 266, 540, 540 * 342 / 408)
    for i, feat in enumerate(FEATURES):
        col = i // 5
        row = i % 5
        x = 35 + col * 575
        y = 241 - row * 39
        text(f"{feat[0]}  {feat[1]}  /  {feat[3]}", x, y, 8.5, True)
        detail = feat[4]
        if len(detail) > 92:
            split = detail.rfind(" ", 0, 92)
            text(detail[:split], x, y - 12, 8)
            text(detail[split + 1 :], x, y - 23, 8)
        else:
            text(detail, x, y - 12, 8)
    text(
        "Source: supplied AP reference part 1, page 6 / product-front image; model photographs corroborate visible construction.",
        35,
        32,
        8,
    )
    text(
        "NOT TO SCALE. No measurement, hidden seam specification or production-readiness claim. Full evidence coordinates in report.",
        35,
        20,
        8,
    )
    c.save()
    base = fitz.open(comparison)
    # ReportLab uses bottom-left; fitz uses top-left.
    rect = fitz.Rect(610, h - (266 + 540 * 342 / 408), 1150, h - 266)
    base[0].show_pdf_page(rect, vector_pdf, 0)
    base.save(PDF)
    comparison.unlink()
    audit = {
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "source_native_px": [408, 342],
        "png_px": [3264, 2736],
        "comparison_source_effective_ppi": round(408 / 540 * 72, 2),
        "new_raster_detail_created": False,
        "vector_geometry": "manually traced photographic projection; no measurement calibration",
        "features": [
            dict(zip(("id", "feature", "source_region", "evidence", "limitation"), f))
            for f in FEATURES
        ],
        "hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (SVG, PNG, PDF)},
    }
    (ROOT / "evidence_and_checksums.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    build()
