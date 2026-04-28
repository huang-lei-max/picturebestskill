"""BriaRMBG 抠图 → PSD 一次性跑完"""
import sys, time
from pathlib import Path
from rembg import remove, new_session
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
import numpy as np

INPUT_DIR  = Path(r"C:\Users\V8-333\Desktop\鸟羿 修片")
OUTPUT_DIR = Path(r"C:\Users\V8-333\Desktop\鸟羿 修片\抠图_RMBG1.4")

files = [
    ("三文鱼Tcao (3).JPG",     "三文鱼Tcao (3).psd"),
    ("三文鱼Tcao (4).JPG",     "三文鱼Tcao (4).psd"),
    ("三文鱼刺身2.JPG",         "三文鱼刺身2.psd"),
    ("三文鱼寿司6.JPG",         "三文鱼寿司6.psd"),
    ("三文鱼寿司8.JPG",         "三文鱼寿司8.psd"),
    ("三文鱼海胆一口饭 (1).JPG","三文鱼海胆一口饭 (2).psd"),
    ("三文鱼牛油果塔塔11.JPG",  "三文鱼牛油果塔塔11_new.psd"),
    ("三文鱼芒果Tcao (4).JPG",  "三文鱼芒果Tcao (4).psd"),
    ("三文鱼芒果土豆泥3.JPG",   "三文鱼芒果土豆泥3.psd"),
    ("三文鱼芒果饭 (13).JPG",   "三文鱼芒果饭 (13).psd"),
]

session = new_session("bria-rmbg")

total = len(files)
for i, (src_name, dst_name) in enumerate(files, 1):
    src = INPUT_DIR / src_name
    out_png = OUTPUT_DIR / (dst_name.rsplit('.', 1)[0] + '.png')
    out_psd = OUTPUT_DIR / dst_name
    t0 = time.time()
    print(f"[{i}/{total}] {src_name} ...", flush=True)

    img = Image.open(src).convert("RGBA")
    cutout = remove(img, session=session)
    cutout.save(out_png)
    print(f"  PNG done ({time.time()-t0:.1f}s)")

    # 用白底+抠图层构建 PSD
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

    psd.save(str(out_psd))
    elapsed = time.time() - t0
    size_kb = out_psd.stat().st_size // 1024
    print(f"  PSD done ({elapsed:.1f}s, {size_kb}KB)")

print(f"\n✅ 全部完成 {total} 张")
