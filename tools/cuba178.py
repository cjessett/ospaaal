"""Reconstructed print study of CUB013. Never replaces the archival scan."""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

root = Path(__file__).resolve().parents[1]
folder = Path.home() / 'Pictures/Carteles/8x'


def scan(number, digest):
    path = root / f'dist/art/{number}.jpg'
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Scan {number} changed. Check registration before rendering.')
    return Image.open(path).convert('RGB')


def label(canvas, text, box, angle=0):
    # Typeset at supersampled size, retaining the slight tilt of the print.
    font = ImageFont.load_default(size=160)
    # Pillow's bundled Latin subset omits accented characters.
    plain = text.translate(str.maketrans('éà','ea'))
    l,t,r,b = font.getbbox(plain)
    mask = Image.new('L',(r-l+10,b-t+90))
    draw = ImageDraw.Draw(mask)
    draw.text((5-l,85-t),plain,font=font,fill=255)
    for i,ch in enumerate(text):
        if ch in 'éà':
            x = 5-l+font.getlength(plain[:i])+font.getlength(plain[i])/2
            y = 85-t+font.getbbox(plain[i])[1]-10
            sign = 1 if ch == 'é' else -1
            draw.line((x-8*sign,y,x+14*sign,y-24),fill=255,width=11)
    x,y,w,h = box
    mask = mask.crop(mask.getbbox()).resize((w,h),Image.Resampling.LANCZOS)
    if angle:
        mask = mask.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    canvas.paste((63,46,12),(x,y,x+mask.width,y+mask.height),mask)


def render():
    src = scan(178,'10cbe32da658ab8895c5a169507943220763eb87f84c11f84c18aed5c4344a17')
    donor = scan(154,'c6af90191648992dc0e79a7dd1d766bfd2c4a8c7db3520c22359dd967173f0b5')
    base = folder / '178.tif'
    if not base.exists():
        subprocess.run([sys.executable,str(root/'tools/posters.py'),'--ids','178','--scale','8'],check=True)
    out = Image.open(base).convert('RGB')
    if out.size != (3632,5496):
        raise ValueError('Unexpected base dimensions')

    def preserve(box, vertices):
        l,t,r,b = box
        patch = src.crop(box).resize(((r-l)*8,(b-t)*8),Image.Resampling.LANCZOS)
        patch = patch.filter(ImageFilter.UnsharpMask(4,90,4))
        mask = Image.new('L',patch.size)
        ImageDraw.Draw(mask).polygon([((x-l)*8,(y-t)*8) for x,y in vertices],fill=255)
        out.paste(patch,(l*8,t*8),mask.filter(ImageFilter.GaussianBlur(12)))

    preserve((0,506,313,687),[(0,552),(68,515),(92,515),(128,566),(295,637),(303,687),(0,687)])
    preserve((437,598,454,641),[(442,602),(454,602),(454,638),(442,638)])
    # Sample adjacent clean paper, avoiding any AI-generated text fragments.
    for x,y,r,b in [(94,93,363,108),(425,638,454,682)]:
        fill = out.crop((x*8,b*8,r*8,(b+4)*8)) if y<100 else out.crop((418*8,y*8,424*8,b*8))
        out.paste(fill.resize(((r-x)*8,(b-y)*8)),(x*8,y*8))
    label(out,'No to the economic blockade against Cuba!',(798,760,1080,46),-.55)
    label(out,'Non au blocus économique à Cuba!',(1980,774,875,45),-.55)
    ImageDraw.Draw(out).rectangle((1916,780,1946,808),fill=(63,46,12))
    # Sample the red channel to separate cream ink from the blue paper.
    for bounds, target, low, high in [
        ((1846,2717,1998,2912),(3429,5125,3610,5365),146,206),
        ((1850,2915,1994,2939),(3430,5373,3608,5407),169,213),
    ]:
        channel = np.asarray(donor.crop(bounds).getchannel('R'),dtype=float)
        if bounds[1] == 2717:
            # Keep the fine frame continuous across the horizontal blue stripe.
            channel[:,:2] = low
            channel[:,-2:] = low
            channel[2:-3,3] = high
            channel[2:-3,-5] = high
            channel[3,3:-4] = high
            channel[-5,3:-4] = high
        alpha = Image.fromarray(np.clip((channel-low)*255/(high-low),0,255).astype('uint8'))
        w,h = target[2]-target[0],target[3]-target[1]
        out.paste((60,45,10),target,alpha.resize((w,h),Image.Resampling.LANCZOS))
    dest = folder/'reconstructed-v5'
    dest.mkdir(exist_ok=True)
    out.save(dest/'178.tif',compression='tiff_adobe_deflate',tiffinfo={
        270:'Reconstruction. English and French re-typeset. Emblem and wordmark from poster 154. AI-enlarged artwork.'})
    print(dest/'178.tif')


if __name__ == '__main__':
    render()
