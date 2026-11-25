"""Vectorise visible dark overlay pixels from the slide's front product image.

This is an evidence trace for illustration, not a production embroidery file.
"""
from pathlib import Path
import numpy as np
import contourpy
from PIL import Image

ROOT=Path(__file__).resolve().parent
ART=ROOT/'artwork'
src=np.array(Image.open(ART/'source_front_composite.png').convert('RGBA'))
# Product front: the cups and lace edge, excluding straps and white background.
cut=src[300:535,65:510]
dark=(cut[:,:,:3].mean(axis=2)<85)&(cut[:,:,3]>160)
binary=Image.fromarray((dark*255).astype('uint8')).resize((300,158),Image.Resampling.NEAREST)
mask=np.array(binary)>128
points,offsets=contourpy.contour_generator(z=mask.astype(float),name='serial',fill_type='OuterOffset').filled(.5,1.5)
pieces=[]
for p,o in zip(points,offsets):
    outer=p[o[0]:o[1]]
    area=abs(np.dot(outer[:-1,0],outer[1:,1])-np.dot(outer[:-1,1],outer[1:,0]))*.5
    if area<3:continue
    rings=[]
    for a,b in zip(o[:-1],o[1:]):
        q=p[a:b]
        if len(q)<4:continue
        coords=[]
        for vx,vy in q[::2]:
            # Align source product cup pixels to the editable garment flat.
            xx=70+vx*360/300
            yy=145+vy*185/158
            coords.append(f'{xx:.1f},{yy:.1f}')
        if len(coords)>2:rings.append('M'+' L'.join(coords)+'Z')
    if rings:pieces.append('<path d="'+' '.join(rings)+'"/>')
fragment='<g class="source-embroidery-trace" fill="#211f26" fill-rule="evenodd" stroke="none">'+''.join(pieces)+'</g>'
(ART/'source_embroidery_trace_fragment.xml').write_text(fragment)
(ART/'source_embroidery_trace.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="500" height="350" viewBox="0 0 500 350">'+fragment+'</svg>')
print(f'{len(pieces)} editable source-derived shapes')
