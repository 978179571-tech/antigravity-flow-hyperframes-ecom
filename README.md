# Antigravity Flow + HyperFrames 通用电商短视频流水线

一套**完全通用、不预设垂直品类**的 Antigravity 原生 **9:16（1080×1920）** 高定电商短视频生产 Plugin（支持 **Windows** 与 **macOS / Linux** 跨设备开箱复用）。

核心理念：**「真实生活场景、产品光束出场与 3D/微距镜头交给 Google Flow（先图后动），零乱码中文排版、局部视觉标注、智能分流字幕、速度匹配转场与商业响度母带交给 HyperFrames + 本地音视频引擎」**。

---

## 核心特性

- **完全通用电商模板**：不绑定任何单一行业风格或色板，每条新片固定先走 **2–3 轮深度对齐（Gate 0）**，按真实产品素材现场定制视觉美学与节奏。
- **双门控省钱防翻车**：
  - **Gate 0**：深度对齐后审定「极简纯台词表 + 逐拍混合分镜 + Google Flow 积分上限」；
  - **Gate 1**：先用 **`Nano Banana 2.1`（0 积分）** 生成首帧定妆图、原料/卖点微距图与同底色尾屏棚拍图，拼联系表视觉把关通过后，再全自动生成视频并合成交付。
- **高性价比视频策略与严格防错红线**：
  - 默认锁定 **`Omni 1.1 Flash`（720p · 4s / 6s / 8s 按需选时长）**，下线或不可用时立即暂停汇报并等用户确认后再切模型；
  - 内置**防吃盖参考图挂载规则**、**FFmpeg 光流慢镜防侧面乱码截段术**、**`drawgrid` 网格实测像素坐标**、**Smart Split 智能字幕分流**及 **12 宫格成片终版自检**。
- **内置 JSON 驱动商业音频母带器**：支持 `edge-tts` 配音 + 静音裁切 + `faster-whisper` 毫秒级字时间戳，以及 **3 种内置情绪 BGM 预设**（`luxury_tech` / `warm_lifestyle` / `energetic_promo`）+ **外挂自定义音乐** + **6 类卡点 SFX** + RMS 人声自动闪避 + `-14 LUFS` 响度母带。

---

## 工作流总览

```mermaid
flowchart TD
    A["素材读尽与事实锁定"] --> B["Gate 0：固定 2-3 轮深度对齐<br/>审定纯台词 + 混合分镜 + 积分上限"]
    B --> C["edge-tts 配音 + faster-whisper<br/>生成毫秒级字时间戳"]
    C --> D["Gate 1：Nano Banana 2.1 (0积分)<br/>生成首帧 / 微距卖点图 / 同底尾屏"]
    D -->|不满意 0积分重抽| D
    D -->|用户确认通过| E["Omni 1.1 Flash 720p (4/6/8s)<br/>批量生视频 + 0积分下载"]
    E --> F["FFmpeg 抽帧质检 / 去黑边<br/>统一调色 / 光流防乱码截段 / drawgrid测距"]
    F --> G["JSON 驱动混音母带<br/>自动闪避 BGM + 6类SFX + -14 LUFS"]
    G --> H["HyperFrames 工程编排<br/>智能分流字幕 + 速度匹配转场"]
    H --> I["串行前检 check + 全拍 snapshot<br/>有瑕必改后再渲染"]
    I --> J["高码率渲染 MP4 + 抽12宫格终检图<br/>交付 5 件套与积分明细"]
```

---

## 新设备 3 分钟快速启用

