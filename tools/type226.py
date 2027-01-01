"""Optional relettering of the four solidarity lines on LA070a v5.
Use Pillow with RAQM and Noto Serif Bold and Noto Naskh Arabic Bold.
Set LATIN_FONT and ARABIC_FONT to override the font paths.
"""
from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features
import numpy as np

folder = Path.home()/'Pictures/Carteles/8x'
lines = [
    ('Jornada de Solidaridad con Guatemala', (37,103,456,121)),
    ('6 de febrero', (480,104,605,121)),
    ('Day of Solidarity with Guatemala', (37,128,393,150)),
    ('february 6', (480,129,592,150)),
    ('Journée de Solidarité avec le Guatemala', (36,151,466,171)),
    ('6 février', (480,153,569,171)),
    ('يومية التضامن مع غواتيمالا ٦ شباط', (158,178,470,218)),
]


def font(key, name):
    file = os.getenv(key, name+'.ttf')
    try:
        return ImageFont.truetype(file, 340)
    except OSError:
        raise SystemExit(f'Set {key} to the full path of {name}.ttf')


def render():
    if not features.check('raqm'):
        raise SystemExit('Pillow with RAQM is required for joined Arabic text.')
    latin = font('LATIN_FONT','NotoSerif-Bold')
    arabic = font('ARABIC_FONT','NotoNaskhArabic-Bold')
    out = Image.open(folder/'reconstructed-v5/226.tif').convert('RGB')
    if out.size != (5048,8176):
        raise ValueError('Unexpected v5 dimensions')
    # Use a clean section of the same blue paper, preserving the rifle tip.
    paper = out.crop((530*8,180*8,594*8,229*8))
    tile = np.array(paper)
    tile = np.concatenate([tile,tile[:,::-1]],axis=1)
    tile = np.concatenate([tile,tile[::-1]],axis=0)
    for n,(text,bounds) in enumerate(lines):
        x,y,r,b = [8*i for i in bounds]
        region = (x-24,y-16,r+24,b+16)
        sample = out.crop(region)
        mask = sample.convert('L').point(lambda v: 255 if v>126 else 0)
        mask = mask.resize((sample.width//4,sample.height//4),Image.Resampling.BOX)
        mask = mask.filter(ImageFilter.MaxFilter(9)).resize(sample.size).filter(ImageFilter.GaussianBlur(3))
        # Estimate local paper color from pixels outside the original ink.
        rgb = np.asarray(sample,dtype=np.float32)
        valid = ((rgb[:,:,0] < 103) & (rgb[:,:,2] > 95) & (rgb[:,:,1] > 77))
        def blur(a):
            return np.asarray(Image.fromarray(a.astype('uint8')).filter(
                ImageFilter.GaussianBlur(32)),dtype=np.float32)
        weight = blur(valid*255)
        mean = np.median(rgb[valid],axis=0)
        base = (blur(rgb*valid[...,None])*255+mean*40)/(weight[...,None]+40)
        grain = np.tile(tile,(1,5,1))[:sample.height,:sample.width].astype(np.float32)
        fill = np.clip(base+.35*(grain-grain.mean(axis=(0,1))),0,255).astype(np.uint8)
        out.paste(Image.fromarray(fill),region,mask)
        face = arabic if n==6 else latin
        direction = 'rtl' if n==6 else 'ltr'
        l,t,u,v = face.getbbox(text,direction=direction)
        ink = Image.new('L',(u-l+32,v-t+32))
        ImageDraw.Draw(ink).text((16-l,16-t),text,font=face,fill=255,direction=direction,stroke_width=2)
        ink = ink.crop(ink.getbbox()).resize((r-x,b-y),Image.Resampling.LANCZOS)
        ink = ink.filter(ImageFilter.GaussianBlur(1.35))
        out.paste((241,225,198),(x,y,r,b),ink)
    dest = folder/'reconstructed-v6'
    dest.mkdir(exist_ok=True)
    out.save(dest/'226.tif',compression='tiff_adobe_deflate',tiffinfo={
        270:'LA070a print reconstruction. Four lines re-typeset with Noto Serif and Noto Naskh Arabic. Emblem adapted from 154.'})
    print(dest/'226.tif')


if __name__ == '__main__':
    render()
