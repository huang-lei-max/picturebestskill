#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shadow Lift - 逐像素暗部提升
针对图像暗部区域进行智能亮度提升，保留高光区域，增强画面层次感。

算法原理：
1. 逐像素分析亮度值
2. 对暗部像素应用非线性提亮曲线
3. 保护高光区域不过曝
4. 可选边缘保护，避免光晕效应
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Optional, Tuple
import json
import math

try:
    from PIL import Image, ImageEnhance
    import numpy as np
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False


def shadow_lift_single_pixel(
    luminance: float,
    shadow_threshold: float = 0.3,
    lift_amount: float = 0.3,
    softness: float = 0.2
) -> float:
    """
    单像素暗部提升算法
    
    Args:
        luminance: 亮度值 (0.0 - 1.0)
        shadow_threshold: 暗部阈值，低于此值认为是暗部
        lift_amount: 提升强度 (0.0 - 1.0)
        softness: 过渡柔化程度 (0.0 - 1.0)
    
    Returns:
        提升后的亮度值
    """
    # 使用 S 曲线过渡函数，避免硬边界
    # 计算像素属于"暗部"的程度（0 = 纯暗部, 1 = 纯高光）
    if luminance >= shadow_threshold + softness:
        # 高光区域，不处理
        return luminance
    
    if luminance <= shadow_threshold - softness:
        # 纯暗部区域，完全应用提升
        shadow_factor = 0.0
    else:
        # 过渡区域，使用平滑插值
        shadow_factor = (luminance - (shadow_threshold - softness)) / (2 * softness)
    
    # 非线性提亮曲线（暗部提升更多，接近阈值处提升少）
    # 使用 gamma 曲线: lifted = original + lift * (1 - original) * shadow_weight
    shadow_weight = 1.0 - shadow_factor  # 暗部权重
    
    # 非线性提升：越暗提升越多
    relative_lift = lift_amount * (1.0 - luminance) * shadow_weight * (1.0 - shadow_factor)
    
    lifted = luminance + relative_lift
    
    return min(1.0, max(0.0, lifted))


def apply_shadow_lift(
    img_array: np.ndarray,
    shadow_threshold: float = 0.3,
    lift_amount: float = 0.3,
    softness: float = 0.2,
    preserve_color: bool = True
) -> np.ndarray:
    """
    应用暗部提升到图像数组
    
    Args:
        img_array: 图像数组 (H, W, 3) 或 (H, W, 4)，RGB 或 RGBA，值范围 0-255
        shadow_threshold: 暗部阈值 (0.0 - 1.0)
        lift_amount: 提升强度 (0.0 - 1.0)
        softness: 过渡柔化
        preserve_color: 是否保持色彩比例（避免偏色）
    
    Returns:
        处理后的图像数组
    """
    result = img_array.astype(np.float32) / 255.0
    
    if preserve_color:
        # 计算亮度通道（保持色彩比例）
        # 使用 BT.601 亮度公式
        if result.shape[2] >= 3:
            luminance = 0.299 * result[:, :, 0] + 0.587 * result[:, :, 1] + 0.114 * result[:, :, 2]
        else:
            luminance = result[:, :, 0]
        
        # 向量化处理
        # 计算 shadow_factor (平滑过渡)
        shadow_factor = np.zeros_like(luminance)
        
        # 纯高光区域
        highlight_mask = luminance >= shadow_threshold + softness
        shadow_factor[highlight_mask] = 1.0
        
        # 过渡区域
        transition_mask = (luminance > shadow_threshold - softness) & (luminance < shadow_threshold + softness)
        shadow_factor[transition_mask] = (luminance[transition_mask] - (shadow_threshold - softness)) / (2 * softness)
        
        # 纯暗部区域 shadow_factor 已经是 0
        
        # 计算提升量
        shadow_weight = 1.0 - shadow_factor
        relative_lift = lift_amount * (1.0 - luminance) * shadow_weight * (1.0 - shadow_factor)
        
        # 提升亮度
        lifted_luminance = luminance + relative_lift
        
        # 计算亮度增益比例
        luminance_ratio = np.where(luminance > 0.001, lifted_luminance / luminance, 1.0)
        luminance_ratio = np.clip(luminance_ratio, 1.0, 2.0)  # 限制最大增益
        
        # 应用到 RGB 通道（保持色彩比例）
        for c in range(min(3, result.shape[2])):
            result[:, :, c] = result[:, :, c] * luminance_ratio
    else:
        # 直接对每个通道独立处理
        for c in range(min(3, result.shape[2])):
            channel = result[:, :, c]
            shadow_factor = np.zeros_like(channel)
            
            highlight_mask = channel >= shadow_threshold + softness
            shadow_factor[highlight_mask] = 1.0
            
            transition_mask = (channel > shadow_threshold - softness) & (channel < shadow_threshold + softness)
            shadow_factor[transition_mask] = (channel[transition_mask] - (shadow_threshold - softness)) / (2 * softness)
            
            shadow_weight = 1.0 - shadow_factor
            relative_lift = lift_amount * (1.0 - channel) * shadow_weight * (1.0 - shadow_factor)
            
            result[:, :, c] = channel + relative_lift
    
    # 限制范围
    result = np.clip(result * 255.0, 0, 255).astype(np.uint8)
    
    return result


