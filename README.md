# Antigravity Flow + HyperFrames 通用电商短视频流水线（v2.2）

一套**完全通用、不预设垂直品类**的 Antigravity 原生 **9:16（1080×1920）/ 3:4（1080×1440）** 高定电商短视频生产 Plugin（支持 **Windows** 与 **macOS / Linux** 跨设备开箱复用）。

核心理念：**「真实生活场景、产品出场与微距/3D 动效镜头交给 Google Flow（先图后动 · 多参考图精准锁包装），零乱码中文排版、局部视觉标注、智能分流字幕、速度匹配转场与商业响度母带交给 HyperFrames + 本地音视频引擎」**。

---

## 核心特性（v2.2）

- **完全通用电商模板 & 多画幅支持**：不绑定任何单一行业风格或色板，支持 **`9:16` 与 `3:4`**（`3:4` 成片在 `9:16` 首帧中预留居中安全区，后期无损裁切不拉伸）。
- **四节点严格门控（节点 A → B → C → D）**：
  - **节点 A（开拍总表 · 纯文本对齐）**：读尽素材锁定事实，纯文本深度对齐（避免弹窗打断），确认「极简纯台词表 + 纯中文生图与秒级分段生视频提示词 + 参考图挂载顺序 + 最短够用秒数 + 积分预算」；
  - **节点 B（0 积分首帧验收）**：用 **`Nano Banana 2.1` + `Thinking: High`（0 credits）** 生成纯中文高定首帧并下载 `1K Original size` 拼联系表把关；
  - **节点 C（整批自动顺跑 · 路线 B）**：采用 **`Video → Ingredients`（多参考图生视频）** + **`Omni 1.2 Flash`（720p · 4s/6s · x1）**，默认参考图 1 = 审定首帧、参考图 2~N = 高清多角度/手持产品原图，默认下载 **`1080p Upscaled`（0 credits）**；下线或不可用即暂停汇报报价，严禁静默降级；
  - **节点 D（原片抽帧验收）**：务实核验核心字 100% 清晰零错字（`6~8px` 极小说明字允许自然柔和无刺眼伪字）；**严禁静态图扫光兜底**，不达标定向重抽（单镜最多自动重抽 2 次，满 2 次暂停对比拍板），全部原片经确认后再进调色、混音与 HyperFrames 合成。
- **内置 JSON 驱动商业音频母带器**：支持 `edge-tts` 配音 + 静音裁切 + `faster-whisper` 毫秒级字时间戳，以及 **3 种内置情绪 BGM 预设**（`luxury_tech` / `warm_lifestyle` / `energetic_promo`）+ **外挂自定义音乐** + **6 类卡点 SFX** + RMS 人声自动闪避 + `-14 LUFS` 响度母带。

---

## 工作流总览

```mermaid
flowchart TD
    A["素材读尽与事实锁定"] --> B["节点 A：纯文本深度对齐<br/>审定纯台词 + 纯中文提示词总表 + 挂图顺序 + 预算"]
    B --> C["edge-tts 配音 + faster-whisper<br/>生成毫秒级字时间戳"]
    C --> D["节点 B：Nano Banana 2.1 Thinking:High (0积分)<br/>生成 9:16 首帧（3:4 留居中安全区）并拼表验收"]
    D -->|不满意 0积分重抽| D
    D -->|用户确认通过| E["节点 C：整批自动顺跑 Video→Ingredients<br/>Omni 1.2 Flash 720p (4s/6s) · 参考图1=首帧, 2~N=原图"]
    E --> F["节点 D：FFmpeg 抽帧放大务实质检<br/>不达标定向重抽(最多2次, 禁静态图兜底) → 原片验收"]
    F -->|满2次仍不达标| F
    F -->|原片确认通过| G["去黑边统一调色裁切 + drawgrid 测距<br/>+ JSON 驱动自动闪避 BGM / 6类SFX / -14 LUFS 母带"]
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
| **FFmpeg** | `>= 7.x`（推荐 `9.x`） | 加入系统 `PATH`，用于调色、裁切、抽帧与 `-14 LUFS` 母带 |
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

1. **全新产品开单（完整 节点 A → B → C → D → 成片交付）**
   > 用 `antigravity-flow-hyperframes-ecom` 给这个产品做一条 9:16（或 3:4）电商短视频，素材目录在 `<你的产品文件夹路径>`。请先按节点 A 纯文本和我深度对齐需求，确认纯中文开拍总表与积分预算后再进 Flow。

2. **已有产品换一种风格重做**
   > 用 `antigravity-flow-hyperframes-ecom` 基于 `<素材目录路径>` 重新规划一版【温暖生活种草风 / 快剪高转化带货风】短视频，不要沿用旧版排版，先按节点 A 纯文本重新对齐风格、台词、纯中文提示词与分镜。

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
├── plugin.json                                     # Antigravity 标准 Plugin 清单 (v2.2.0)
├── assets/logo.svg                                 # 256×256 插件图标
├── skills/antigravity-flow-hyperframes-ecom/
│   ├── SKILL.md                                    # 跨平台核心工作流与防错规范 (v2.2)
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
