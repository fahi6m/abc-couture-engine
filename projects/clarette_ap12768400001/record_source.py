"""Record the one-slide source and its exact PDF image streams."""
import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image

ROOT=Path(__file__).resolve().parent
SRC=ROOT/'source'
PDF=SRC/'canva_reference.pdf'
doc=fitz.open(PDF)
assert len(doc)==1
page=doc[0]
objects=[]
names={28:'model front',29:'model full look',30:'model side',32:'product front',34:'product back'}
for xref in (28,29,30,32,34):
    info=doc.extract_image(xref)
    raw=doc.xref_stream_raw(xref)
    raw_path=SRC/f'pdf_xref_{xref}_original_stream.bin'
    raw_path.write_bytes(raw)
    rects=page.get_image_rects(xref)
    item={
        'slide_number':1,'garment':'Clarette Plunge Underwired Bra',
        'product_code':'AP12768400001','image_role':names[xref],
        'pdf_object_xref':xref,'native_dimensions_px':[info['width'],info['height']],
        'original_stream_path':raw_path.name,
        'original_stream_sha256':hashlib.sha256(raw).hexdigest(),
        'original_stream_bytes':len(raw),
        'slide_placement_pt':[[round(v,3) for v in r] for r in rects],
        'extracted_image_path':f'image-001-{(0,1,2,3,5)[(28,29,30,32,34).index(xref)]:03d}.'+('jpg' if xref<32 else 'png'),
    }
    ex=SRC/item['extracted_image_path']
    item['extracted_image_sha256']=hashlib.sha256(ex.read_bytes()).hexdigest()
    if xref in (32,34):
        mx=xref-1
        mraw=doc.xref_stream_raw(mx)
        mp=SRC/f'pdf_xref_{mx}_original_smask_stream.bin'
        mp.write_bytes(mraw)
        item['soft_mask']={'pdf_object_xref':mx,'original_stream_path':mp.name,
            'original_stream_sha256':hashlib.sha256(mraw).hexdigest(),
            'extracted_mask_path':f'image-001-{4 if xref==32 else 6:03d}.png'}
    objects.append(item)
text='\n'.join(line.rstrip() for line in page.get_text('text').splitlines())+'\n'
(SRC/'slide_text.txt').write_text(text)
manifest={'slide_count':1,'source_pdf':'canva_reference.pdf',
    'source_pdf_sha256':hashlib.sha256(PDF.read_bytes()).hexdigest(),
    'source_pdf_bytes':PDF.stat().st_size,
    'slide_size_pt':[round(page.rect.width,3),round(page.rect.height,3)],
    'slide_text_path':'slide_text.txt',
    'slide_text_sha256':hashlib.sha256((SRC/'slide_text.txt').read_bytes()).hexdigest(),
    'garments':[{'name':'Clarette Plunge Underwired Bra','code':'AP12768400001',
        'listing_price':'AED 765','slide_number':1,'image_xrefs':[28,29,30,32,34]}],
    'images':objects,
    'extraction_note':'Original source PDF bytes and each PDF image or soft-mask stream are preserved. JPEGs were extracted encoded; the extracted PNGs are decoded image representations, with original compressed streams separately preserved.'}
(SRC/'source_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(SRC/'source_manifest.json')
