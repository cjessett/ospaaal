"""LA070a print study. Protect the four original languages and unframed logo."""
import sys
import subprocess
from pathlib import Path
from hashlib import sha256
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

root = Path(__file__).resolve().parents[1]
folder = Path.home() / 'Pictures/Carteles/8x'


def header():
    path = root/'dist/art/226.jpg'
    if sha256(path.read_bytes()).hexdigest() != '3e9d44639acc123064a3f96653e5985d774daccd6426ec8501d3bf6e59ab1cbe':
        raise ValueError('Scan has changed. Check registration first.')
    src = Image.open(path).convert('RGB')
    top = src.crop((0,0,631,265)).resize((5048,2120),Image.Resampling.LANCZOS)
    top = top.filter(ImageFilter.UnsharpMask(4,48,4))
    # Ink transitions from the scan. Leave the rifle, blue paper, and title alone.
    for box,level,span in [((32,101,610,175),162,75),((153,176,474,221),154,73),
                            ((480,180,524,243),139,86)]:
        region = tuple(x*8 for x in box)
        sample = top.crop(region)
        lum = np.asarray(sample.convert('L').filter(ImageFilter.GaussianBlur(3.8)),np.float32)
        rgb = np.asarray(sample,np.float32)
        a = np.clip(.5+(lum-level)/span,0,1)
        a = (a*a*(3-2*a))[...,None]
        ink = np.array([239,220,188],np.float32)
        blue = np.array([75,102,120],np.float32)
        mix = .77*np.clip((lum-108)/35,0,1)[...,None]
        color = (1-mix)*rgb+mix*((1-a)*blue+a*ink)
        top.paste(Image.fromarray(np.rint(color).astype('uint8')),region)
    # Restore the unframed mark without covering the printer's credit.
    donor = root/'dist/art/154.jpg'
    if sha256(donor.read_bytes()).hexdigest() != 'c6af90191648992dc0e79a7dd1d766bfd2c4a8c7db3520c22359dd967173f0b5':
        raise ValueError('Check emblem registration on 154')
    ref = Image.open(donor).convert('RGB').getchannel('R')
    paper = top.crop((526*8,180*8,568*8,243*8))
    blend = Image.new('L',paper.size)
    ImageDraw.Draw(blend).rectangle((8,8,327,501),fill=255)
    top.paste(paper,(480*8,180*8),blend.filter(ImageFilter.GaussianBlur(4)))
    for bounds,target,low,high in [
        ((1854,2723,1990,2906),(3875,1464,4145,1831),143,208),
        ((1850,2915,1994,2939),(3852,1860,4147,1926),169,213),
    ]:
        channel = np.asarray(ref.crop(bounds),dtype=float)
        alpha = Image.fromarray(np.clip((channel-low)*255/(high-low),0,255).astype('uint8'))
        w,h = target[2]-target[0],target[3]-target[1]
        top.paste((227,215,188),target,alpha.resize((w,h),Image.Resampling.LANCZOS))
    return top


def render():
    base = folder/'226.tif'
    if not base.exists():
        subprocess.run([sys.executable,str(root/'tools/posters.py'),'--ids','226','--scale','8'],check=True)
    out = Image.open(base).convert('RGB')
    if out.size != (5048,8176):
        raise ValueError('Expected an 8x enlargement')
    top = header()
    mask = Image.new('L',top.size)
    ImageDraw.Draw(mask).polygon([(8*x,8*y) for x,y in
        [(0,0),(631,0),(631,193),(535,193),(535,257),(436,257),
         (430,228),(150,228),(150,184),(0,184)]],fill=255)
    out.paste(top,(0,0),mask.filter(ImageFilter.GaussianBlur(18)))
    dest = folder/'reconstructed-v5'
    dest.mkdir(exist_ok=True)
    out.save(dest/'226.tif',compression='tiff_adobe_deflate',tiffinfo={
        270:'LA070a. AI enlargement with scan-derived lettering. Unframed emblem and wordmark adapted from poster 154. Enhanced ink contrast.'})
    print(dest/'226.tif')


if __name__ == '__main__':
    render()
