import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
from lib import *
from PIL import Image, ImageDraw
ep = '/home/claude/historymystery-videos./long/2026-12-13-mary-celeste-long'
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

img = m.ghost_ship_scene(2.0, 0.95, cx=1380, wl=900, moon=(1700, 200))
d = ImageDraw.Draw(img, 'RGBA')
F = font('InterDisplay-Black.otf', 170)
m.shadow_text(d, (80, 300), 'NOBODY', F, WHITE, 1, 'ls')
m.shadow_text(d, (80, 480), 'ABOARD', F, AMBER, 1, 'ls')
d.rounded_rectangle([80, 560, 900, 680], radius=20, fill=(0, 0, 0, 180))
d.text((115, 620), 'THE MARY CELESTE · 1872', font=font('Inter-Bold.otf', 54), fill=CYAN, anchor='lm')
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
