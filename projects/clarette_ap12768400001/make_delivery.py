"""Render, compare and check the Clarette review packet."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import fitz
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
sys.path.insert(0,str(REPO))
from engine.quality_gate_experimental import audit_dossier
SOURCE=ROOT/'source'
ART=ROOT/'artwork'
OUT=ROOT/'deliverables'
PROOFS=OUT/'proofs'
COMPARE=OUT/'comparison'
PROOFS.mkdir(exist_ok=True)
COMPARE.mkdir(exist_ok=True)
for folder in (PROOFS,COMPARE):
    for stale in folder.iterdir():
        if stale.is_file():stale.unlink()
PDF=OUT/'ABC_Clarette_AP12768400001_Dossier.pdf'
REF=REPO/'references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

source_manifest=json.loads((SOURCE/'source_manifest.json').read_text())
assert sha(SOURCE/source_manifest['source_pdf'])==source_manifest['source_pdf_sha256']
for im in source_manifest['images']:
    assert sha(SOURCE/im['original_stream_path'])==im['original_stream_sha256']
    assert sha(SOURCE/im['extracted_image_path'])==im['extracted_image_sha256']
    if 'soft_mask' in im:
        m=im['soft_mask']
        assert sha(SOURCE/m['original_stream_path'])==m['original_stream_sha256']
assert sha(REF)=='0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39'

doc=fitz.open(PDF)
ref=fitz.open(REF)
assert len(doc)==7 and len(ref)==6
assert all(abs(p.rect.width-842)<1 and abs(p.rect.height-595)<1 for p in doc)
svgs=sorted(ART.glob('clarette_page_*.svg'))
assert len(svgs)==7
vector_counts=[]
for p in svgs:
    root=ET.parse(p).getroot()
    vector_counts.append(sum(e.tag.endswith(('path','line','rect','ellipse')) for e in root.iter()))
assert vector_counts[2]>30

for i,p in enumerate(doc,1):
    pix=p.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
    pix.save(PROOFS/f'page_{i:02d}_144dpi.png')
    pix300=p.get_pixmap(matrix=fitz.Matrix(300/72,300/72),alpha=False)
    img300=Image.frombytes('RGB',[pix300.width,pix300.height],pix300.samples)
    img300.save(PROOFS/f'page_{i:02d}_300dpi.jpg',quality=90,subsampling=0)
    if i==3:
        img300.save(PROOFS/'page_03_high_resolution_preview.png')
        pix600=p.get_pixmap(matrix=fitz.Matrix(600/72,600/72),alpha=False)
        img600=Image.frombytes('RGB',[pix600.width,pix600.height],pix600.samples)
        img600.save(PROOFS/'page_03_600dpi_proof.jpg',quality=90,subsampling=0)

for j in range(6):
    a=ref[j].get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
    ra=Image.frombytes('RGB',[a.width,a.height],a.samples)
    rb=Image.open(PROOFS/f'page_{j+2:02d}_144dpi.png').convert('RGB')
    assert ra.size==rb.size
    canvas=Image.new('RGB',(ra.width*2,ra.height+35),'#ece9e6')
    canvas.paste(ra,(0,35));canvas.paste(rb,(ra.width,35))
    d=ImageDraw.Draw(canvas)
    d.text((14,10),f'APPROVED GOLDEN PAGE {j+1}  |  CLARETTE DOSSIER PAGE {j+2}  |  EQUAL A4 DISPLAY WIDTH',fill='#222')
    canvas.save(COMPARE/f'golden_{j+1:02d}_vs_clarette_{j+2:02d}.png')

tiles=[]
for j in range(6):
    im=Image.open(COMPARE/f'golden_{j+1:02d}_vs_clarette_{j+2:02d}.png')
    im.thumbnail((1600,620))
    tiles.append(im)
montage=Image.new('RGB',(1600,620*6),'#eee')
for j,im in enumerate(tiles):montage.paste(im,(0,j*620))
montage.save(COMPARE/'all_six_equal_width_comparison.jpg',quality=90)

ppi=[]
for pg,p in enumerate(doc,1):
    for xref,*_ in p.get_images(full=True):
        info=doc.extract_image(xref)
        if not info:continue
        for r in p.get_image_rects(xref):
            if r.width and r.height:
                ppi.append({'page':pg,'xref':xref,'pixels':[info['width'],info['height']],
                    'placed_pt':[round(r.width,2),round(r.height,2)],
                    'effective_ppi':[round(info['width']*72/r.width,1),round(info['height']*72/r.height,1)]})
minppi=min(min(v['effective_ppi']) for v in ppi)
page_manifest=[{'type':t,'look_id':'clarette_ap12768400001'} for t in (
    'cover','source_view_board','technical_drawing','construction_details',
    'pattern_study','verification_register','original_references')]
views={}
for role,asset in [('front','image-001-000.jpg'),('true_side','image-001-002.jpg'),
                   ('three_quarter','image-001-002.jpg'),('back','image-001-005.png')]:
    p=SOURCE/asset
    views[role]={'source':str(p.relative_to(REPO)),'evidence_state':'OBSERVED','sha256':sha(p)}
gate=audit_dossier(PDF.relative_to(REPO),look_count=1,page_manifest=page_manifest,
    view_manifest={'clarette_ap12768400001':views})
(OUT/'EXPERIMENTAL_GATE_RESULT.json').write_text(json.dumps(gate,indent=2)+'\n')
report={
    'source_integrity':'PASS: original PDF and each extracted original image stream rehashed',
    'reference_integrity':'PASS: approved 6-page PDF matches stated SHA-256',
    'dossier_pdf':'PASS: 7 landscape A4 pages parse and render',
    'svg_integrity':f'PASS: 7 SVG files parse; page 3 has {vector_counts[2]} editable vector primitives',
    'render_checks':'PASS: all pages at 144 and 300 DPI; page 3 at 600 DPI',
    'comparison_checks':'PASS: six equal-width Golden-to-dossier comparison images generated',
    'minimum_effective_embedded_image_ppi':minppi,
    'source_photo_ppi':'Effective PPI varies by placement. Enlarged construction studies are below 300 PPI because the slide has limited native pixels.',
    'image_ppi_items':ppi,
    'verdicts':{
        'visual_fidelity':'PARTIAL: composition follows the six board roles, but illustration finish and embroidered motif tracing are visibly below the approved Golden.',
        'technical_evidence':'PARTIAL: original slide, five image objects, exact streams and visible features are preserved; unseen construction, measurements and composition remain TBC. Enlarged crop PPI is limited by source pixels.',
        'dossier_integration':'PARTIAL: independent Clarette packet is complete, but the existing experimental gate rejects A4 pages and lacks an evidence state for unavailable model views.'},
    'existing_experimental_gate':gate,
    'repository_tests':{
        'command':'PYTHONPATH=/tmp/abc-pytest python -m pytest -q',
        'passed':105,'failed':13,'skipped':2,
        'failure_cause':'All 13 failures reference absent legacy review_outputs or v006_outputs through v008_outputs directories. These paths are absent in the fetched branch and are unrelated to the new Clarette project.'},
    'source_pdf_sha256':sha(SOURCE/'canva_reference.pdf'),
    'dossier_pdf_sha256':sha(PDF),
}
(OUT/'VISUAL_QC_REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
lines=[
    '# Clarette visual QC',
    '',
    'Source: user slide 1, Clarette Plunge Underwired Bra (AP12768400001). Five image objects, one garment. Original PDF and every image stream have been preserved and rehashed.',
    '',
    '| Gate | Verdict | Evidence |','|---|---|---|',
    '| Visual fidelity | PARTIAL | Golden board roles and dense page 3 layout are followed; vector motif and fashion illustration quality remain visibly below the approved six-page artwork. |',
    '| Technical evidence | PARTIAL | Cup overlay, edge, straps and closure are supported by the slide; hidden details are TBC. Enlarged detail crops are limited by source pixels. |',
    '| Dossier integration | PARTIAL | Seven-page A4 PDF and seven editable SVG boards are packaged. The branch experimental gate requires A3 and four view categories, including unavailable model views. |',
    '',
    '## Print and source resolution',
    '',
    f'Minimum effective embedded-image PPI: **{minppi}** (enlarged construction crop). The 300 and 600 DPI proof files are output raster dimensions, not 300 or 600 PPI photographic detail. Vector lines remain resolution independent. The native product photographs are 576 × 720 px.',
    '',
    '## Visually inspected differences against the Golden',
    '',
    '- Page 2 / dossier 3: hierarchy, photo-backed details, separated components and a materials register are present. The main flat uses editable paths traced from the source product image. The Golden still has finer finishing, tighter technical detail and better integrated callouts.',
    '- Page 1 / dossier 2: the slide lacks a model back view. The source product rear view is labelled explicitly; no invented model back illustration was substituted.',
    '- Pages 3–4 / dossier 4–5: construction and pattern studies are review illustrations. Pattern scale, hidden joins and production specifications require a physical sample.',
    '- Page 6 / dossier 7: all five original source image objects appear with preserved proportions. The accompanying briefs in model photos are outside the bra dossier scope.',
    '- The existing experimental gate reports FAIL for its A3 constraint and missing fashion-illustration category. Those constraints predate this dossier and conflict with this task’s A4 six-page visual reference and supplied views; the result is saved separately.',
    '- Full repository suite: 105 passed, 13 failed, 2 skipped. Every failure is in historical AP-01 v005–v008 tests that expect absent legacy output directories (`review_outputs`, `v006_outputs`, `v007_outputs`, `v008_outputs`). The Clarette project does not modify those paths.',
    '',
    'PDF, SVG, source-stream hashes and render dimensions passed automated checks. ZIP CRC was checked after packaging. This review dossier is not a claim of 100% match or production approval.',
    ''
]
(OUT/'VISUAL_QC_REPORT.md').write_text('\n'.join(lines))

bundle=OUT/'ABC_Clarette_AP12768400001_Review_Packet.zip'
with ZipFile(bundle,'w',ZIP_DEFLATED,compresslevel=6) as z:
    bundle_files=([PDF,OUT/'VISUAL_QC_REPORT.md',OUT/'VISUAL_QC_REPORT.json',OUT/'EXPERIMENTAL_GATE_RESULT.json',ROOT/'README.md',
        ROOT/'record_source.py',ROOT/'build_dossier.py',ROOT/'trace_source_embroidery.py',ROOT/'make_delivery.py']
        +sorted(SOURCE.glob('*'))+sorted(ART.glob('*'))+sorted(PROOFS.glob('*'))+sorted(COMPARE.glob('*')))
    for p in bundle_files:
        z.write(p,p.relative_to(ROOT))
with ZipFile(bundle) as z:
    assert z.testzip() is None
(OUT/'PACKAGE_SHA256.txt').write_text(f'{sha(bundle)}  {bundle.name}\n')
print(json.dumps({'pages':len(doc),'svg_vectors':vector_counts,'min_effective_ppi':minppi,'zip_bytes':bundle.stat().st_size},indent=2))
