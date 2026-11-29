import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
from lib import *
from PIL import Image, ImageDraw
ep = '/home/claude/historymystery-videos./long/2026-11-30-year-without-summer-long'
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
# eruption on the right, snowy field strip below the text on the left
m.top_label = lambda *a, **k: None
erupt = m.c07(3.9)
img = Image.new('RGB', (W, H), BG)
img.paste(erupt.crop((610, 0, 1410, 1080)), (1120, 0))
d = ImageDraw.Draw(img, 'RGBA')
for x in range(1120, 1260):
    d.line([x, 0, x, H], fill=(7, 11, 20, int(255 * (1 - (x - 1120) / 140))))
m.snow(d, 3.0, 0.9, ymax=H, x0=0, x1=1120)
F = font('InterDisplay-Black.otf', 150)
d.text((90, 300), '1816:', font=F, fill=WHITE, anchor='ls')
d.text((90, 480), 'SUMMER', font=F, fill=(110, 210, 255), anchor='ls')
d.text((90, 660), 'NEVER CAME', font=F, fill=AMBER, anchor='ls')
d.rounded_rectangle([90, 760, 900, 880], radius=20, fill=(0, 0, 0, 170))
d.text((120, 820), 'THE VOLCANO BEHIND IT', font=font('Inter-Bold.otf', 56), fill=WHITE, anchor='lm')
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
