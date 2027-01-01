"""Local Carteles poster enlargements. Never write into the gallery."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
MODEL = Path.home()/'.cache/carteles/RealESRGAN_x4plus_anime_6B.pth'


def engine(cpu):
    import numpy as np
    import torch
    from spandrel import ModelLoader
    device = 'cpu'
    if not cpu:
        if torch.backends.mps.is_available():
            device = 'mps'
        elif torch.cuda.is_available():
            device = 'cuda'
    print('Loading 4x illustration model on', device, flush=True)
    net = ModelLoader().load_from_file(str(MODEL))
    net.eval()
    net.to(device)
    assert net.scale == 4

    @torch.inference_mode()
    def infer(tile):
        x = torch.from_numpy(np.array(tile)).permute(2,0,1).float().div_(255)
        y = net(x.unsqueeze(0).to(device))[0].cpu().clamp(0,1)
        return Image.fromarray(y.mul(255).round().byte().permute(1,2,0).numpy())
    return infer


def enlarge(image, infer, step, scale):
    w, h = image.size
    out = Image.new('RGB', (4*w, 4*h))
    # Discard tile edges so neighboring context contributes across joins.
    for y in range(0, h, step):
        for x in range(0, w, step):
            l, t = max(0,x-32), max(0,y-32)
            r, b = min(x+step,w), min(y+step,h)
            tile = infer(image.crop((l,t,min(w,r+32),min(h,b+32))))
            core = tile.crop((4*(x-l),4*(y-t),4*(r-l),4*(b-t)))
            out.paste(core,(4*x,4*y))
    return out.resize((scale*w,scale*h), Image.Resampling.LANCZOS)


def restore_africa(patch, left, top, scale):
    """Sharpen the two pale-ink inscriptions on AF001 only."""
    import numpy as np
    for x,y,r,b,level in [(322,677,373,691,146),(373,683,406,692,134)]:
        box = ((x-left)*scale,(y-top)*scale,(r-left)*scale,(b-top)*scale)
        crop = patch.crop(box)
        rgb = np.asarray(crop,dtype=float)
        lum = np.asarray(crop.convert('L'),dtype=float)
        if x == 373:
            # Local minima between characters, measured in source pixels.
            cols = (np.arange(crop.width)+.5)/scale
            gaps = [7,11.5,15.125,19.5,23.5,28.125]
            level = level + sum(38*np.exp(-((cols-g)/.4)**2) for g in gaps)
        # Compress the transition around the ink contour without moving it.
        alpha = np.clip(.5+(lum-level)/39,0,1)
        alpha = (alpha*alpha*(3-2*alpha))[...,None]
        red = np.clip((rgb[:,:,0]-rgb[:,:,2]+10)/80,0,1)[...,None]
        bg = np.array([75,74,88])+red*[86,23,0]
        ink = np.array([231,210,163])
        mid = (bg+ink)*.5
        adjust = level - mid @ [.299,.587,.114]
        enhanced = .2*rgb+.8*(bg*(1-alpha)+ink*alpha+2*np.minimum(alpha,1-alpha)*adjust[...,None])
        weight = np.clip((lum-82)/35,0,1)[...,None]
        out = Image.fromarray(np.rint(rgb*(1-weight)+enhanced*weight).astype('uint8'))
        before = lum >= level
        after = np.asarray(out.convert('L')) >= level
        if not np.array_equal(before,after):
            raise ValueError('Ink contour changed. Keeping previous files intact.')
        patch.paste(out,box)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--ids', nargs='+', type=int)
    group.add_argument('--batch', action='store_true')
    p.add_argument('--scale', type=int, choices=(6,8), default=8)
    p.add_argument('--tile', type=int, choices=(64,128,256,512), default=256)
    p.add_argument('--cpu', action='store_true')
    p.add_argument('--list', action='store_true')
    p.add_argument('--protect', nargs=4, type=int, metavar=('LEFT','TOP','RIGHT','BOTTOM'),
                   help='Preserve original scan in this rectangle (source pixels, single ID)')
    p.add_argument('--lettering', action='store_true', help='AF001 only: enhance original lettering at 8x')
    args = p.parse_args()
    if args.lettering:
        if args.ids != [1] or args.scale != 8 or args.protect:
            p.error('Use --ids 1 --scale 8 --lettering without --protect')
        args.protect = [319,644,407,694]
    if args.protect and len(args.ids or []) != 1:
        p.error('--protect requires one --ids value')
    catalog = json.loads((ROOT/'dist/catalog.json').read_text())
    ids = list(dict.fromkeys(args.ids or [r['id'] for r in catalog
               if r['id'] <= 342 and max(r['width'],r['height']) < 1000]))
    if set(ids)-{r['id'] for r in catalog}:
        p.error('Unknown poster ID')
    folder = Path.home()/'Pictures/Carteles'/f'{args.scale}x'
    original_folder = folder
    if args.protect:
        folder = folder / ('protected-' + '-'.join(map(str,args.protect)))
    if args.lettering:
        folder = original_folder/'lettering-v3'
    print(len(ids), 'posters selected. Output:', folder)
    infer = None
    for n, i in enumerate(ids,1):
        dest = folder/f'{i}.tif'
        if dest.exists():
            continue
        with Image.open(ROOT/f'dist/art/{i}.jpg') as src:
            print(f'[{n}/{len(ids)}] {i} → {src.width*args.scale} × {src.height*args.scale}',flush=True)
            if args.list:
                continue
            folder.mkdir(parents=True,exist_ok=True)
            base = original_folder / dest.name
            scale = args.scale
            if args.protect:
                l,t,r,b = args.protect
                if not (0 <= l < r <= src.width and 0 <= t < b <= src.height):
                    p.error('Protected area outside scan')
            if args.protect and base.exists():
                with Image.open(base) as cached:
                    if cached.size != (src.width*scale,src.height*scale):
                        p.error('Existing AI output dimensions do not match')
                    result = cached.convert('RGB')
            else:
                if infer is None:
                    infer = engine(args.cpu)
                result = enlarge(src.convert('RGB'), infer, args.tile, scale)
            if args.protect:
                # Blend outside the requested rectangle. No AI pixels inside.
                left,top = max(0,l-12),max(0,t-12)
                box = (left,top,min(src.width,r+12),min(src.height,b+12))
                patch = src.crop(box).convert('RGB')
                patch = patch.resize((patch.width*scale,patch.height*scale),Image.Resampling.LANCZOS)
                patch = patch.filter(ImageFilter.UnsharpMask(radius=scale*.65,percent=75,threshold=3))
                if args.lettering:
                    if src.size != (457,723):
                        p.error('Unexpected AF001 scan dimensions')
                    restore_africa(patch,left,top,scale)
                mask = Image.new('L',patch.size)
                rect = tuple((v-offset)*scale for v,offset in zip(args.protect,(left,top,left,top)))
                ImageDraw.Draw(mask).rectangle((rect[0]-5*scale,rect[1]-5*scale,
                                                rect[2]+5*scale,rect[3]+5*scale),fill=255)
                mask = mask.filter(ImageFilter.GaussianBlur(2*scale))
                ImageDraw.Draw(mask).rectangle(rect,fill=255)
                result.paste(patch,(left*scale,top*scale),mask)
            tmp = dest.with_suffix('.partial')
            profile = src.info.get('icc_profile') if src.mode == 'RGB' else None
            result.save(tmp,format='TIFF',compression='tiff_adobe_deflate',
                        **({'icc_profile':profile} if profile else {}))
            tmp.replace(dest)
            del result


if __name__ == '__main__':
    main()
