import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
from lib import *
from PIL import Image, ImageDraw
ep = '/home/claude/historymystery-videos./long/2026-12-27-atlantis-long'
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

# the drawn ring city half-drowned in a night storm, on the right, leaving room for the text
img = m.storm_city(2.0, 0.45, cx=1400, cy=640, scale=1.35)
m.bolt(img, 0.06, (0.0,), x_range=(1500, 1700), seed=3, flash=25)
d = ImageDraw.Draw(img, 'RGBA')
for x in range(0, 1150, 10):
    d.rectangle([x, 0, x + 10, H], fill=(0, 0, 0, int(170 * max(0, 1 - x / 1150))))
F = font('InterDisplay-Black.otf', 200)
m.shadow_text(d, (70, 330), 'ATLANTIS', F, WHITE, 1, 'ls')
m.shadow_text(d, (70, 520), 'SANK IN', font('InterDisplay-Black.otf', 150), WHITE, 1, 'ls')
m.shadow_text(d, (70, 690), 'ONE NIGHT?', font('InterDisplay-Black.otf', 150), m.RED, 1, 'ls')
d.rounded_rectangle([70, 760, 900, 880], radius=20, fill=(0, 0, 0, 190))
d.text((105, 820), 'PLATO VS THE SEAFLOOR', font=font('InterDisplay-Black.otf', 62), fill=AMBER, anchor='lm')
img = add_logo(img)
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
