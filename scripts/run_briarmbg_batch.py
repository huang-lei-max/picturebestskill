"""BriaRMBG 批量全量抠图 → PSD"""
import sys, time, glob, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from rembg import remove, new_session
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
import numpy as np

INPUT_DIR  = Path(r"C:\Users\V8-333\Desktop\鸟羿 修片")
OUTPUT_DIR = Path(r"C:\Users\V8-333\Desktop\鸟羿 修片\抠图_BriaRMBG_全量")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 找到所有 JPG
jpg_files = sorted(glob.glob(str(INPUT_DIR / "*.JPG"))) + sorted(glob.glob(str(INPUT_DIR / "*.jpg")))
# 排除源图文件夹里的结果文件夹
jpg_files = [f for f in jpg_files if "抠图" not in f and "结果" not in f]

total = len(jpg_files)
print(f"找到 {total} 张 JPG")

session = new_session("bria-rmbg")

def process_one(src_path):
    src = Path(src_path)
    stem = src.stem  # 不带扩展名的文件名
    out_psd = OUTPUT_DIR / f"{stem}.psd"
    
    t0 = time.time()
    img = Image.open(src).convert("RGBA")
    cutout = remove(img, session=session)
    
    # PSD
    w, h = img.size
    psd = PSDImage.new("RGB", (w, h), (255, 255, 255))
    
    orig_arr = np.array(img.convert("RGB"))
    orig_layer = PixelLayer.frompil(Image.fromarray(orig_arr), psd)
    orig_layer.name = "原图"
    orig_layer.visible = False
    psd.append(orig_layer)
    
    cutout_rgb = np.array(cutout.convert("RGB"))
    cut_layer = PixelLayer.frompil(Image.fromarray(cutout_rgb), psd)
    cut_layer.name = "抠图"
    psd.append(cut_layer)
    
    psd.save(str(out_psd))
    elapsed = time.time() - t0
    size_mb = out_psd.stat().st_size / 1024 / 1024
    return stem, elapsed, size_mb

# 并行处理，一次 2 张（BriaRMBG 吃 GPU 显存，不要太多并发）
with ThreadPoolExecutor(max_workers=2) as pool:
    futures = {pool.submit(process_one, f): Path(f).stem for f in jpg_files}
    done_count = 0
    for fut in as_completed(futures):
        done_count += 1
        stem, elapsed, size_mb = fut.result()
        print(f"[{done_count}/{total}] {stem}  {elapsed:.1f}s  {size_mb:.0f}MB")
    
print(f"\n✅ 全部完成 {total} 张，输出到 {OUTPUT_DIR}")
