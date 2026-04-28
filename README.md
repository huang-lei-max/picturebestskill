# 🖼️ PictureBestSkill

<div align="center">

**终极图片处理工具 - AI 抠图、智能调色、批量处理一站式解决方案**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![OpenClaw Skill](https://img.shields.io/badge/OpenClaw-Skill-green.svg)](https://clawhub.com)

</div>

---

## ✨ 核心特性

### 🎨 AI 抠图
- **7+ AI 模型**：u2net、isnet、sam 等多种模型可选
- **场景专用模型**：人像（u2net_human_seg）、服装（u2net_cloth_seg）、动物（isnet-animal）
- **边缘精细化**：支持 Alpha Matting 后处理，边缘更自然
- **BiRefNet 支持**：最新高精度抠图模型

### 🍽️ 菜品智能调色（独家功能）
- **11 个品类自动识别**：刺身、天妇罗、烧鸟、牛排、中式热菜等
- **差异化调色策略**：每个品类独立参数配置
- **前景/背景分离**：智能检测红色背景防止过曝
- **批量处理**：自动识别文件名分类，一次处理数百张

### 🌙 暗部提升
- **逐像素智能提亮**：保留高光，只提亮暗部
- **4 种预设**：subtle、moderate、strong、rescue
- **适用场景**：逆光照片、夜景、欠曝修复

### 🛠️ 完整工具链
- **裁切**：手动裁切、中心裁切、智能裁切
- **缩放**：按尺寸、按比例，保持宽高比
- **滤镜**：10 种滤镜效果（模糊、锐化、复古、灰度等）
- **水印**：文字/图片水印，支持平铺防盗图
- **格式转换**：PNG/JPG/WEBP/GIF 互转
- **批量处理**：多图批量操作，支持链式处理

---

## 📦 安装

### 1. 安装依赖

```bash
pip install Pillow rembg pymatting onnxruntime
```

GPU 加速（可选）：
```bash
pip install onnxruntime-gpu
```

### 2. 下载 Skill

#### 方式一：Git Clone
```bash
git clone https://github.com/yourusername/picturebestskill.git
```

#### 方式二：ClawHub 安装（推荐）
```bash
clawhub install picturebestskill
```

### 3. 配置到 OpenClaw

将 skill 目录放到 `~/.qclaw/skills/` 或 `~/.agents/skills/` 目录下。

---

## 🚀 快速开始

### AI 抠图

```bash
# 基础抠图
python scripts/image_processor.py remove-bg input.jpg output.png

# 人像抠图
python scripts/image_processor.py remove-bg photo.jpg output.png \
  --model u2net_human_seg

# 高精度抠图 + 边缘精细化
python scripts/image_processor.py remove-bg input.jpg output.png \
  --model isnet-general-use --refine-edges
```

### 菜品智能调色

```bash
# 单图处理（自动识别品类）
python scripts/food_retouch.py single 三文鱼刺身.jpg output.jpg

# 批量处理
python scripts/food_retouch.py batch ./input ./output

# 指定品类
python scripts/food_retouch.py single input.jpg output.jpg --category 天妇罗
```

### 暗部提升

```bash
# 使用预设
python scripts/shadow_lift.py single input.jpg output.jpg --preset strong

# 批量处理
python scripts/shadow_lift.py batch ./input ./output --preset moderate
```

### 批量处理

```bash
# 批量抠图 + 缩放 + 水印
python scripts/image_processor.py batch ./input ./output \
  --operations '[
    {"action": "remove-bg", "model": "isnet-general-use"},
    {"action": "resize", "width": 800},
    {"action": "watermark", "text": "版权所有", "opacity": 0.3}
  ]'
```

---

## 📖 功能详解

### 🎯 支持的 AI 抠图模型

| 模型 | 说明 | 适用场景 |
|------|------|---------|
| `u2net` | 通用模型（默认） | 大多数场景，效果均衡 |
| `u2netp` | 轻量版 | 简单背景，速度快 |
| `u2net_human_seg` | 人像专用 | 人物照片，证件照 |
| `u2net_cloth_seg` | 服装专用 | 服装、商品 |
| `isnet-general-use` | 高精度通用 | 复杂背景，效果最佳 |
| `isnet-animal` | 动物专用 | 宠物、动物照片 |
| `sam` | Segment Anything | 最高精度，通用 |

### 🍽️ 菜品调色品类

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

### 🌙 暗部提升预设

| 预设 | 暗部阈值 | 提升强度 | 适用场景 |
|------|---------|---------|----------|
| `subtle` | 0.25 | 0.15 | 轻微提升，自然效果，适合人像 |
| `moderate` | 0.30 | 0.30 | 中等提升，平衡效果，通用场景（默认） |
| `strong` | 0.35 | 0.45 | 强力提升，适合逆光照片、夜景 |
| `rescue` | 0.40 | 0.60 | 极限拯救，适合严重欠曝照片 |

---

## 🎯 使用场景

### 电商图片处理
- 商品抠图换背景
- 批量添加水印
- 统一尺寸输出

### 餐饮行业
- 菜品照片智能调色
- 批量处理菜单图片
- 自动识别菜品分类

### 摄影后期
- 逆光照片修复
- 夜景增强
- 人像抠图换背景

### 证件照处理
- 自动抠图
- 换背景色
- 批量处理

---

## 🔧 技术栈

| 库 | 用途 |
|---|------|
| Pillow | 基础图片处理（裁切、缩放、滤镜、水印） |
| rembg | AI 抠图（U2-Net、IS-Net、SAM 模型） |
| pymatting | Alpha matting 边缘精细化 |
| onnxruntime | 模型推理运行时 |

---

## 📝 文件结构

```
picturebestskill/
├── SKILL.md                    # OpenClaw Skill 定义文件
├── scripts/                    # Python 脚本
│   ├── image_processor.py      # 核心图片处理脚本
│   ├── food_retouch.py         # 菜品智能调色脚本
│   ├── shadow_lift.py          # 暗部提升脚本
│   └── remove_bg_birefnet.py   # BiRefNet 抠图脚本
└── README.md                   # 本文件
```

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 🙏 致谢

- [rembg](https://github.com/danielgatis/rembg) - AI 抠图核心库
- [Pillow](https://python-pillow.org/) - Python 图片处理库
- [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) - 高精度抠图模型

---

## 📮 联系方式

- GitHub Issues: [提交问题](https://github.com/yourusername/picturebestskill/issues)
- ClawHub: [picturebestskill](https://clawhub.com/skills/picturebestskill)

---

<div align="center">

**⭐ 如果这个项目对你有帮助，请给一个 Star！⭐**

Made with ❤️ by [Your Name]

</div>
