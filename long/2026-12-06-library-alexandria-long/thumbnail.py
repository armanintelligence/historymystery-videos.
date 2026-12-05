import os, sys, math, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
from lib import *
from PIL import Image, ImageDraw
ep = '/home/claude/historymystery-videos./long/2026-12-06-library-alexandria-long'
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img, 'RGBA')
m.sky(d, (4, 6, 13), (20, 26, 52), H)
draw_stars(d, 1.0, 0.7, ymax=500)
d.rectangle([0, 900, W, H], fill=(5, 7, 12))
m.temple(d, 1420, 900, 760, 330, cols=9)
arr = to_arr(img)
glow(arr, 1420, 880, 520, (255, 110, 40), 1.0)
glow(arr, 1420, 820, 260, (255, 170, 80), 0.6)
img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
for i, x in enumerate(range(1020, 1840, 46)):
    m.flame(d, x, 902, 120 + 90 * abs(math.sin(i * 1.3)), 0.4, i)
F = font('InterDisplay-Black.otf', 150)
d.text((90, 300), "IT WASN'T", font=F, fill=WHITE, anchor='ls')
d.text((90, 470), 'ONE FIRE.', font=F, fill=AMBER, anchor='ls')
d.rounded_rectangle([90, 560, 980, 680], radius=20, fill=(0, 0, 0, 180))
d.text((125, 620), 'THE LIBRARY OF ALEXANDRIA', font=font('Inter-Bold.otf', 54), fill=CYAN, anchor='lm')
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
