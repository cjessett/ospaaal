# Local poster enlargements

Use Python 3.11 and a recent macOS release. From the repository root run

```bash
brew install python@3.11
bash tools/posters --ids 1 --scale 8
bash tools/posters --ids 2 3 4 --scale 6
bash tools/posters --batch --scale 8
```

The first run downloads Python packages and the [Real-ESRGAN illustration checkpoint](https://github.com/xinntao/Real-ESRGAN) into ~/.cache/carteles. Processing is local. Apple Silicon uses MPS when available. Add --cpu to force CPU or --tile 128 to reduce memory. Use a native ARM Python on Apple Silicon.

Batch mode selects IDs 1–342 under 1,000 pixels on the long side. Use --list with --batch to preview the queue. Explicit IDs work across the gallery. Existing files are skipped. Move a finished TIFF elsewhere to regenerate it.

Outputs go in ~/Pictures/Carteles/6x or ~/Pictures/Carteles/8x. Allow about 25 GB free for a full 8x run. Originals stay untouched. No uploads or gallery updates.

Each TIFF uses one 4× RealESRGAN_x4plus_anime_6B pass followed by Lanczos resizing. The extra pixels do not recover missing detail. Check small type and screen patterns at print size. Set the physical size in the print dialog with proportions locked. The files have no fixed print size.
