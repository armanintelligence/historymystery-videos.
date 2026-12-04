"""Thumbnail 1280x720: a night ring of plain T-pillars and one big line of text. No faces or figures."""
import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
EPD = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(EPD))
sys.path.insert(0, os.path.join(REPO, 'pipeline'))
from lib import *
from PIL import Image, ImageDraw

spec = importlib.util.spec_from_file_location('ep', os.path.join(EPD, 'scenes.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

img, d = m.night(1.0, 0.28)
d.rectangle([0, 0, W, H], fill=(0, 0, 0, 0))
m.enclosure(d, 1400, 880, 440, 150, n=7, ph=0.25, hk=1.55)
d.rectangle([0, 0, W, 120], fill=(0, 0, 0, 0))
F = font('InterDisplay-Black.otf', 150)
d.text((90, 290), '6,000 YEARS', font=F, fill=WHITE, anchor='ls')
d.text((90, 450), 'BEFORE', font=F, fill=WHITE, anchor='ls')
d.text((90, 610), 'STONEHENGE', font=F, fill=AMBER, anchor='ls')
d.rounded_rectangle([90, 900, 760, 1010], radius=20, fill=(0, 0, 0, 180))
d.text((120, 955), 'GÖBEKLI TEPE', font=font('Inter-Bold.otf', 62), fill=CYAN, anchor='lm')
out = os.path.join(REPO, 'videos', '2026-12-05-gobekli-tepe-long.jpg')
img.resize((1280, 720), Image.LANCZOS).save(out, quality=90)
print(out, os.path.getsize(out))
