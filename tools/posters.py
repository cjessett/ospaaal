"""Local Carteles poster enlargements. Never write into the gallery."""
import argparse
import json
from pathlib import Path
from PIL import Image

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


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--ids', nargs='+', type=int)
    group.add_argument('--batch', action='store_true')
    p.add_argument('--scale', type=int, choices=(6,8), default=8)
    p.add_argument('--tile', type=int, choices=(64,128,256,512), default=256)
    p.add_argument('--cpu', action='store_true')
    p.add_argument('--list', action='store_true')
    args = p.parse_args()
    catalog = json.loads((ROOT/'dist/catalog.json').read_text())
    ids = list(dict.fromkeys(args.ids or [r['id'] for r in catalog
               if r['id'] <= 342 and max(r['width'],r['height']) < 1000]))
    if set(ids)-{r['id'] for r in catalog}:
        p.error('Unknown poster ID')
    folder = Path.home()/'Pictures/Carteles'/f'{args.scale}x'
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
            if infer is None:
                folder.mkdir(parents=True,exist_ok=True)
                infer = engine(args.cpu)
            result = enlarge(src.convert('RGB'), infer, args.tile, args.scale)
            tmp = dest.with_suffix('.partial')
            profile = src.info.get('icc_profile') if src.mode == 'RGB' else None
            result.save(tmp,format='TIFF',compression='tiff_adobe_deflate',
                        **({'icc_profile':profile} if profile else {}))
            tmp.replace(dest)
            del result


if __name__ == '__main__':
    main()
