import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
ep = '/home/claude/historymystery-videos./long/2026-12-02-lake-nyos-long'
sys.path.insert(0, ep)
from lib import *
from PIL import Image, ImageDraw
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
img = Image.new('RGB', (W, H), BG)
# right: the lake cross-section releasing its CO2 cloud
src = Image.new('RGB', (W, H), BG)
xs = m.xsec(src, gas=0.35)
arr = to_arr(src)
for i in range(9):
    glow(arr, m.CX + (i - 4) * 120, m.SY - 80, 150, (70, 130, 120), 0.45)
src = to_img(arr)
d2 = ImageDraw.Draw(src, 'RGBA')
d2.text((m.CX, m.SY - 150), 'CO₂', font=F_HUGE, fill=(150, 225, 210), anchor='mm')
crop = src.crop((330, 60, 1590, 900)).resize((1080, 720))
img.paste(crop, (840, 230))
d = ImageDraw.Draw(img, 'RGBA')
for x in range(780, 900):
    d.line([x, 0, x, H], fill=(7, 11, 20, int(255 * (1 - (x - 780) / 120))))
d.rectangle([0, 0, 780, H], fill=BG)
big = font('InterDisplay-Black.otf', 150)
d.text((80, 330), 'THE LAKE', font=big, fill=WHITE, anchor='ls')
d.text((80, 500), 'THAT', font=big, fill=WHITE, anchor='ls')
d.text((80, 670), 'EXHALED.', font=big, fill=AMBER, anchor='ls')
d.rounded_rectangle([80, 760, 760, 870], radius=20, fill=(0, 0, 0, 190))
d.text((115, 815), 'LAKE NYOS · 1986', font=font('Inter-Bold.otf', 60), fill=CYAN, anchor='lm')
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
