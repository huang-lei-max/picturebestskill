#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
菜品照片智能差异化修图系统
基于文件名关键词自动识别菜品品类，应用差异化调色参数
"""

import os
import sys
import json
import argparse
from pathlib import Path
from PIL import Image, ImageEnhance


# ============================================================================
# 品类规则配置（11个品类）
# ============================================================================

CATEGORY_RULES = {
    '刺身': {
        'keywords': ['刺身', '三文鱼', '甜虾', '鲷鱼', '金枪鱼', '冰抓',
                     '赤身', '中脂', '大脂', '蓝鳍'],
        'style': '清冷高级',
        'params': {
            'brightness': 1.03,
            'contrast': 1.10,
            'saturation': 0.88,
            'sharpness': 1.60,
            'color_temp': -8
        },
    },
    '天妇罗': {
        'keywords': ['天妇罗', '炸猪排'],
        'style': '金黄酥脆',
        'params': {
            'brightness': 1.05,
            'contrast': 1.15,
            'saturation': 1.20,
            'sharpness': 1.40,
            'color_temp': 12
        },
    },
    '烧鸟烤物': {
        'keywords': ['烧鸟', '烤鸡', '烤肉', '烤凤尾', '烤鸡翅', '烤鸡肉丸',
                     '烤鸡皮', '烤鸡脖', '烤鸡脚', '烤鸽子', '烤辣椒', '梅子紫苏'],
        'style': '炭火烟火',
        'params': {
            'brightness': 1.04,
            'contrast': 1.18,
            'saturation': 1.15,
            'sharpness': 1.50,
            'color_temp': 10
        },
    },
    '鹅肝法式': {
        'keywords': ['鹅肝', '法式贝柱', '鹅肝寿司'],
        'style': '奢华高级',
        'params': {
            'brightness': 0.97,
            'contrast': 1.25,
            'saturation': 1.05,
            'sharpness': 1.45,
            'color_temp': 5
        },
    },
    '牛排西式': {
        'keywords': ['牛排', '肉眼', '西冷', '牛仔骨', '牛五花', '牛舌',
                     '肋条', '和牛'],
        'style': '肉质纹理',
        'params': {
            'brightness': 1.02,
            'contrast': 1.12,
            'saturation': 1.08,
            'sharpness': 1.55,
            'color_temp': 3
        },
    },
    '中式热菜': {
        'keywords': ['红烧', '辣子鸡', '口水鸡', '椒麻鸡', '爆炒', '炒饭',
                     '扒目鱼', '熏鱼', '油爆鳝', '八爪鱼', '鱼籽', '焖',
                     '炆鸡', '鲍汁', '味增', '海鲜意面', '泡菜锅', '小排',
                     '春鸡', '香肠', '珍宝蟹', '风生水起', '海参', '白烩',
                     '龙虾', '帝王蟹', '寒狮鱼', '海鲜集', '浸鲜鱿', '卤鸽',
                     '玲珑肉', '石榴包', '花生馕', '水晶饺', '包子', '蛋黄流黄',
                     '考贝南瓜', '水果沙律', '山柚', '龙月蕉', '莲藕', '芥兰',
                     '金针菇', '生菜', '色拉', '葱蛏子', '豆瓣', '花菜梗',
                     '茶碗蒸', '菌菇煲', '腰豆扣鲜鲍', '醋汁', '荷塘', '避风塘',
                     '酱香', '干果密', '东北盐炒', '乾坤野菜', '薄饼瓜仁',
                     '鸡肉熟菜', '芦笋大虾球', '黑松露', '黄金泡菜', '鲜鲍',
                     '贝贝南瓜', '柚子', '咖喱', '奥尔良', '榴莲耶耶', '开心'],
        'style': '浓郁油亮',
        'params': {
            'brightness': 1.04,
            'contrast': 1.14,
            'saturation': 1.18,
            'sharpness': 1.35,
            'color_temp': 6
        },
    },
    '饮品甜品': {
        'keywords': ['桃桃', '柠檬茶', '咖啡', '拿铁', '蛋奶冻', '伊雅美', '赤猿'],
        'style': '清新透亮',
        'params': {
            'brightness': 1.08,
            'contrast': 1.08,
            'saturation': 1.22,
            'sharpness': 1.30,
            'color_temp': 4
        },
    },
    '沙拉蔬菜': {
        'keywords': ['蔬菜水果盘', '西兰花', '蔬菜色拉', '芥兰苗', '芥兰根'],
        'style': '新鲜健康',
        'params': {
            'brightness': 1.06,
            'contrast': 1.10,
            'saturation': 1.12,
            'sharpness': 1.35,
            'color_temp': -3
        },
    },
    '低温料理': {
        'keywords': ['低温胸肉茗荷'],
        'style': '精致粉嫩',
        'params': {
            'brightness': 1.03,
            'contrast': 1.12,
            'saturation': 1.06,
            'sharpness': 1.45,
            'color_temp': 2
        },
    },
    '套餐拼盘': {
        'keywords': ['俯拍', '套餐', '肥牛饭', '烤肉'],
        'style': '丰富诱人',
        'params': {
            'brightness': 1.04,
            'contrast': 1.12,
            'saturation': 1.10,
            'sharpness': 1.40,
            'color_temp': 4
        },
    },
}

DEFAULT_PARAMS = {
    'keywords': [],
    'style': '通用增强',
    'params': {
        'brightness': 1.04,
        'contrast': 1.10,
        'saturation': 1.08,
        'sharpness': 1.40,
        'color_temp': 2
    }
}


# ============================================================================
# 核心功能函数
# ============================================================================

def classify_image(filename):
    """
    根据文件名识别菜品品类

    Args:
        filename: 图片文件名

    Returns:
        (category, rule): 品类名称和对应规则
    """
    name = Path(filename).stem
    for category, rule in CATEGORY_RULES.items():
        for kw in rule['keywords']:
            if kw in name:
                return category, rule
    return '默认', DEFAULT_PARAMS


def apply_color_temperature(img, shift):
    """
    应用色温调整

    原理：通过分别调整R/G/B通道实现色温偏移
    - 正值(暖色调)：增强红色，减弱蓝色
    - 负值(冷色调)：减弱红色，增强蓝色

    Args:
        img: PIL Image对象 (RGB模式)
        shift: 色温偏移值 (-20 ~ +20)

    Returns:
        调整后的PIL Image对象
    """
    if shift == 0:
        return img

    r, g, b = img.split()

    if shift > 0:
        r = r.point(lambda x: min(255, int(x * (1 + shift / 100))))
        g = g.point(lambda x: min(255, int(x * (1 + shift / 200))))
        b = b.point(lambda x: max(0, int(x * (1 - abs(shift) / 150))))
    else:
        s = abs(shift)
        r = r.point(lambda x: max(0, int(x * (1 - s / 150))))
        g = g.point(lambda x: min(255, int(x * (1 + s / 300))))
        b = b.point(lambda x: min(255, int(x * (1 + s / 100))))

    return Image.merge('RGB', (r, g, b))


def retouch_image(input_path, output_path, params, quality=95):
    """
    对单张图片应用修图参数

    处理流程：
    1. 打开图片并转为RGB模式
    2. 调整亮度
    3. 调整对比度
    4. 调整饱和度
    5. 调整色温（通过RGB通道）
    6. 锐化
    7. 保存为JPEG

    Args:
        input_path:  输入图片路径
        output_path: 输出图片路径
        params:     调色参数字典
        quality:    JPEG保存质量（默认95）

    Returns:
        (success, error): 是否成功，错误信息
    """
    try:
        img = Image.open(input_path).convert('RGB')

        # 1. 亮度
        if params.get('brightness', 1.0) != 1.0:
            img = ImageEnhance.Brightness(img).enhance(params['brightness'])

        # 2. 对比度
        if params.get('contrast', 1.0) != 1.0:
            img = ImageEnhance.Contrast(img).enhance(params['contrast'])

        # 3. 饱和度
        if params.get('saturation', 1.0) != 1.0:
            img = ImageEnhance.Color(img).enhance(params['saturation'])

        # 4. 色温（自定义）
        if params.get('color_temp', 0) != 0:
            img = apply_color_temperature(img, params['color_temp'])

        # 5. 锐化
        if params.get('sharpness', 1.0) != 1.0:
            img = ImageEnhance.Sharpness(img).enhance(params['sharpness'])

        img.save(output_path, 'JPEG', quality=quality, optimize=True)
        return True, None

    except Exception as e:
        return False, str(e)


def retouch_single(input_path, output_path, category=None, params=None, quality=95):
    """
    单图修图入口（指定品类或自定义参数）

    Args:
        input_path:  输入图片路径
        output_path: 输出图片路径
        category:    品类名称（自动识别时传 None）
        params:      直接指定参数（优先级高于 category）
        quality:     JPEG保存质量

    Returns:
        (success, error, category, style)
    """
    if params is not None:
        p = params
        cat = category or '自定义'
        style = '自定义参数'
    elif category is not None and category in CATEGORY_RULES:
        rule = CATEGORY_RULES[category]
        p = rule['params']
        cat = category
        style = rule['style']
    else:
        cat, rule = classify_image(input_path)
        p = rule['params']
        style = rule['style']

    ok, err = retouch_image(input_path, output_path, p, quality)
    return ok, err, cat, style


# ============================================================================
# CLI 入口
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description='菜品照片智能差异化修图系统',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest='action', help='操作模式')

    # 单图模式
    p_single = sub.add_parser('single', help='单图修图')
    p_single.add_argument('input', help='输入图片路径')
    p_single.add_argument('output', help='输出图片路径')
    p_single.add_argument('--category', '-c', choices=list(CATEGORY_RULES.keys()),
                          help='指定品类（不指定则按文件名自动识别）')
    p_single.add_argument('--brightness', type=float, default=None)
    p_single.add_argument('--contrast', type=float, default=None)
    p_single.add_argument('--saturation', type=float, default=None)
    p_single.add_argument('--sharpness', type=float, default=None)
    p_single.add_argument('--color-temp', type=int, default=None)
    p_single.add_argument('--quality', '-q', type=int, default=95)
    p_single.set_defaults(quality=95)

    # 批量模式
    p_batch = sub.add_parser('batch', help='批量修图')
    p_batch.add_argument('input_dir', help='输入目录')
    p_batch.add_argument('output_dir', help='输出目录（自动创建）')
    p_batch.add_argument('--quality', '-q', type=int, default=95)
    p_batch.set_defaults(quality=95)

    # 列出所有品类
    sub.add_parser('list', help='列出所有支持的菜品品类')

    args = parser.parse_args()

    if args.action == 'list' or args.action is None:
        print('=' * 60)
        print('支持的菜品品类（共 %d 个）' % len(CATEGORY_RULES))
        print('=' * 60)
        for cat, rule in CATEGORY_RULES.items():
            p = rule['params']
            print('  %s  [%s]' % (cat, rule['style']))
            print('    亮度=%.2f 对比=%.2f 饱和=%.2f 锐化=%.2f 色温=%+d' % (
                p['brightness'], p['contrast'], p['saturation'],
                p['sharpness'], p['color_temp']))
            print('    关键词: %s' % ' / '.join(rule['keywords'][:5]))
            print()
        return

    elif args.action == 'single':
        # 构建参数
        if args.brightness is not None or args.contrast is not None \
           or args.saturation is not None or args.sharpness is not None \
           or args.color_temp is not None:
            p = {
                'brightness': args.brightness if args.brightness else 1.0,
                'contrast': args.contrast if args.contrast else 1.0,
                'saturation': args.saturation if args.saturation else 1.0,
                'sharpness': args.sharpness if args.sharpness else 1.0,
                'color_temp': args.color_temp if args.color_temp else 0,
            }
            ok, err, cat, style = retouch_single(args.input, args.output,
                                                  category=args.category,
                                                  params=p,
                                                  quality=args.quality)
        else:
            ok, err, cat, style = retouch_single(args.input, args.output,
                                                  category=args.category,
                                                  quality=args.quality)
        if ok:
            print('OK | %s | %s | -> %s' % (cat, style, args.output))
        else:
            print('FAIL: %s' % err)
        return

    elif args.action == 'batch':
        input_dir = Path(args.input_dir)
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        exts = {'.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG'}
        images = [f for f in input_dir.iterdir()
                  if f.suffix in exts and not f.name.startswith('_')]

        print('=' * 60)
        print('菜品智能差异化修图 - 共发现 %d 张图片' % len(images))
        print('=' * 60)

        stats = {}
        results = []

        for i, img_path in enumerate(sorted(images), 1):
            cat, rule = classify_image(img_path.name)
            p = rule['params']
            out_path = output_dir / (img_path.stem + '_精修.jpg')

            ok, err = retouch_image(str(img_path), str(out_path), p, args.quality)
            status = 'OK' if ok else ('FAIL(%s)' % err if err else 'FAIL')

            print('[%d/%d] %s | %-8s | %-8s | %s' % (
                i, len(images), status, cat, rule['style'], img_path.name))

            if cat not in stats:
                stats[cat] = {'count': 0, 'style': rule['style']}
            stats[cat]['count'] += 1
            results.append({'file': img_path.name, 'category': cat,
                            'style': rule['style'], 'ok': ok})

        print()
        print('=' * 60)
        print('各品类统计:')
        for cat, info in sorted(stats.items(), key=lambda x: -x[1]['count']):
            print('  %-10s (%2d张) -> %s' % (cat, info['count'], info['style']))

        total = sum(v['count'] for v in stats.values())
        print()
        print('总计: %d 张处理完毕 | 输出: %s' % (total, output_dir))

        # 保存日志
        log_path = output_dir / '_retouch_log.json'
        with open(log_path, 'w', encoding='utf-8') as f:
            json.dump({'stats': stats, 'results': results}, f,
                      ensure_ascii=False, indent=2)
        print('日志已保存: %s' % log_path)


if __name__ == '__main__':
    main()
