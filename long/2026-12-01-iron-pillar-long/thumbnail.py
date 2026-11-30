import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
from lib import *
from PIL import Image, ImageDraw
ep = '/home/claude/historymystery-videos./long/2026-12-01-iron-pillar-long'
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img, 'RGBA')
m.sky(d, (6, 9, 18), (40, 52, 84), 960)
m.rain(d, 0.4, 0.9, 0, 960)
d.rectangle([0, 960, W, H], fill=(14, 15, 18))
d.rectangle([1260, 938, 1700, 960], fill=(46, 46, 50))
arr = to_arr(img); glow(arr, 1480, 520, 330, (255, 150, 60), 0.35); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
m.pillar(d, 1480, 938, 640, 82, 62)
F = font('InterDisplay-Black.otf', 150)
d.text((90, 330), '1,600 YEARS', font=F, fill=WHITE, anchor='ls')
d.text((90, 520), 'IN THE RAIN.', font=F, fill=CYAN, anchor='ls')
d.text((90, 710), 'ALMOST NO RUST.', font=font('InterDisplay-Black.otf', 132), fill=AMBER, anchor='ls')
d.rounded_rectangle([90, 790, 860, 910], radius=20, fill=(0, 0, 0, 170))
d.text((120, 850), 'THE IRON PILLAR OF DELHI', font=font('Inter-Bold.otf', 54), fill=WHITE, anchor='lm')
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
