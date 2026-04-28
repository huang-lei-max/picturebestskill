---
name: picturebestskill
description: |
  终极图片处理工具，集成 AI 抠图、裁切、缩放、滤镜、水印、格式转换、暗部提升于一体。
  
  触发场景：
  - 用户要求抠图、去背景、移除背景、透明背景、换背景
  - 用户要求裁切图片、剪切图片、裁剪图片
  - 用户要求缩放图片、调整图片大小、改变图片尺寸
  - 用户要求添加滤镜、图片特效、美化图片、调色
  - 用户要求添加水印、文字水印、图片水印、防盗图
  - 用户要求格式转换、png转jpg、图片格式互转
  - 用户要求批量处理图片、多图处理
  - 用户要求给菜品/食物图片调色、餐饮图片批量修图（刺身/天妇罗/牛排等11品类自动识别）
  - 用户要求暗部提升、暗部提亮、阴影修复、逆光修复、夜景增强、欠曝修复
  
  核心优势：
  - AI 抠图：支持 7+ 种模型（u2net、isnet、sam 等），自动识别主体，边缘精细化
  - 人像专用：u2net_human_seg 模型专为人像优化
  - 高精度模型：isnet-general-use 提供最佳抠图效果
  - 暗部提升：逐像素智能提亮暗部，保留高光，适合逆光/夜景/欠曝照片
---

# PictureBestSkill - 终极图片处理工具

## 快速开始

### 检查依赖

```bash
python "{SKILL_DIR}/scripts/image_processor.py" check-deps
```

### 安装依赖

```bash
pip install Pillow rembg pymatting onnxruntime
```

GPU 加速（可选）：
```bash
pip install onnxruntime-gpu
```

---

## 功能一览

| 功能 | 命令 | 说明 |
|------|------|------|
| AI 抠图 | `remove-bg` | 7+ 种 AI 模型，自动移除背景 |
| 裁切 | `crop` | 手动裁切、中心裁切、智能裁切 |
| 缩放 | `resize` | 按尺寸、按比例，保持宽高比 |
| 滤镜 | `filter` | 10 种滤镜效果 |
| 暗部提升 | `shadow-lift` | 逐像素智能提亮暗部，4 种预设 |
| 菜品调色 | `food-retouch` | 11品类智能差异化调色，餐饮图片专用 |
| 水印 | `watermark` | 文字/图片水印，支持平铺 |
| 格式转换 | `convert` | PNG/JPG/WEBP/GIF 等互转 |
| 批量处理 | `batch` | 多图批量处理 |
| 缩放 | `resize` | 按尺寸、按比例，保持宽高比 |
| 滤镜 | `filter` | 10 种滤镜效果 |
| 菜品调色 | `food-retouch` | 11品类智能差异化调色，餐饮图片专用 |
| 水印 | `watermark` | 文字/图片水印，支持平铺 |
| 格式转换 | `convert` | PNG/JPG/WEBP/GIF 等互转 |
| 批量处理 | `batch` | 多图批量处理 |

---

## 1. AI 抠图（核心功能）

### 可用模型