### 1. 前置基础环境（首次安装一次）
| 依赖 | 要求 | 说明 |
| :--- | :--- | :--- |
| **Antigravity** | 最新桌面版 / CLI | 宿主运行环境 |
| **Google Flow 插件** | [`WeZZard/antigravity-flow`](https://github.com/WeZZard/antigravity-flow) | 负责内置浏览器操作 `https://flow.google.com/`（首次使用需在内置浏览器登录一次） |
| **Node.js** | `>= 22.19` | 驱动 `npx -y hyperframes` 渲染引擎 |
| **FFmpeg** | `>= 7.x`（推荐 `9.x`） | 加入系统 `PATH`，用于调色、光流慢镜、抽帧与 `-14 LUFS` 母带 |
| **Python** | `3.10 – 3.12` | 运行配音、词级对齐与音频母带脚本 |
| **中文字体** | 思源黑体 `NotoSansSC-VF.ttf`（或系统黑体） | 推荐安装开源无版权 [Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC) |

### 2. 克隆仓库并一键初始化

#### Windows（PowerShell）
```powershell
git clone https://github.com/978179571-tech/antigravity-flow-hyperframes-ecom.git
cd antigravity-flow-hyperframes-ecom

# 创建 .venv、安装 Python 依赖、体检环境，并将插件安装到 ~/.gemini/config/plugins/
.\scripts\setup.ps1 -InstallPlugin
```
> 若只需配置虚拟环境与体检（不重复安装到 `~/.gemini/config/plugins/`），直接运行 `.\scripts\setup.ps1`。

#### macOS / Linux（Bash / Zsh）
```bash
git clone https://github.com/978179571-tech/antigravity-flow-hyperframes-ecom.git
cd antigravity-flow-hyperframes-ecom

# 创建 .venv、安装 Python 依赖、体检环境，并将插件安装到 ~/.gemini/config/plugins/
bash ./scripts/setup.sh --install-plugin
```

### 3. 配套推荐技能（可选，强烈建议同步安装）
- 运行 `npx -y hyperframes skills update`（Windows PowerShell 下用 `cmd /c "npx -y hyperframes skills update"`）补齐 HyperFrames 动效与字幕规范技能。

---

## 3 组即拷即用的开单 Prompt

在新开 Antigravity 对话中直接点名 Skill 名称触发，避免与其他视频技能路由冲突：

1. **全新产品开单（完整 Gate 0 → Gate 1 → 自动出片）**
   > 用 `antigravity-flow-hyperframes-ecom` 给这个产品做一条 9:16 电商短视频，素材目录在 `<你的产品文件夹路径>`。请先按 Gate 0 流程和我深度对齐 2–3 轮需求，再输出台词、分镜与积分预算。

2. **已有产品换一种风格重做**
   > 用 `antigravity-flow-hyperframes-ecom` 基于 `<素材目录路径>` 重新规划一版【温暖生活种草风 / 快剪高转化带货风】的 9:16 短视频，不要沿用旧版排版，先按 Gate 0 和我重新对齐风格、台词和分镜。

3. **基于现有 HyperFrames 工程局部精修（不重新花 Flow 积分）**
   > 打开 `<你的工程目录>/hf_project`，按 `antigravity-flow-hyperframes-ecom` 规范帮我修改第 X 拍的排版/字号/配乐（BGM 可指定本地 `.mp3/.wav` 路径），快照核验无误后重新渲染成片与 12 宫格终检图。

---

## 内置脚本独立 CLI 用法

本仓库的两个 Python 脚本也可独立调用，参考 [`examples/`](examples/) 中的脱敏示例配置：

### 1. 分拍配音 + `faster-whisper` 毫秒级字时间戳
```bash
python skills/antigravity-flow-hyperframes-ecom/scripts/build_vo_timeline.py \
  --shots examples/shots.example.json \
  --out-dir ./work_demo \
  --voice zh-CN-XiaoxiaoNeural \
  --rate "+10%"
```

### 2. JSON 驱动商业音频混音与 `-14 LUFS` 响度母带
```bash
# 使用内置 3 种情绪 BGM 之一（luxury_tech | warm_lifestyle | energetic_promo | none）
python skills/antigravity-flow-hyperframes-ecom/scripts/build_audio_mix.py \
  --vo ./work_demo/audio/master_vo.wav \
  --events examples/sfx_events.example.json \
  --bgm-preset luxury_tech \
  --out ./work_demo/audio/master_mix.wav

# 或外挂自定义外部音乐文件（自动循环/裁切、淡入淡出与 RMS 人声闪避）
python skills/antigravity-flow-hyperframes-ecom/scripts/build_audio_mix.py \
  --vo ./work_demo/audio/master_vo.wav \
  --events examples/sfx_events.example.json \
  --bgm-file ./my_bgm.mp3 \
  --out ./work_demo/audio/master_mix.wav
```

支持通过环境变量覆盖默认路径（跨设备免改文档）：
- `AGY_ECOM_PYTHON`：指定自定义 Python 解释器路径
- `AGY_ECOM_FONT`：指定自定义中文字体 `.ttf` / `.otf` 路径

---

## 目录结构

```text
antigravity-flow-hyperframes-ecom/
├── plugin.json                                     # Antigravity 标准 Plugin 清单
├── assets/logo.svg                                 # 256×256 插件图标
├── skills/antigravity-flow-hyperframes-ecom/
│   ├── SKILL.md                                    # 跨平台核心工作流与防错规范
│   └── scripts/
│       ├── build_vo_timeline.py                    # 配音 + 静音裁切 + 毫秒时间轴
│       └── build_audio_mix.py                      # 商业自动闪避混音与 -14 LUFS 母带
├── scripts/
│   ├── setup.ps1                                   # Windows 一键初始化脚本
│   └── setup.sh                                    # macOS / Linux 一键初始化脚本
├── examples/
│   ├── shots.example.json                          # 通用商品分镜 JSON 示例
│   └── sfx_events.example.json                     # 6 类卡点音效 JSON 示例
├── requirements.txt                                # Python 依赖清单
├── LICENSE                                         # MIT License
└── README.md
```

## 开源协议

基于 [MIT License](LICENSE) 开源。
