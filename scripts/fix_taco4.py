"""重新处理三文鱼Tcao (4)，去除黑色木纹底座"""
import time
from pathlib import Path
from rembg import remove, new_session
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
import numpy as np

INPUT_DIR  = Path(r"C:\Users\V8-333\Desktop\鸟羿 修片")
OUTPUT_DIR = Path(r"C:\Users\V8-333\Desktop\鸟羿 修片\抠图_RMBG1.4")

src_name = "三文鱼Tcao (4).JPG"
dst_name = "三文鱼Tcao (4).psd"

session = new_session("bria-rmbg")

t0 = time.time()
print(f"Processing {src_name} ...", flush=True)

img = Image.open(INPUT_DIR / src_name).convert("RGBA")
cutout = remove(img, session=session)
cutout.save(OUTPUT_DIR / "_fixed_三文鱼Tcao (4).png")
print(f"  PNG done ({time.time()-t0:.1f}s)")

# 创建新PSD
w, h = img.size
psd = PSDImage.new("RGB", (w, h), (255, 255, 255))

# 原图层（隐藏）
orig_arr = np.array(img.convert("RGB"))
orig_layer = PixelLayer.frompil(Image.fromarray(orig_arr), psd)
orig_layer.name = "原图"
orig_layer.visible = False
psd.append(orig_layer)

# 抠图层
cutout_rgb = np.array(cutout.convert("RGB"))
cut_layer = PixelLayer.frompil(Image.fromarray(cutout_rgb), psd)
cut_layer.name = "抠图"
psd.append(cut_layer)

psd.save(str(OUTPUT_DIR / "_fixed_三文鱼Tcao (4).psd"))
elapsed = time.time() - t0
size_kb = (OUTPUT_DIR / "_fixed_三文鱼Tcao (4).psd").stat().st_size // 1024
print(f"  PSD done ({elapsed:.1f}s, {size_kb}KB)")
print(f"\n✅ 完成")