> ⚠️ **抠图默认使用 BiRefNet 模型**，效果最佳。如模型未下载，先运行：
> `python "{SKILL_DIR}/scripts/remove_bg_birefnet.py"` 或参考 [background-removal skill](https://github.com/Aidactube/background-removal) 下载模型。

| 模型 | 说明 | 适用场景 |
|------|------|---------|
| `u2net` | 通用模型（默认） | 大多数场景，效果均衡 |
| `u2netp` | 轻量版 | 简单背景，速度快 |
| `u2net_human_seg` | 人像专用 | 人物照片，证件照 |
| `u2net_cloth_seg` | 服装专用 | 服装、商品 |
| `isnet-general-use` | 高精度通用 | 复杂背景，效果最佳 |
| `isnet-animal` | 动物专用 | 宠物、动物照片 |
| `sam` | Segment Anything | 最高精度，通用 |

### 基础抠图

```bash
# 默认 u2net 模型
python "{SKILL_DIR}/scripts/image_processor.py" remove-bg input.jpg output.png

# 输出格式建议用 PNG（支持透明背景）
```

### 高精度抠图（推荐）

```bash
# 使用 isnet-general-use 模型 + 边缘精细化
python "{SKILL_DIR}/scripts/image_processor.py" remove-bg input.jpg output.png \
  --model isnet-general-use \
  --refine-edges
```

### 人像抠图

```bash
python "{SKILL_DIR}/scripts/image_processor.py" remove-bg photo.jpg output.png \
  --model u2net_human_seg
```

### Alpha Matting 后处理

适用于头发、毛发等复杂边缘：

```bash
python "{SKILL_DIR}/scripts/image_processor.py" remove-bg input.jpg output.png \
  --alpha-matting \
  --fg-threshold 240 \
  --bg-threshold 10
```

---

## 2. 裁切

### 手动裁切

```bash
# 指定裁切框 (left top right bottom)
python "{SKILL_DIR}/scripts/image_processor.py" crop input.jpg output.jpg \
  --box 100 100 500 500
```

### 中心裁切

```bash
# 从中心裁切 300x300
python "{SKILL_DIR}/scripts/image_processor.py" crop input.jpg output.jpg \
  --width 300 --height 300 --center-crop
```

### 智能裁切

自动移除空白边框：

```bash
python "{SKILL_DIR}/scripts/image_processor.py" crop input.jpg output.jpg \
  --smart-crop
```

---

## 3. 缩放

### 按尺寸缩放

```bash
# 指定宽度，保持宽高比
python "{SKILL_DIR}/scripts/image_processor.py" resize input.jpg output.jpg \
  --width 800

# 指定宽高
python "{SKILL_DIR}/scripts/image_processor.py" resize input.jpg output.jpg \
  --width 800 --height 600

# 不保持宽高比
python "{SKILL_DIR}/scripts/image_processor.py" resize input.jpg output.jpg \
  --width 800 --height 600 --no-keep-ratio
```

### 按比例缩放

```bash
# 缩小到 50%
python "{SKILL_DIR}/scripts/image_processor.py" resize input.jpg output.jpg \
  --scale 0.5

# 放大两倍
python "{SKILL_DIR}/scripts/image_processor.py" resize input.jpg output.jpg \
  --scale 2.0
```

---

## 4. 滤镜

### 可用滤镜

| 滤镜 | 说明 |
|------|------|
| `blur` | 高斯模糊 |
| `sharpen` | 锐化 |
| `edge_enhance` | 边缘增强 |
| `emboss` | 浮雕 |
| `grayscale` | 灰度 |
| `sepia` | 复古/怀旧 |
| `contrast` | 对比度 |
| `brightness` | 亮度 |
| `saturation` | 饱和度 |
| `invert` | 反色 |
| `shadow_lift` | **逐像素暗部提升** |

### 使用示例

```bash
# 灰度
python "{SKILL_DIR}/scripts/image_processor.py" filter input.jpg output.jpg \
  --filter-name grayscale

# 增强对比度
python "{SKILL_DIR}/scripts/image_processor.py" filter input.jpg output.jpg \
  --filter-name contrast --intensity 1.5

# 模糊
python "{SKILL_DIR}/scripts/image_processor.py" filter input.jpg output.jpg \
  --filter-name blur --intensity 2.0
```

---

## 5. 暗部提升（逐像素智能提亮）

### 核心能力

针对图像暗部区域进行**逐像素智能亮度提升**，保留高光区域，增强画面层次感。

**技术原理：**
1. 逐像素分析亮度值（使用 BT.601 亮度公式）
2. 对暗部像素应用非线性提亮曲线
3. 保护高光区域不过曝
4. 保持色彩比例，避免偏色

**适用场景：**
- 逆光照片修正
- 夜景/暗光摄影后期
- 欠曝照片修复
- 室内光线不足的照片

### 预设参数

| 预设 | 暗部阈值 | 提升强度 | 适用场景 |
|------|---------|---------|----------|
| `subtle` | 0.25 | 0.15 | 轻微提升，自然效果，适合人像 |
| `moderate` | 0.30 | 0.30 | 中等提升，平衡效果，通用场景（默认） |
| `strong` | 0.35 | 0.45 | 强力提升，适合逆光照片、夜景 |
| `rescue` | 0.40 | 0.60 | 极限拯救，适合严重欠曝照片 |

### 使用示例

```bash
# 使用预设（推荐）
python "{SKILL_DIR}/scripts/shadow_lift.py" single input.jpg output.jpg --preset moderate

# 逆光照片 - 强力提升
python "{SKILL_DIR}/scripts/shadow_lift.py" single backlight.jpg output.jpg --preset strong

# 严重欠曝 - 极限拯救
python "{SKILL_DIR}/scripts/shadow_lift.py" single dark.jpg output.jpg --preset rescue

# 自定义参数
python "{SKILL_DIR}/scripts/shadow_lift.py" single input.jpg output.jpg \
  --threshold 0.35 --lift 0.5 --softness 0.25

# 通过 filter 命令使用
python "{SKILL_DIR}/scripts/image_processor.py" filter input.jpg output.jpg \
  --filter-name shadow_lift --shadow-preset strong

# 批量处理
python "{SKILL_DIR}/scripts/shadow_lift.py" batch ./input ./output --preset moderate
```

### 参数说明

| 参数 | 范围 | 说明 |
|------|------|------|
| `--threshold` | 0.0-1.0 | 暗部阈值，低于此值的像素被视为暗部 |
| `--lift` | 0.0-1.0 | 提升强度，值越大提升越多 |
| `--softness` | 0.0-0.5 | 过渡柔化，值越大过渡越平滑 |

### 独立脚本

暗部提升功能同时提供独立脚本 `shadow_lift.py`，支持更多控制选项：

```bash
# 列出所有预设
python "{SKILL_DIR}/scripts/shadow_lift.py" list

# 单图处理
python "{SKILL_DIR}/scripts/shadow_lift.py" single <input> <output> [--preset <name>]

# 批量处理
python "{SKILL_DIR}/scripts/shadow_lift.py" batch <input_dir> <output_dir> [--preset <name>]
```

---

## 6. 菜品智能调色（餐饮图片专用）

### 核心能力

针对餐饮菜品照片进行**差异化智能调色**，根据文件名关键词自动识别菜品品类，自动应用对应调色参数。

支持 **11 个菜品品类**，每个品类有独立参数配置（亮度/对比度/饱和度/锐化/色温），适合批量处理。

> 💡 **为什么按文件名分类？** 不同菜品需要完全不同的调色风格：刺身需要清冷高级感，天妇罗需要金黄酥脆，中式热菜需要浓郁油亮——这套系统自动识别，自动匹配参数。

### 11 个菜品品类一览

| 品类 | 风格 | 典型效果 |
|------|------|---------|
| 刺身 | 清冷高级 | 冰鲜感、鱼肉纹理清晰、高锐化 |
| 天妇罗 | 金黄酥脆 | 金黄色泽、酥脆质感 |
| 烧鸟烤物 | 炭火烟火 | 炭火暖色调、焦香感 |
| 鹅肝法式 | 奢华高级 | 暗调、高对比、质感细腻 |
| 牛排西式 | 肉质纹理 | 大理石纹路清晰、超高锐化 |
| 中式热菜 | 浓郁油亮 | 色泽红亮、食欲感 |
| 饮品甜品 | 清新透亮 | 高饱和、清新透亮 |
| 沙拉蔬菜 | 新鲜健康 | 绿色新鲜、微冷调 |
| 低温料理 | 精致粉嫩 | 低饱和、粉嫩、高级感 |
| 套餐拼盘 | 丰富诱人 | 整体均衡、诱人 |
| 默认/通用 | 自然增强 | 通用提升、自然不夸张 |

### 参数说明

| 参数 | 范围 | 说明 |
|------|------|------|
| `brightness` | 0.5-2.0 | 亮度，1.0=原图，>1变亮，<1变暗 |
| `contrast` | 0.5-2.0 | 对比度，>1增强对比，<1降低对比 |
| `saturation` | 0.0-2.0 | 饱和度，>1更鲜艳，<1更淡雅 |
| `sharpness` | 0.0-2.0 | 锐化，>1边缘更清晰 |
| `color_temp` | -20 ~ +20 | 色温，正值偏暖(黄)，负值偏冷(蓝) |

### 🎯 关键原则：前景/背景分离策略

⚠️ **重要：** 修图时**不能一概而论**，需要针对图片的不同区域采用不同的处理策略。

#### 问题案例：肉串修图

**用户反馈：**
> "红色背景的烤肉效果不错，可是红色背景太艳了有一点过曝，烤肉的效果不错，把背景改一改背景不要太艳"

**问题分析：**
- 前景（烤肉）：需要强暖色（warmth=15）+ 高饱和（saturation=1.20）来增强食欲
- 背景（红色桌面）：本身已经是强暖色高饱和，再增强就过曝
- **错误做法**：对整个图片应用统一参数 → 背景过艳过曝
- **正确做法**：前景和背景分离，应用不同参数

#### 解决方案

**方法1：降低全图饱和度和暖色（简单但效果一般）**
```python
# 肉串烧烤类参数调整（v4修复版）
'肉串烧烤': {
    'saturation': 1.10,  # 降低饱和度（1.20→1.10）防止红色过艳
    'warmth': 12,         # 降低暖色（15→12）
    'red_protect': True,   # 启用红色背景保护
}
```

**方法2：逐像素检测红色背景并单独处理（效果最佳）**
```python
def protect_red_bg(img):
    """检测红色背景区域并降低亮度/饱和度"""
    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b = pixels[x, y]
            # 检测红色背景: R高且R>G且R>B
            if r > 180 and r > g + 30 and r > b + 30:
                # 降低红色亮度，防止过曝
                pixels[x, y] = (
                    min(255, int(r * 0.85)),
                    min(255, int(g * 1.05)),
                    min(255, int(b * 1.05))
                )
    return img
```

#### 通用原则

1. **分析图片结构**：识别前景（主体）和背景
2. **分别制定策略**：
   - 前景（食物）：增强食欲（暖色、饱和、锐化）
   - 背景（桌面/环境）：避免过艳，保持协调
3. **避免一刀切**：不要对整个图片应用统一参数
4. **检测特殊区域**：
   - 红色背景 → 降低R通道，防止过曝
   - 高光区域 → 压低亮度，保留细节
   - 暗部区域 → 提升亮度，增强层次

#### 未来计划

- [ ] 支持AI前景/背景分离（U2-Net + 区域检测）
- [ ] 支持用户手动指定前景区域（mask输入）
- [ ] 为不同区域提供独立的参数配置文件

### 单图修图

```bash
# 自动识别品类（根据文件名）
python "{SKILL_DIR}/scripts/food_retouch.py" single input.jpg output.jpg

# 指定品类（忽略文件名识别）
python "{SKILL_DIR}/scripts/food_retouch.py" single input.jpg output.jpg \
  --category 天妇罗

# 自定义参数（完全覆盖品类参数）
python "{SKILL_DIR}/scripts/food_retouch.py" single input.jpg output.jpg \
  --brightness 1.05 --contrast 1.15 --saturation 1.2 --sharpness 1.4 --color-temp 12
```

### 批量修图

```bash
# 批量处理（按文件名自动识别品类）
python "{SKILL_DIR}/scripts/food_retouch.py" batch \
  "C:\Users\V8-333\Desktop\p图" \
  "C:\Users\V8-333\Desktop\p图\智能精修"

# 输出说明：
# - 自动创建输出目录
# - 输出文件名：原名 + _精修.jpg
# - 自动生成 _retouch_log.json 处理日志
# - 支持 .jpg / .jpeg / .png
```

**批量处理输出示例：**

```
[1/50] OK    | 刺身     | 清冷高级 | 三文鱼刺身.jpg
[2/50] OK    | 天妇罗   | 金黄酥脆 | 炸虾天妇罗.jpg
[3/50] OK    | 中式热菜 | 浓郁油亮 | 红烧肉.jpg
[4/50] OK    | 默认     | 通用增强 | IMG_001.jpg
```

### 品类关键词参考

| 品类 | 匹配关键词 |
|------|-----------|
| 刺身 | 刺身、三文鱼、甜虾、金枪鱼、赤身、中脂、大脂 |
| 天妇罗 | 天妇罗、炸猪排 |
| 烧鸟烤物 | 烧鸟、烤鸡、烤肉、烤凤尾、烤鸡翅、烤鸡肉丸 |
| 鹅肝法式 | 鹅肝、法式贝柱、鹅肝寿司 |
| 牛排西式 | 牛排、肉眼、西冷、牛仔骨、和牛 |
| 中式热菜 | 红烧、辣子鸡、口水鸡、爆炒、炒饭、鲍汁、咖喱 |
| 饮品甜品 | 柠檬茶、咖啡、拿铁、蛋奶冻 |
| 沙拉蔬菜 | 蔬菜色拉、西兰花、芥兰苗 |
| 低温料理 | 低温胸肉茗荷 |
| 套餐拼盘 | 俯拍、套餐、肥牛饭 |

> 💡 **技巧：** 把文件命名为 `[品类关键词]+菜品名.jpg`，如 `三文鱼刺身.jpg`、`炸虾天妇罗.jpg`、`红烧肉.jpg`，系统会自动识别品类。

### 列出所有品类

```bash
python "{SKILL_DIR}/scripts/food_retouch.py" list
```

### 技术原理

- **色温调整**：通过分离 RGB 通道分别调整实现，无需额外库
- **处理顺序**：亮度 → 对比度 → 饱和度 → 色温 → 锐化
- **批量效率**：纯 Pillow 实现，无需 GPU，单机可处理数百张
- **日志输出**：每批次自动生成 `_retouch_log.json`，包含分类统计和处理结果

---

## 7. 水印

### 文字水印

```bash
# 右下角水印
python "{SKILL_DIR}/scripts/image_processor.py" watermark input.jpg output.jpg \
  --text "版权所有"

# 指定位置
python "{SKILL_DIR}/scripts/image_processor.py" watermark input.jpg output.jpg \
  --text "机密" --position center

# 平铺水印（防盗图）
python "{SKILL_DIR}/scripts/image_processor.py" watermark input.jpg output.jpg \
  --text "版权所有" --tile --angle 45 --opacity 0.3
```

### 图片水印

```bash
python "{SKILL_DIR}/scripts/image_processor.py" watermark input.jpg output.jpg \
  --image logo.png --position bottom-right --opacity 0.7
```

### 水印位置

- `top-left` - 左上角
- `top-right` - 右上角
- `bottom-left` - 左下角
- `bottom-right` - 右下角（默认）
- `center` - 居中

---

## 8. 格式转换

```bash
# PNG 转 JPG
python "{SKILL_DIR}/scripts/image_processor.py" convert input.png output.jpg \
  --quality 90

# JPG 转 PNG
python "{SKILL_DIR}/scripts/image_processor.py" convert input.jpg output.png

# 转 WEBP
python "{SKILL_DIR}/scripts/image_processor.py" convert input.png output.webp \
  --quality 85
```

---

## 9. 批量处理

```bash
# 批量缩放到宽度 800
python "{SKILL_DIR}/scripts/image_processor.py" batch ./input ./output \
  --operations '[{"action": "resize", "width": 800}]'

# 批量抠图
python "{SKILL_DIR}/scripts/image_processor.py" batch ./input ./output \
  --operations '[{"action": "remove-bg", "model": "u2net"}]'

# 批量处理：缩放 + 水印
python "{SKILL_DIR}/scripts/image_processor.py" batch ./input ./output \
  --operations '[{"action": "resize", "width": 800}, {"action": "watermark", "text": "版权所有"}]'
```

---

## 常见场景

### 证件照抠图换背景

```bash
# 1. 抠图
python "{SKILL_DIR}/scripts/image_processor.py" remove-bg photo.jpg photo_nobg.png \
  --model u2net_human_seg

# 2. 用 Pillow 合成新背景（蓝色）
python -c "
from PIL import Image
img = Image.open('photo_nobg.png').convert('RGBA')
bg = Image.new('RGB', img.size, (0, 0, 255))  # 蓝色背景
bg.paste(img, mask=img.split()[3])
bg.save('photo_blue.jpg', 'JPEG', quality=95)
"
```

### 商品图处理

```bash
# 高精度抠图
python "{SKILL_DIR}/scripts/image_processor.py" remove-bg product.jpg product.png \
  --model isnet-general-use --refine-edges

# 缩放到统一尺寸
python "{SKILL_DIR}/scripts/image_processor.py" resize product.png product_800.png \
  --width 800
```

### 批量处理电商图片

```bash
python "{SKILL_DIR}/scripts/image_processor.py" batch ./raw ./processed \
  --operations '[
    {"action": "remove-bg", "model": "isnet-general-use"},
    {"action": "resize", "width": 800},
    {"action": "watermark", "text": "店铺名", "opacity": 0.3, "tile": true}
  ]'
```

---

## 技术说明

### 依赖库

| 库 | 用途 |
|---|------|
| Pillow | 基础图片处理（裁切、缩放、滤镜、水印） |
| rembg | AI 抠图（U2-Net、IS-Net、SAM 模型） |
| pymatting | Alpha matting 边缘精细化 |
| onnxruntime | 模型推理运行时 |

### 模型下载

首次使用时，rembg 会自动下载模型到 `~/.u2net/` 目录（约 40-180MB/模型）。

如果下载失败，可以手动下载：
- u2net: https://github.com/danielgatis/rembg#models

### GPU 加速

安装 `onnxruntime-gpu` 可启用 GPU 加速：

```bash
pip uninstall onnxruntime
pip install onnxruntime-gpu
```

---

## 错误排查

| 错误 | 解决方案 |
|------|---------|
| `rembg 未安装` | `pip install rembg onnxruntime` |
| `模型下载失败` | 检查网络，或手动下载模型文件 |
| `内存不足` | 使用轻量模型 `u2netp`，或缩小图片尺寸 |
| `抠图边缘粗糙` | 使用 `--refine-edges` 或 `--alpha-matting` |
| `Windows 编码问题` | 确保文件路径不含中文，或使用 UTF-8 编码 |
