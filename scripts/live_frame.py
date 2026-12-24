"""A screenshot made small for the live page: python3 scripts/live_frame.py <in.png> <out.jpg>"""
import sys

from PIL import Image

img = Image.open(sys.argv[1]).convert("RGB")
w, h = img.size
side = 1000 if w > h else 480 if h / w > 1.6 else 760   # desktop or landscape, phone, tablet
if w > side:
    img = img.resize((side, round(h * side / w)), Image.LANCZOS)
img.save(sys.argv[2], "JPEG", quality=62, optimize=True)
