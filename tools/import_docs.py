#!/usr/bin/env python3
"""Convert research scans (genealogia-bryan) into web images for the Documents page.
   python3 tools/import_docs.py <original.jpg> <slug>   ->  assets/img/docs/<slug>.webp (1600px) + <slug>-thumb.webp (520px)
   Then add an entry in content/documents.json with "image": "assets/img/docs/<slug>.webp"."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
src, slug = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB"); im.thumbnail((1600, 1600), Image.LANCZOS)
out = ROOT / "assets/img/docs"; out.mkdir(parents=True, exist_ok=True)
im.save(out / (slug + ".webp"), quality=80); t = im.copy(); t.thumbnail((520, 520), Image.LANCZOS); t.save(out / (slug + "-thumb.webp"), quality=72)
print("ok", out / (slug + ".webp"))