def shadow_lift_image(
    input_path: str,
    output_path: str,
    shadow_threshold: float = 0.3,
    lift_amount: float = 0.3,
    softness: float = 0.2,
    preserve_color: bool = True
) -> dict:
    """
    对图片应用暗部提升
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        shadow_threshold: 暗部阈值 (0.0 - 1.0)，低于此值的像素被视为暗部
        lift_amount: 提升强度 (0.0 - 1.0)，值越大提升越多
        softness: 过渡柔化 (0.0 - 0.5)，值越大过渡越平滑
        preserve_color: 是否保持色彩比例（推荐 True，避免偏色）
    """
    if not HAS_PILLOW:
        return {"status": "error", "message": "Pillow 和 NumPy 未安装，请运行: pip install Pillow numpy"}
    
    try:
        img = Image.open(input_path)
        
        # 转换为 RGB 或 RGBA
        if img.mode not in ["RGB", "RGBA"]:
            img = img.convert("RGB")
        
        # 转为 numpy 数组
        img_array = np.array(img)
        
        # 应用暗部提升
        result_array = apply_shadow_lift(
            img_array,
            shadow_threshold=shadow_threshold,
            lift_amount=lift_amount,
            softness=softness,
            preserve_color=preserve_color
        )
        
        # 转回 PIL Image
        result = Image.fromarray(result_array)
        
        # 保存
        if output_path.lower().endswith((".jpg", ".jpeg")):
            if result.mode == "RGBA":
                result = result.convert("RGB")
            result.save(output_path, "JPEG", quality=95)
        else:
            result.save(output_path)
        
        return {
            "status": "ok",
            "input": input_path,
            "output": output_path,
            "params": {
                "shadow_threshold": shadow_threshold,
                "lift_amount": lift_amount,
                "softness": softness,
                "preserve_color": preserve_color
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


def batch_shadow_lift(
    input_dir: str,
    output_dir: str,
    shadow_threshold: float = 0.3,
    lift_amount: float = 0.3,
    softness: float = 0.2,
    preserve_color: bool = True
) -> dict:
    """
    批量暗部提升处理
    
    Args:
        input_dir: 输入目录
        output_dir: 输出目录
        shadow_threshold: 暗部阈值
        lift_amount: 提升强度
        softness: 过渡柔化
        preserve_color: 保持色彩
    """
    if not HAS_PILLOW:
        return {"status": "error", "message": "Pillow 和 NumPy 未安装"}
    
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff"}
    
    results = []
    processed = 0
    errors = 0
    
    for file in input_path.iterdir():
        if file.suffix.lower() not in image_extensions:
            continue
        
        output_file = output_path / file.name
        
        result = shadow_lift_image(
            str(file),
            str(output_file),
            shadow_threshold=shadow_threshold,
            lift_amount=lift_amount,
            softness=softness,
            preserve_color=preserve_color
        )
        
        if result.get("status") == "ok":
            processed += 1
        else:
            errors += 1
        
        results.append({"file": file.name, "status": result.get("status")})
    
    return {
        "status": "ok",
        "processed": processed,
        "errors": errors,
        "results": results
    }


# ==================== 预设参数 ====================

PRESETS = {
    "subtle": {
        "shadow_threshold": 0.25,
        "lift_amount": 0.15,
        "softness": 0.15,
        "description": "轻微提升，自然效果，适合人像"
    },
    "moderate": {
        "shadow_threshold": 0.30,
        "lift_amount": 0.30,
        "softness": 0.20,
        "description": "中等提升，平衡效果，通用场景"
    },
    "strong": {
        "shadow_threshold": 0.35,
        "lift_amount": 0.45,
        "softness": 0.25,
        "description": "强力提升，适合逆光照片、夜景"
    },
    "rescue": {
        "shadow_threshold": 0.40,
        "lift_amount": 0.60,
        "softness": 0.30,
        "description": "极限拯救，适合严重欠曝照片"
    }
}


def main():
    parser = argparse.ArgumentParser(
        description="Shadow Lift - 逐像素暗部提升",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用预设
  python shadow_lift.py single input.jpg output.jpg --preset moderate
  python shadow_lift.py single input.jpg output.jpg --preset strong
  
  # 自定义参数
  python shadow_lift.py single input.jpg output.jpg --threshold 0.3 --lift 0.4 --softness 0.2
  
  # 批量处理
  python shadow_lift.py batch ./input ./output --preset moderate

预设说明:
  subtle   - 轻微提升，自然效果，适合人像
  moderate - 中等提升，平衡效果，通用场景（默认）
  strong   - 强力提升，适合逆光照片、夜景
  rescue   - 极限拯救，适合严重欠曝照片

参数说明:
  --threshold  暗部阈值 (0.0-1.0)，低于此值的像素被视为暗部，默认 0.3
  --lift       提升强度 (0.0-1.0)，值越大提升越多，默认 0.3
  --softness   过渡柔化 (0.0-0.5)，值越大过渡越平滑，默认 0.2
  --no-preserve-color  不保持色彩比例（可能导致偏色，不推荐）
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # 单图处理
    single_parser = subparsers.add_parser("single", help="单图暗部提升")
    single_parser.add_argument("input", help="输入图片路径")
    single_parser.add_argument("output", help="输出图片路径")
    single_parser.add_argument("--preset", choices=list(PRESETS.keys()), default="moderate",
                               help="预设参数")
    single_parser.add_argument("--threshold", type=float, help="暗部阈值 (0.0-1.0)")
    single_parser.add_argument("--lift", type=float, help="提升强度 (0.0-1.0)")
    single_parser.add_argument("--softness", type=float, help="过渡柔化 (0.0-0.5)")
    single_parser.add_argument("--no-preserve-color", action="store_true",
                               help="不保持色彩比例")
    
    # 批量处理
    batch_parser = subparsers.add_parser("batch", help="批量暗部提升")
    batch_parser.add_argument("input_dir", help="输入目录")
    batch_parser.add_argument("output_dir", help="输出目录")
    batch_parser.add_argument("--preset", choices=list(PRESETS.keys()), default="moderate",
                               help="预设参数")
    batch_parser.add_argument("--threshold", type=float, help="暗部阈值")
    batch_parser.add_argument("--lift", type=float, help="提升强度")
    batch_parser.add_argument("--softness", type=float, help="过渡柔化")
    batch_parser.add_argument("--no-preserve-color", action="store_true",
                               help="不保持色彩比例")
    
    # 列出预设
    list_parser = subparsers.add_parser("list", help="列出预设参数")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == "list":
        print("可用预设:")
        for name, preset in PRESETS.items():
            print(f"  {name}: {preset['description']}")
            print(f"    threshold={preset['shadow_threshold']}, lift={preset['lift_amount']}, softness={preset['softness']}")
        return
    
    # 获取参数（自定义参数覆盖预设）
    preset = PRESETS[args.preset]
    shadow_threshold = args.threshold if args.threshold is not None else preset["shadow_threshold"]
    lift_amount = args.lift if args.lift is not None else preset["lift_amount"]
    softness = args.softness if args.softness is not None else preset["softness"]
    preserve_color = not args.no_preserve_color
    
    if args.command == "single":
        result = shadow_lift_image(
            args.input,
            args.output,
            shadow_threshold=shadow_threshold,
            lift_amount=lift_amount,
            softness=softness,
            preserve_color=preserve_color
        )
    elif args.command == "batch":
        result = batch_shadow_lift(
            args.input_dir,
            args.output_dir,
            shadow_threshold=shadow_threshold,
            lift_amount=lift_amount,
            softness=softness,
            preserve_color=preserve_color
        )
    else:
        result = {"status": "error", "message": "未知命令"}
    
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
