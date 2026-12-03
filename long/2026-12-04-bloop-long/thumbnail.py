"""Thumbnail for the Bloop long video (1280x720). Usage: python3 thumbnail.py out.jpg
Objects only: ocean, spectrogram, iceberg, hydrophone. No living beings."""
import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
from lib import *
from PIL import Image, ImageDraw
ep = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ep)
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

img, d = m.new()
m.ocean_section(d, 0.0, surf=150, floor=990)
arr = to_arr(img); glow(arr, 1440, 560, 420, (255, 150, 60), 0.25); img = to_img(arr)
d = ImageDraw.Draw(img, 'RGBA')
m.iceberg(d, 1500, 150, 520, 120, 1.0)
spec_im = m.spectrogram(m.RISE, 700, 450, 1.0, seed=5, width=0.07)
img.paste(spec_im, (1160, 340))
d = ImageDraw.Draw(img, 'RGBA')
d.rectangle([1160, 340, 1860, 790], outline=(230, 230, 235), width=4)
F = font('InterDisplay-Black.otf', 150)
d.text((80, 360), 'WHAT MADE', font=F, fill=WHITE, anchor='ls')
d.text((80, 540), 'THIS SOUND?', font=F, fill=AMBER, anchor='ls')
d.rounded_rectangle([80, 640, 860, 770], radius=22, fill=(0, 0, 0, 180))
d.text((120, 705), 'THE BLOOP · 1997', font=font('Inter-Bold.otf', 64), fill=CYAN, anchor='lm')
d.rounded_rectangle([1120, 860, 1800, 960], radius=20, fill=(0, 0, 0, 180))
d.text((1460, 910), 'HEARD 5,000+ km AWAY', font=font('Inter-Bold.otf', 52), fill=WHITE, anchor='mm')
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
