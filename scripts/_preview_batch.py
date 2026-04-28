"""批量生成预览图"""
from psd_tools import PSDImage
from PIL import Image
from pathlib import Path

psd_dir = Path(r"C:\Users\V8-333\Desktop\鸟羿 修片\抠图_RMBG1.4")

files = [
    '三文鱼Tcao (3).psd',
    '三文鱼Tcao (4).psd',
    '三文鱼刺身2.psd',
    '三文鱼寿司6.psd',
    '三文鱼寿司8.psd',
    '三文鱼海胆一口饭 (2).psd',
    '三文鱼牛油果塔塔11_new.psd',
    '三文鱼芒果Tcao (4).psd',
    '三文鱼芒果土豆泥3.psd',
    '三文鱼芒果饭 (13).psd',
]

for f in files:
    try:
        psd = PSDImage.open(psd_dir / f)
        preview = psd.composite()
        preview.thumbnail((1200, 1200))
        out = psd_dir / f"_preview_{f.replace('.psd','.png')}"
        preview.save(out)
        print(f"OK: {f}")
    except Exception as e:
        print(f"FAIL: {f} -> {e}")
