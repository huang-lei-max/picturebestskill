#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""BiRefNet batch background removal using local ONNX model.



Model: ZhengPeng7/BiRefNet (birefnet-general, 927MB)

Requirements: pip install onnxruntime pillow numpy

Usage:

    python remove_bg_birefnet.py --input ./photos --output ./photos_output

    python remove_bg_birefnet.py --input ./photos --output ./photos_output --model /path/to/model.onnx

    python remove_bg_birefnet.py --input ./single.jpg --output ./result.png

"""

import sys

import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")



import os

import argparse

import time

import numpy as np

from PIL import Image

import onnxruntime as ort



DEFAULT_MODEL_DIR = os.path.join(os.path.expanduser("~"), ".u2net")

DEFAULT_MODEL_NAME = "birefnet-general.onnx"

HF_REPO = "ZhengPeng7/BiRefNet"

HF_FILE = "birefnet-general.onnx"

MODEL_URL = f"https://huggingface.co/{HF_REPO}/resolve/main/{HF_FILE}"



SUFFIX = "_birefnet"

# Supported image extensions
IMG_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp")





def ensure_model(model_path: str) -> str:

    """Ensure BiRefNet ONNX model exists, download if missing."""

    if os.path.isfile(model_path):

        return model_path



    print(f"[INFO] BiRefNet model not found: {model_path}")

    print(f"[INFO] Downloading from HuggingFace ({HF_REPO}) ...")

    os.makedirs(os.path.dirname(model_path), exist_ok=True)



    try:

        import urllib.request

        # Try direct HF download first

        urllib.request.urlretrieve(MODEL_URL, model_path)

        size_mb = os.path.getsize(model_path) / 1024 / 1024

        print(f"[INFO] Downloaded: {model_path} ({size_mb:.0f} MB)")

        return model_path

    except Exception as e:

        # Clean up partial download

        if os.path.isfile(model_path):

            os.remove(model_path)

        print(f"[ERROR] Direct download failed: {e}")

        print(f"[INFO] Trying huggingface_hub ...")



    try:

        from huggingface_hub import hf_hub_download

        downloaded = hf_hub_download(repo_id=HF_REPO, filename=HF_FILE, local_dir=DEFAULT_MODEL_DIR)

        # hf_hub_download may save to a subfolder, copy to expected path

        if downloaded != model_path and os.path.isfile(downloaded):

            import shutil

            shutil.copy2(downloaded, model_path)

        size_mb = os.path.getsize(model_path) / 1024 / 1024

        print(f"[INFO] Downloaded: {model_path} ({size_mb:.0f} MB)")

        return model_path

    except ImportError:

        print("[ERROR] huggingface_hub not installed. Run: pip install huggingface_hub")

        sys.exit(1)

    except Exception as e:

        print(f"[ERROR] Download failed: {e}")

        sys.exit(1)



def preprocess(img: Image.Image, target_size: int = 1024):

    """Pad to square, resize, normalize to BCHW float32."""

    w, h = img.size

    size = max(w, h)

    padded = Image.new("RGB", (size, size), (255, 255, 255))

    px, py = (size - w) // 2, (size - h) // 2

    padded.paste(img, (px, py))

    padded = padded.resize((target_size, target_size), Image.LANCZOS)

    arr = np.array(padded).astype(np.float32) / 255.0

    arr = arr.transpose(2, 0, 1)[None, :, :, :]  # HWC -> BCHW

    return arr, size, px, py





def postprocess(mask: np.ndarray, size: int, px: int, py: int, ow: int, oh: int) -> Image.Image:

    """Resize mask back to original dimensions."""

    m = mask[0, 0]

    mask_img = Image.fromarray((m * 255).astype(np.uint8), mode="L")

    mask_img = mask_img.resize((size, size), Image.LANCZOS)

    cropped = mask_img.crop((px, py, px + ow, py + oh))

    return cropped.resize((ow, oh), Image.LANCZOS)





def remove_bg(session, input_name, image_path: str, output_path: str):

    """Remove background from a single image, save as transparent PNG."""

    img = Image.open(image_path).convert("RGB")

    ow, oh = img.size

    inp, size, px, py = preprocess(img)

    mask = session.run(None, {input_name: inp})[0]

    alpha = postprocess(mask, size, px, py, ow, oh)

    rgba = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))

    rgba.paste(img, (0, 0))

    rgba.putalpha(alpha)

    rgba.save(output_path, "PNG")





def main():

    parser = argparse.ArgumentParser(description="BiRefNet batch background removal")

    parser.add_argument("--input", "-i", required=True, help="Input image file or directory")

    parser.add_argument("--output", "-o", required=True, help="Output PNG file (single) or directory (batch)")

    parser.add_argument("--model", "-m", default=None, help=f"Path to birefnet-general.onnx (default: ~/.u2net/{DEFAULT_MODEL_NAME})")

    parser.add_argument("--suffix", "-s", default=SUFFIX, help=f"Output filename suffix (default: {SUFFIX})")

    parser.add_argument("--no-suffix", action="store_true", help="Do not add suffix to output filenames")

    args = parser.parse_args()



    model_path = args.model or os.path.join(DEFAULT_MODEL_DIR, DEFAULT_MODEL_NAME)

    if not os.path.isfile(model_path):

        print(f"[ERROR] Model not found: {model_path}")

        print(f"  Download: https://huggingface.co/ZhengPeng7/BiRefNet")

        sys.exit(1)



    print(f"Loading model: {model_path}")

    session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])

    input_name = session.get_inputs()[0].name



    is_single = os.path.isfile(args.input)

    is_dir = os.path.isdir(args.input)



    if not is_single and not is_dir:

        print(f"[ERROR] Input not found: {args.input}")

        sys.exit(1)



    os.makedirs(args.output if is_dir else os.path.dirname(os.path.abspath(args.output)), exist_ok=True)



    if is_single:

        # Single image mode

        out = args.output

        if not out.lower().endswith(".png"):

            out = os.path.splitext(out)[0] + ".png"

        t0 = time.time()

        remove_bg(session, input_name, args.input, out)

        print(f"Done: {args.input} -> {out} ({time.time()-t0:.1f}s)")

        return



    # Batch mode

    files = sorted(f for f in os.listdir(args.input) if f.lower().endswith(IMG_EXTS))

    if not files:

        print(f"[WARN] No images found in {args.input}")

        return



    total = len(files)

    print(f"Found {total} images in {args.input}")

    t0 = time.time()

    ok, fail = 0, []

    for i, fname in enumerate(files, 1):

        inp = os.path.join(args.input, fname)

        base = os.path.splitext(fname)[0]

        tag = "" if args.no_suffix else args.suffix

        out = os.path.join(args.output, base + tag + ".png")

        try:

            remove_bg(session, input_name, inp, out)

            print(f"[{i}/{total}] OK {fname}")

            ok += 1

        except Exception as e:

            print(f"[{i}/{total}] FAIL {fname}: {e}")

            fail.append((fname, str(e)))



    elapsed = time.time() - t0

    print(f"\n========== Done ==========")

    print(f"Success: {ok}/{total}")

    print(f"Time: {elapsed:.1f}s")

    print(f"Avg: {elapsed/max(total,1):.1f}s/img")

    print(f"Output: {os.path.abspath(args.output)}")

    if fail:

        print(f"Failed: {fail}")





if __name__ == "__main__":

    main()