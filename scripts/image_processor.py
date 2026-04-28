#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PictureBestSkill - 终极图片处理工具
集成：rembg (AI抠图) + Pillow (裁切/滤镜/水印) + PyMatting (边缘精细化)

功能：
1. 抠图 (remove-bg) - 多种 AI 模型，支持边缘精细化
2. 裁切 (crop) - 手动裁切、智能裁切、中心裁切
3. 缩放 (resize) - 按尺寸、按比例、保持比例
4. 滤镜 (filter) - 模糊、锐化、对比度、亮度、灰度、复古
5. 水印 (watermark) - 文字水印、图片水印
6. 格式转换 (convert) - 支持常见格式互转
7. 批量处理 (batch) - 批量应用以上所有操作
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Optional, Tuple, List
import json

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

try:
    import rembg
    HAS_REMBG = True
except ImportError:
    HAS_REMBG = False

try:
    from pymatting import estimate_alpha_cf, stack_images
    import numpy as np
    HAS_PYMATTING = True
except ImportError:
    HAS_PYMATTING = False


def check_dependencies():
    """检查依赖库是否安装"""
    deps = {
        "Pillow": HAS_PILLOW,
        "rembg": HAS_REMBG,
        "PyMatting": HAS_PYMATTING
    }
    return deps


def install_dependencies():
    """输出安装命令"""
    print("需要安装以下依赖：")
    print("  pip install Pillow rembg pymatting onnxruntime")
    print("\n可选：GPU 加速")
    print("  pip install onnxruntime-gpu")


# ==================== 抠图功能 ====================

REMBG_MODELS = {
    "u2net": "通用模型，适合大多数场景",
    "u2netp": "轻量版，速度快，适合简单背景",
    "u2net_human_seg": "人像分割专用",
    "u2net_cloth_seg": "服装分割专用",
    "isnet-general-use": "高精度通用模型",
    "isnet-animal": "动物分割专用",
    "sam": "Segment Anything Model，最高精度"
}


