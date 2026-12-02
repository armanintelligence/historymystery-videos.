import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, 'pipeline')); sys.path.insert(0, EP)
from lib import *
from PIL import Image, ImageDraw
spec = importlib.util.spec_from_file_location('ep', os.path.join(EP, 'scenes.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

img = Image.new('RGB', (W, H), BG); m.desk_bg(img)
arr = to_arr(img); glow(arr, 1400, 540, 520, (255, 150, 60), 0.25); img = to_img(arr)
m.paste_img(img, m.BOOK_A, 1400, 560, 1.12)
d = ImageDraw.Draw(img, 'RGBA')
F = font('InterDisplay-Black.otf', 150)
d.text((80, 300), 'NOBODY', font=F, fill=WHITE, anchor='ls')
d.text((80, 470), 'CAN READ', font=F, fill=WHITE, anchor='ls')
d.text((80, 640), 'THIS BOOK', font=F, fill=AMBER, anchor='ls')
d.rounded_rectangle([80, 720, 860, 830], radius=20, fill=(0, 0, 0, 185))
d.text((110, 775), 'VOYNICH MANUSCRIPT · 600 YRS', font=font('Inter-Bold.otf', 40), fill=CYAN, anchor='lm')
d.rounded_rectangle([1180, 120, 1640, 230], radius=20, fill=(0, 0, 0, 200), outline=(255, 90, 70), width=7)
d.text((1410, 175), 'UNREAD', font=font('InterDisplay-Black.otf', 90), fill=(255, 90, 70), anchor='mm')
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
