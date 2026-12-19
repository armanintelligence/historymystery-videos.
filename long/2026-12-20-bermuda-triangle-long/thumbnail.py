import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
from lib import *
from PIL import Image, ImageDraw
ep = '/home/claude/historymystery-videos./long/2026-12-20-bermuda-triangle-long'
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

# storm-lit map with the Triangle, shifted right to leave room for the text
cam = Cam(-79.0, 25.4, 52)
img = m.map_img(cam, 0.0, water=(9, 17, 31))
img, pts = m.triangle(img, cam, 0.0, fill_a=110, pulse=False)
d = ImageDraw.Draw(img, 'RGBA')
for lon, lat in ((-70.5, 27.0), (-73.0, 23.5), (-68.5, 21.0)):
    x, y = m.P(cam, (lon, lat))
    m.plane(d, x, y, 2.4, 0.2, col=(230, 232, 240))
m.rain(d, 0.4, 0.5)
for x in range(0, 1100, 10):
    d.rectangle([x, 0, x + 10, H], fill=(0, 0, 0, int(150 * max(0, 1 - x / 1100))))
F = font('InterDisplay-Black.otf', 190)
m.shadow_text(d, (70, 330), '6 PLANES', F, WHITE, 1, 'ls')
m.shadow_text(d, (70, 530), 'GONE', F, m.RED, 1, 'ls')
d.rounded_rectangle([70, 590, 880, 720], radius=20, fill=(0, 0, 0, 190))
d.text((105, 655), 'BERMUDA TRIANGLE', font=font('InterDisplay-Black.otf', 74), fill=AMBER, anchor='lm')
d.text((75, 790), 'IN ONE DAY · 1945', font=font('Inter-Bold.otf', 58), fill=CYAN, anchor='lm')
img = add_logo(img)
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