def remove_background(
    input_path: str,
    output_path: str,
    model: str = "u2net",
    refine_edges: bool = False,
    alpha_matting: bool = False,
    alpha_matting_foreground_threshold: int = 240,
    alpha_matting_background_threshold: int = 10,
    alpha_matting_erode_size: int = 10
) -> dict:
    """
    AI 抠图 - 移除背景
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        model: 模型名称 (u2net, u2netp, u2net_human_seg, isnet-general-use, sam)
        refine_edges: 是否使用 PyMatting 精细化边缘
        alpha_matting: 是否启用 alpha matting 后处理
        alpha_matting_foreground_threshold: 前景阈值
        alpha_matting_background_threshold: 背景阈值
        alpha_matting_erode_size: 腐蚀尺寸
    """
    if not HAS_REMBG:
        return {"status": "error", "message": "rembg 未安装，请运行: pip install rembg onnxruntime"}
    
    if model not in REMBG_MODELS and not model.startswith("sam"):
        return {"status": "error", "message": f"未知模型: {model}。可用模型: {list(REMBG_MODELS.keys())}"}
    
    try:
        with open(input_path, "rb") as f:
            input_data = f.read()
        
        # rembg 2.0+ 抠图（使用 session 参数）
        session = rembg.new_session(model)
        output_data = rembg.remove(
            input_data,
            session=session,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
            alpha_matting_background_threshold=alpha_matting_background_threshold,
            alpha_matting_erode_structure_size=alpha_matting_erode_size
        )
        
        # 保存结果
        with open(output_path, "wb") as f:
            f.write(output_data)
        
        # 可选：PyMatting 边缘精细化
        if refine_edges and HAS_PYMATTING:
            img = Image.open(output_path).convert("RGBA")
            img_array = np.array(img)
            
            # 提取 alpha 通道进行精细化
            alpha = estimate_alpha_cf(
                img_array[:, :, :3],
                img_array[:, :, 3] / 255.0
            )
            
            img_array[:, :, 3] = (alpha * 255).astype(np.uint8)
            refined = Image.fromarray(img_array)
            refined.save(output_path)
        
        return {
            "status": "ok",
            "input": input_path,
            "output": output_path,
            "model": model,
            "refine_edges": refine_edges
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ==================== 裁切功能 ====================

def crop_image(
    input_path: str,
    output_path: str,
    box: Optional[Tuple[int, int, int, int]] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    center_crop: bool = False,
    smart_crop: bool = False
) -> dict:
    """
    裁切图片
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        box: 裁切框 (left, top, right, bottom)
        width: 裁切宽度（与 height 配合使用）
        height: 裁切高度
        center_crop: 是否中心裁切
        smart_crop: 智能裁切（保留主体内容）
    """
    if not HAS_PILLOW:
        return {"status": "error", "message": "Pillow 未安装，请运行: pip install Pillow"}
    
    try:
        img = Image.open(input_path)
        
        if box:
            # 手动指定裁切框
            result = img.crop(box)
        elif center_crop and width and height:
            # 中心裁切
            w, h = img.size
            left = (w - width) // 2
            top = (h - height) // 2
            right = left + width
            bottom = top + height
            result = img.crop((left, top, right, bottom))
        elif smart_crop:
            # 智能裁切 - 基于内容检测（简化版：移除纯色边框）
            # 转换为 RGB 模式
            if img.mode != "RGB":
                rgb_img = img.convert("RGB")
            else:
                rgb_img = img
            
            import numpy as np
            arr = np.array(rgb_img)
            
            # 检测非空白区域
            # 找到非背景色的边界
            bg_color = arr[0, 0]  # 假设左上角是背景色
            mask = np.any(arr != bg_color, axis=2)
            
            rows = np.any(mask, axis=1)
            cols = np.any(mask, axis=0)
            
            if rows.any() and cols.any():
                rmin, rmax = np.where(rows)[0][[0, -1]]
                cmin, cmax = np.where(cols)[0][[0, -1]]
                result = img.crop((cmin, rmin, cmax + 1, rmax + 1))
            else:
                result = img
        else:
            return {"status": "error", "message": "请指定裁切参数：box 或 width+height+center_crop"}
        
        result.save(output_path)
        
        return {
            "status": "ok",
            "input": input_path,
            "output": output_path,
            "original_size": img.size,
            "new_size": result.size
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ==================== 缩放功能 ====================

def resize_image(
    input_path: str,
    output_path: str,
    width: Optional[int] = None,
    height: Optional[int] = None,
    scale: Optional[float] = None,
    keep_aspect_ratio: bool = True,
    resample: str = "lanczos"
) -> dict:
    """
    缩放图片
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        width: 目标宽度
        height: 目标高度
        scale: 缩放比例 (0.5 = 缩小一半, 2.0 = 放大两倍)
        keep_aspect_ratio: 是否保持宽高比
        resample: 重采样方法 (nearest, bilinear, bicubic, lanczos)
    """
    if not HAS_PILLOW:
        return {"status": "error", "message": "Pillow 未安装，请运行: pip install Pillow"}
    
    try:
        img = Image.open(input_path)
        orig_w, orig_h = img.size
        
        resample_methods = {
            "nearest": Image.Resampling.NEAREST,
            "bilinear": Image.Resampling.BILINEAR,
            "bicubic": Image.Resampling.BICUBIC,
            "lanczos": Image.Resampling.LANCZOS
        }
        resample_method = resample_methods.get(resample, Image.Resampling.LANCZOS)
        
        if scale:
            # 按比例缩放
            new_w = int(orig_w * scale)
            new_h = int(orig_h * scale)
        elif width and height:
            if keep_aspect_ratio:
                # 保持比例，计算合适的尺寸
                ratio_w = width / orig_w
                ratio_h = height / orig_h
                ratio = min(ratio_w, ratio_h)
                new_w = int(orig_w * ratio)
                new_h = int(orig_h * ratio)
            else:
                new_w, new_h = width, height
        elif width:
            # 只指定宽度
            if keep_aspect_ratio:
                ratio = width / orig_w
                new_w = width
                new_h = int(orig_h * ratio)
            else:
                new_w = width
                new_h = orig_h
        elif height:
            # 只指定高度
            if keep_aspect_ratio:
                ratio = height / orig_h
                new_w = int(orig_w * ratio)
                new_h = height
            else:
                new_w = orig_w
                new_h = height
        else:
            return {"status": "error", "message": "请指定 width、height 或 scale"}
        
        result = img.resize((new_w, new_h), resample_method)
        result.save(output_path)
        
        return {
            "status": "ok",
            "input": input_path,
            "output": output_path,
            "original_size": (orig_w, orig_h),
            "new_size": (new_w, new_h)
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ==================== 滤镜功能 ====================

FILTERS = {
    "blur": "高斯模糊",
    "sharpen": "锐化",
    "edge_enhance": "边缘增强",
    "emboss": "浮雕",
    "grayscale": "灰度",
    "sepia": "复古/怀旧",
    "contrast": "对比度调整",
    "brightness": "亮度调整",
    "saturation": "饱和度调整",
    "invert": "反色",
    "shadow_lift": "逐像素暗部提升"
}


def apply_filter(
    input_path: str,
    output_path: str,
    filter_name: str,
    intensity: float = 1.0,
    shadow_preset: str = "moderate",
    shadow_threshold: Optional[float] = None,
    shadow_lift_amount: Optional[float] = None,
    shadow_softness: Optional[float] = None
) -> dict:
    """
    应用滤镜
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        filter_name: 滤镜名称
        intensity: 滤镜强度 (0.0 - 2.0)
        shadow_preset: 暗部提升预设 (subtle/moderate/strong/rescue)
        shadow_threshold: 暗部阈值 (仅 shadow_lift)
        shadow_lift_amount: 提升强度 (仅 shadow_lift)
        shadow_softness: 过渡柔化 (仅 shadow_lift)
    """
    if not HAS_PILLOW:
        return {"status": "error", "message": "Pillow 未安装，请运行: pip install Pillow"}
    
    if filter_name not in FILTERS:
        return {"status": "error", "message": f"未知滤镜: {filter_name}。可用滤镜: {list(FILTERS.keys())}"}
    
    try:
        img = Image.open(input_path)
        
        if filter_name == "shadow_lift":
            # 暗部提升滤镜 - 使用独立脚本
            from pathlib import Path as _Path
            import subprocess
            
            # 获取脚本目录
            script_dir = _Path(__file__).parent
            shadow_script = script_dir / "shadow_lift.py"
            
            if not shadow_script.exists():
                return {"status": "error", "message": "shadow_lift.py 脚本未找到"}
            
            # 构建命令
            cmd = [
                sys.executable,
                str(shadow_script),
                "single",
                input_path,
                output_path,
                "--preset", shadow_preset
            ]
            
            if shadow_threshold is not None:
                cmd.extend(["--threshold", str(shadow_threshold)])
            if shadow_lift_amount is not None:
                cmd.extend(["--lift", str(shadow_lift_amount)])
            if shadow_softness is not None:
                cmd.extend(["--softness", str(shadow_softness)])
            
            # 执行脚本
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                try:
                    return json.loads(result.stdout)
                except:
                    return {"status": "ok", "output": output_path, "filter": "shadow_lift"}
            else:
                return {"status": "error", "message": result.stderr or "暗部提升处理失败"}
        
        if filter_name == "blur":
            result = img.filter(ImageFilter.GaussianBlur(radius=intensity * 2))
        elif filter_name == "sharpen":
            result = img.filter(ImageFilter.UnsharpMask(radius=2, percent=int(intensity * 150)))
        elif filter_name == "edge_enhance":
            result = img.filter(ImageFilter.EDGE_ENHANCE_MORE if intensity > 1 else ImageFilter.EDGE_ENHANCE)
        elif filter_name == "emboss":
            result = img.filter(ImageFilter.EMBOSS)
        elif filter_name == "grayscale":
            result = img.convert("L").convert("RGB")
        elif filter_name == "sepia":
            # 复古效果
            if img.mode != "RGB":
                img = img.convert("RGB")
            pixels = img.load()
            for i in range(img.size[0]):
                for j in range(img.size[1]):
                    r, g, b = pixels[i, j]
                    tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                    tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                    tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                    pixels[i, j] = (min(255, tr), min(255, tg), min(255, tb))
            result = img
        elif filter_name == "contrast":
            enhancer = ImageEnhance.Contrast(img)
            result = enhancer.enhance(intensity)
        elif filter_name == "brightness":
            enhancer = ImageEnhance.Brightness(img)
            result = enhancer.enhance(intensity)
        elif filter_name == "saturation":
            enhancer = ImageEnhance.Color(img)
            result = enhancer.enhance(intensity)
        elif filter_name == "invert":
            if img.mode == "RGBA":
                r, g, b, a = img.split()
                result = Image.merge("RGBA", (
                    Image.eval(r, lambda x: 255 - x),
                    Image.eval(g, lambda x: 255 - x),
                    Image.eval(b, lambda x: 255 - x),
                    a
                ))
            else:
                result = Image.eval(img, lambda x: 255 - x)
        else:
            result = img
        
        result.save(output_path)
        
        return {
            "status": "ok",
            "input": input_path,
            "output": output_path,
            "filter": filter_name,
            "intensity": intensity
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ==================== 水印功能 ====================

def add_watermark(
    input_path: str,
    output_path: str,
    text: Optional[str] = None,
    watermark_image: Optional[str] = None,
    position: str = "bottom-right",
    opacity: float = 0.5,
    font_size: int = 36,
    font_color: Tuple[int, int, int] = (255, 255, 255),
    tile: bool = False,
    angle: int = 30
) -> dict:
    """
    添加水印
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        text: 文字水印内容
        watermark_image: 图片水印路径
        position: 位置 (top-left, top-right, bottom-left, bottom-right, center)
        opacity: 不透明度 (0.0 - 1.0)
        font_size: 字体大小
        font_color: 字体颜色 (R, G, B)
        tile: 是否平铺水印
        angle: 平铺时的旋转角度
    """
    if not HAS_PILLOW:
        return {"status": "error", "message": "Pillow 未安装，请运行: pip install Pillow"}
    
    if not text and not watermark_image:
        return {"status": "error", "message": "请指定 text 或 watermark_image"}
    
    try:
        img = Image.open(input_path).convert("RGBA")
        
        # 创建水印层
        watermark_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(watermark_layer)
        
        if text:
            # 文字水印
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
            
            # 计算文字大小
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            if tile:
                # 平铺水印
                import math
                for y in range(-img.size[1], img.size[1] * 2, int(text_height * 3)):
                    for x in range(-img.size[0], img.size[0] * 2, int(text_width * 2)):
                        draw.text((x, y), text, font=font, fill=(*font_color, int(255 * opacity)))
                
                # 旋转整个水印层
                watermark_layer = watermark_layer.rotate(angle, expand=False, fillcolor=(0, 0, 0, 0))
            else:
                # 单个水印
                positions = {
                    "top-left": (10, 10),
                    "top-right": (img.size[0] - text_width - 10, 10),
                    "bottom-left": (10, img.size[1] - text_height - 10),
                    "bottom-right": (img.size[0] - text_width - 10, img.size[1] - text_height - 10),
                    "center": ((img.size[0] - text_width) // 2, (img.size[1] - text_height) // 2)
                }
                pos = positions.get(position, positions["bottom-right"])
                draw.text(pos, text, font=font, fill=(*font_color, int(255 * opacity)))
        
        elif watermark_image:
            # 图片水印
            wm = Image.open(watermark_image).convert("RGBA")
            wm = Image.blend(Image.new("RGBA", wm.size, (0, 0, 0, 0)), wm, opacity)
            
            if tile:
                # 平铺图片水印
                for y in range(0, img.size[1], wm.size[1]):
                    for x in range(0, img.size[0], wm.size[0]):
                        watermark_layer.paste(wm, (x, y), wm)
            else:
                positions = {
                    "top-left": (10, 10),
                    "top-right": (img.size[0] - wm.size[0] - 10, 10),
                    "bottom-left": (10, img.size[1] - wm.size[1] - 10),
                    "bottom-right": (img.size[0] - wm.size[0] - 10, img.size[1] - wm.size[1] - 10),
                    "center": ((img.size[0] - wm.size[0]) // 2, (img.size[1] - wm.size[1]) // 2)
                }
                pos = positions.get(position, positions["bottom-right"])
                watermark_layer.paste(wm, pos, wm)
        
        # 合并图层
        result = Image.alpha_composite(img, watermark_layer)
        
        # 保存
        if output_path.lower().endswith(".jpg") or output_path.lower().endswith(".jpeg"):
            result = result.convert("RGB")
        result.save(output_path)
        
        return {
            "status": "ok",
            "input": input_path,
            "output": output_path,
            "watermark_type": "text" if text else "image"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ==================== 格式转换 ====================

def convert_format(
    input_path: str,
    output_path: str,
    quality: int = 95
) -> dict:
    """
    格式转换
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径（扩展名决定格式）
        quality: 质量 (1-100，仅对 JPEG/WEBP 有效)
    """
    if not HAS_PILLOW:
        return {"status": "error", "message": "Pillow 未安装，请运行: pip install Pillow"}
    
    try:
        img = Image.open(input_path)
        
        output_ext = Path(output_path).suffix.lower()
        
        if output_ext in [".jpg", ".jpeg"]:
            if img.mode in ["RGBA", "P"]:
                img = img.convert("RGB")
            img.save(output_path, "JPEG", quality=quality)
        elif output_ext == ".webp":
            img.save(output_path, "WEBP", quality=quality)
        elif output_ext == ".png":
            img.save(output_path, "PNG")
        elif output_ext == ".gif":
            img.save(output_path, "GIF")
        elif output_ext == ".bmp":
            img.save(output_path, "BMP")
        elif output_ext == ".tiff":
            img.save(output_path, "TIFF")
        else:
            img.save(output_path)
        
        return {
            "status": "ok",
            "input": input_path,
            "output": output_path,
            "quality": quality
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ==================== 批量处理 ====================

def batch_process(
    input_dir: str,
    output_dir: str,
    operations: List[dict]
) -> dict:
    """
    批量处理图片
    
    Args:
        input_dir: 输入目录
        output_dir: 输出目录
        operations: 操作列表 [{"action": "resize", "width": 800}, ...]
    """
    if not HAS_PILLOW:
        return {"status": "error", "message": "Pillow 未安装，请运行: pip install Pillow"}
    
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}
    
    results = []
    processed = 0
    errors = 0
    
    for file in input_path.iterdir():
        if file.suffix.lower() not in image_extensions:
            continue
        
        current_file = str(file)
        temp_files = []
        
        try:
            for i, op in enumerate(operations):
                action = op.get("action")
                
                # 生成临时文件路径
                if i < len(operations) - 1:
                    temp_out = str(output_path / f"_temp_{i}_{file.name}")
                    temp_files.append(temp_out)
                else:
                    temp_out = str(output_path / file.name)
                
                # 执行操作
                if action == "remove-bg":
                    result = remove_background(current_file, temp_out, **{k: v for k, v in op.items() if k != "action"})
                elif action == "crop":
                    result = crop_image(current_file, temp_out, **{k: v for k, v in op.items() if k != "action"})
                elif action == "resize":
                    result = resize_image(current_file, temp_out, **{k: v for k, v in op.items() if k != "action"})
                elif action == "filter":
                    result = apply_filter(current_file, temp_out, **{k: v for k, v in op.items() if k != "action"})
                elif action == "watermark":
                    result = add_watermark(current_file, temp_out, **{k: v for k, v in op.items() if k != "action"})
                elif action == "convert":
                    result = convert_format(current_file, temp_out, **{k: v for k, v in op.items() if k != "action"})
                else:
                    result = {"status": "error", "message": f"未知操作: {action}"}
                
                if result.get("status") != "ok":
                    raise Exception(result.get("message", "操作失败"))
                
                current_file = temp_out
            
            processed += 1
            results.append({"file": file.name, "status": "ok"})
            
        except Exception as e:
            errors += 1
            results.append({"file": file.name, "status": "error", "message": str(e)})
        
        # 清理临时文件
        for tf in temp_files:
            try:
                os.remove(tf)
            except:
                pass
    
    return {
        "status": "ok",
        "processed": processed,
        "errors": errors,
        "results": results
    }


# ==================== CLI 入口 ====================

def main():
    parser = argparse.ArgumentParser(
        description="PictureBestSkill - 终极图片处理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 抠图（默认 u2net 模型）
  python image_processor.py remove-bg input.png output.png
  
  # 使用高精度模型抠图
  python image_processor.py remove-bg input.png output.png --model isnet-general-use --refine-edges
  
  # 人像抠图
  python image_processor.py remove-bg input.jpg output.png --model u2net_human_seg
  
  # 裁切
  python image_processor.py crop input.png output.png --box 100 100 500 500
  
  # 中心裁切
  python image_processor.py crop input.png output.png --width 300 --height 300 --center-crop
  
  # 缩放
  python image_processor.py resize input.png output.png --width 800
  
  # 按比例缩放
  python image_processor.py resize input.png output.png --scale 0.5
  
  # 滤镜
  python image_processor.py filter input.png output.png --filter-name grayscale
  python image_processor.py filter input.png output.png --filter-name contrast --intensity 1.5
  
  # 水印
  python image_processor.py watermark input.png output.png --text "版权所有"
  python image_processor.py watermark input.png output.png --text "机密" --tile --angle 45
  
  # 格式转换
  python image_processor.py convert input.png output.jpg --quality 90
  
  # 批量处理
  python image_processor.py batch ./input ./output --operations '[{"action": "resize", "width": 800}, {"action": "watermark", "text": "版权所有"}]'

可用抠图模型:
  u2net              - 通用模型，适合大多数场景
  u2netp             - 轻量版，速度快
  u2net_human_seg    - 人像分割专用
  u2net_cloth_seg    - 服装分割专用
  isnet-general-use  - 高精度通用模型
  isnet-animal       - 动物分割专用
  sam                - Segment Anything，最高精度

可用滤镜:
  blur        - 高斯模糊
  sharpen     - 锐化
  edge_enhance - 边缘增强
  emboss      - 浮雕
  grayscale   - 灰度
  sepia       - 复古/怀旧
  contrast    - 对比度调整
  brightness  - 亮度调整
  saturation  - 饱和度调整
  invert      - 反色
  shadow_lift - 逐像素暗部提升（--shadow-preset 可选 subtle/moderate/strong/rescue）

暗部提升预设:
  subtle   - 轻微提升，自然效果，适合人像
  moderate - 中等提升，平衡效果，通用场景
  strong   - 强力提升，适合逆光照片、夜景
  rescue   - 极限拯救，适合严重欠曝照片
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # 依赖检查
    deps_parser = subparsers.add_parser("check-deps", help="检查依赖库")
    
    # 抠图
    bg_parser = subparsers.add_parser("remove-bg", help="AI 抠图")
    bg_parser.add_argument("input", help="输入图片路径")
    bg_parser.add_argument("output", help="输出图片路径")
    bg_parser.add_argument("--model", default="u2net", help="模型名称")
    bg_parser.add_argument("--refine-edges", action="store_true", help="使用 PyMatting 精细化边缘")
    bg_parser.add_argument("--alpha-matting", action="store_true", help="启用 alpha matting")
    bg_parser.add_argument("--fg-threshold", type=int, default=240, help="前景阈值")
    bg_parser.add_argument("--bg-threshold", type=int, default=10, help="背景阈值")
    
    # 裁切
    crop_parser = subparsers.add_parser("crop", help="裁切图片")
    crop_parser.add_argument("input", help="输入图片路径")
    crop_parser.add_argument("output", help="输出图片路径")
    crop_parser.add_argument("--box", type=int, nargs=4, help="裁切框 (left top right bottom)")
    crop_parser.add_argument("--width", type=int, help="裁切宽度")
    crop_parser.add_argument("--height", type=int, help="裁切高度")
    crop_parser.add_argument("--center-crop", action="store_true", help="中心裁切")
    crop_parser.add_argument("--smart-crop", action="store_true", help="智能裁切")
    
    # 缩放
    resize_parser = subparsers.add_parser("resize", help="缩放图片")
    resize_parser.add_argument("input", help="输入图片路径")
    resize_parser.add_argument("output", help="输出图片路径")
    resize_parser.add_argument("--width", type=int, help="目标宽度")
    resize_parser.add_argument("--height", type=int, help="目标高度")
    resize_parser.add_argument("--scale", type=float, help="缩放比例")
    resize_parser.add_argument("--no-keep-ratio", action="store_true", help="不保持宽高比")
    resize_parser.add_argument("--resample", default="lanczos", choices=["nearest", "bilinear", "bicubic", "lanczos"], help="重采样方法")
    
    # 滤镜
    filter_parser = subparsers.add_parser("filter", help="应用滤镜")
    filter_parser.add_argument("input", help="输入图片路径")
    filter_parser.add_argument("output", help="输出图片路径")
    filter_parser.add_argument("--filter-name", required=True, help="滤镜名称")
    filter_parser.add_argument("--intensity", type=float, default=1.0, help="滤镜强度")
    # 暗部提升专用参数
    filter_parser.add_argument("--shadow-preset", default="moderate", choices=["subtle", "moderate", "strong", "rescue"], help="暗部提升预设")
    filter_parser.add_argument("--shadow-threshold", type=float, help="暗部阈值 (0.0-1.0)")
    filter_parser.add_argument("--shadow-lift", type=float, help="暗部提升强度 (0.0-1.0)")
    filter_parser.add_argument("--shadow-softness", type=float, help="暗部过渡柔化 (0.0-0.5)")
    
    # 水印
    wm_parser = subparsers.add_parser("watermark", help="添加水印")
    wm_parser.add_argument("input", help="输入图片路径")
    wm_parser.add_argument("output", help="输出图片路径")
    wm_parser.add_argument("--text", help="文字水印内容")
    wm_parser.add_argument("--image", help="图片水印路径")
    wm_parser.add_argument("--position", default="bottom-right", choices=["top-left", "top-right", "bottom-left", "bottom-right", "center"], help="水印位置")
    wm_parser.add_argument("--opacity", type=float, default=0.5, help="不透明度")
    wm_parser.add_argument("--font-size", type=int, default=36, help="字体大小")
    wm_parser.add_argument("--tile", action="store_true", help="平铺水印")
    wm_parser.add_argument("--angle", type=int, default=30, help="平铺时旋转角度")
    
    # 格式转换
    convert_parser = subparsers.add_parser("convert", help="格式转换")
    convert_parser.add_argument("input", help="输入图片路径")
    convert_parser.add_argument("output", help="输出图片路径")
    convert_parser.add_argument("--quality", type=int, default=95, help="质量 (1-100)")
    
    # 批量处理
    batch_parser = subparsers.add_parser("batch", help="批量处理")
    batch_parser.add_argument("input_dir", help="输入目录")
    batch_parser.add_argument("output_dir", help="输出目录")
    batch_parser.add_argument("--operations", required=True, help="操作列表 (JSON)")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == "check-deps":
        deps = check_dependencies()
        print("依赖检查结果:")
        for name, installed in deps.items():
            status = "✓ 已安装" if installed else "✗ 未安装"
            print(f"  {name}: {status}")
        
        if not all(deps.values()):
            print("\n缺少依赖，请运行:")
            install_dependencies()
        return
    
    result = None
    
    if args.command == "remove-bg":
        result = remove_background(
            args.input, args.output,
            model=args.model,
            refine_edges=args.refine_edges,
            alpha_matting=args.alpha_matting,
            alpha_matting_foreground_threshold=args.fg_threshold,
            alpha_matting_background_threshold=args.bg_threshold
        )
    elif args.command == "crop":
        result = crop_image(
            args.input, args.output,
            box=tuple(args.box) if args.box else None,
            width=args.width,
            height=args.height,
            center_crop=args.center_crop,
            smart_crop=args.smart_crop
        )
    elif args.command == "resize":
        result = resize_image(
            args.input, args.output,
            width=args.width,
            height=args.height,
            scale=args.scale,
            keep_aspect_ratio=not args.no_keep_ratio,
            resample=args.resample
        )
    elif args.command == "filter":
        result = apply_filter(
            args.input, args.output,
            filter_name=args.filter_name,
            intensity=args.intensity,
            shadow_preset=args.shadow_preset,
            shadow_threshold=args.shadow_threshold,
            shadow_lift_amount=args.shadow_lift,
            shadow_softness=args.shadow_softness
        )
    elif args.command == "watermark":
        result = add_watermark(
            args.input, args.output,
            text=args.text,
            watermark_image=args.image,
            position=args.position,
            opacity=args.opacity,
            font_size=args.font_size,
            tile=args.tile,
            angle=args.angle
        )
    elif args.command == "convert":
        result = convert_format(
            args.input, args.output,
            quality=args.quality
        )
    elif args.command == "batch":
        operations = json.loads(args.operations)
        result = batch_process(
            args.input_dir, args.output_dir,
            operations=operations
        )
    
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
