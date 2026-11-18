"""Independent render / layout checks for AP-01 v005 review supplements."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import fitz
from PIL import Image

PDF_NAME="ABC_AP01_v005_EVIDENCE_REVIEW_NOT_APPROVED.pdf"


def check_visual(directory):
    folder=Path(directory)
    path=folder/PDF_NAME
    if not path.is_file():
        raise FileNotFoundError(path)
    preview=folder/"previews"
    preview.mkdir(parents=True,exist_ok=True)
    findings=[]
    violations=[]
    with fitz.open(path) as doc:
        if len(doc)!=15:
            violations.append(f"EXPECTED_15_PAGES_GOT_{len(doc)}")
        for number in range(11,min(len(doc),15)+1):
            page=doc[number-1]
            pix=page.get_pixmap(matrix=fitz.Matrix(0.72,0.72),alpha=False)
            p=preview/f"AP01_v005_Page_{number:02d}.png"
            pix.save(p)
            image=Image.open(p).convert("L")
            hist=image.histogram()
            nonwhite=sum(hist[:245])
            coverage=nonwhite/(image.width*image.height)
            spans=0
            out_of_bounds=[]
            for block in page.get_text("dict")["blocks"]:
                if "lines" not in block:
                    continue
                for line in block["lines"]:
                    for span in line["spans"]:
                        if not span["text"].strip():
                            continue
                        spans+=1
                        x0,y0,x1,y1=span["bbox"]
                        if x0 < -1 or y0 < -1 or x1 > page.rect.width+1 or y1 > page.rect.height+1:
                            out_of_bounds.append(span["text"][:70])
            if coverage<0.009:
                violations.append(f"PAGE_{number}_NEAR_BLANK")
            if spans<12:
                violations.append(f"PAGE_{number}_INSUFFICIENT_TEXT_SPANS")
            if out_of_bounds:
                violations.append(f"PAGE_{number}_TEXT_OUT_OF_BOUNDS")
            findings.append({
                "page":number,"preview_png":str(p.relative_to(folder)),
                "preview_sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
                "rendered_px":[image.width,image.height],
                "nonwhite_coverage":round(coverage,4),
                "text_span_count":spans,
                "text_outside_page":out_of_bounds,
                "image_xrefs":len(page.get_images(full=True)),
            })
        protocol_text=doc[13].get_text()
        decision_text=doc[14].get_text()
        for token in ("OBIETTIVO DEL PROTOCOLLO ABC","CONTROLLO FINALE E CONSEGNA"):
            if token not in protocol_text:
                violations.append(f"PROTOCOL_SECTION_NOT_RENDERED:{token}")
        if "NOT APPROVED" not in decision_text:
            violations.append("APPROVAL_GUARDRAIL_MISSING")
    result={"status":"PASS" if not violations else "FAIL",
            "scope":"SUPPLEMENTAL_PAGE_VISUAL_RENDER_AND_BOUNDS_ONLY",
            "independent_couture_fidelity_approved":False,
            "production_ready":False,
            "findings":findings,"violations":violations}
    (folder/"ABC_AP01_v005_VISUAL_QC.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def package_review(directory):
    folder=Path(directory)
    dest=folder/"ABC_AP01_v005_Review_Package.zip"
    names=[
        PDF_NAME, "ABC_AP01_v005_QC.json","ABC_AP01_v005_VISUAL_QC.json",
        "ABC_AP01_v005_Page_Manifest.json","ABC_AP01_v005_View_Manifest.json",
        "ABC_AP01_v005_supplemental.pdf",
    ]
    names.extend(str(p.relative_to(folder)) for p in sorted((folder/"previews").glob("*.png")))
    with zipfile.ZipFile(dest,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name in names:
            p=folder/name
            if not p.is_file():
                raise FileNotFoundError(p)
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=(0o644 << 16)
            archive.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    return {"file":str(dest),"sha256":hashlib.sha256(dest.read_bytes()).hexdigest(),"items":names}


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",default="review_outputs")
    args=parser.parse_args()
    result=check_visual(args.output_dir)
    print(json.dumps({"status":result["status"],"violations":result["violations"],
                      "pages":[{"page":p["page"],"coverage":p["nonwhite_coverage"],
                                "text_spans":p["text_span_count"]} for p in result["findings"]]},indent=2))
    if result["status"]!="PASS":
        raise SystemExit(2)
    print(json.dumps(package_review(args.output_dir),indent=2))
