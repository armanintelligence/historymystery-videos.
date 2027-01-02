import os, sys, importlib.util
os.environ['HM_FORMAT'] = 'long'
sys.path.insert(0, '/home/claude/historymystery-videos./pipeline')
from lib import *
from PIL import Image, ImageDraw
import numpy as np
ep = '/home/claude/historymystery-videos./long/2027-01-03-bhangarh-long'
spec = importlib.util.spec_from_file_location('ep', ep + '/scenes.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

# the real fort gate and palace (no people), shifted right and darkened toward dusk, leaving room for the text
img = photo(m.P_GATE, 0, 1, zoom=(1.18, 1.18), pan=(0.42, 0.5, 0.42, 0.5), top=0, bottom=H, dim=0.75)
arr = np.asarray(img, np.float32)
tint = np.array([0.78, 0.72, 0.95], np.float32)  # cooler evening light, still a real photo
arr = arr * tint
shade = 1 - (200 / 255) * np.clip(1 - np.arange(W, dtype=np.float32) / 1250, 0, 1)
arr = arr * shade[None, :, None]
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(img, 'RGBA')
m.shadow_text(d, (70, 300), 'BHANGARH', font('InterDisplay-Black.otf', 190), WHITE, 1, 'ls')
m.shadow_text(d, (70, 480), 'NO ENTRY', font('InterDisplay-Black.otf', 150), m.RED, 1, 'ls')
m.shadow_text(d, (70, 640), 'AFTER SUNSET', font('InterDisplay-Black.otf', 130), m.RED, 1, 'ls')
d.rounded_rectangle([70, 720, 820, 840], radius=20, fill=(0, 0, 0, 190))
d.text((105, 780), 'CURSE OR HISTORY?', font=font('InterDisplay-Black.otf', 66), fill=AMBER, anchor='lm')
img = add_logo(img)
img.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=90)
