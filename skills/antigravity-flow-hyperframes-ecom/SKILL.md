---
name: antigravity-flow-hyperframes-ecom
description: >-
  Universal cross-platform (Windows & macOS/Linux) 9:16 e-commerce short-video production
  pipeline powered by Google Flow (WeZZard/antigravity-flow) + HyperFrames + edge-tts +
  faster-whisper word-level sync + JSON-driven audio mastering + FFmpeg. Category-agnostic
  and completely isolated from other local video skills/plugins. Use when creating high-craft
  9:16 commercial product short videos combining realistic AI live-action / hero product shots
  (Nano Banana 2.1 + Omni 1.1 Flash) with zero-garble motion graphics, visual callouts, smart
  captions, and mastered commercial sound design.
---

# Antigravity Flow + HyperFrames 通用电商短视频流水线（v2.1 · 跨平台便携版）

一套**完全通用、不预设垂直品类、支持 Windows 与 macOS/Linux 跨设备复用**的 Antigravity 原生 9:16（`1080×1920`）高定电商短视频生产 Skill。核心分工：**「真实生活场景、产品出场与微距/3D 动效镜头交给 Google Flow（先图后动），零乱码中文排版、局部视觉标注、智能分流字幕、速度匹配剪辑与响度母带交给 HyperFrames + 本地音视频管线」**。

> **严格独立运行边界**
> - 完全独立运行，严禁修改宿主环境中的任何其他视频技能或插件目录；
> - 严禁擅自将用户引导至第三方剪辑软件或 ChatCut（默认完全走 Antigravity 原生工具链）。

---

## 跨平台环境探测与避坑铁律

运行本 Skill 脚本时，按以下便携顺序自动探测依赖，不写死任何个人机器路径：

- **Node.js `>= 22.19`** & **FFmpeg `>= 7.x`（推荐 `9.x`）**（系统 `PATH` 可用）
- **HyperFrames CLI 执行差异**：
  - **Windows（PowerShell）**：默认 ExecutionPolicy 常拦截 `npx.ps1`，**所有 HyperFrames 命令必须经 `cmd /c "npx -y hyperframes ..."` 执行**；
  - **macOS / Linux**：直接执行 `npx -y hyperframes ...`。
- **严禁并行跑两个 `hyperframes` 命令**：`check`、`snapshot`、`render` 都会拉起本地 Chrome/GPU；**必须串行逐个执行**，避免争夺浏览器锁导致超时。
- **FFmpeg 9.x 抽帧语法**：`-vsync vfr` 已废弃；抽联系表统一用 `-fps_mode vfr` 或逐时间点 `-ss <t> -frames:v 1` + Pillow 拼宫格。
- **Python 音频/对齐解释器探测顺序**（需装有 `edge-tts`、`faster-whisper`、`numpy`、`Pillow`）：
  1. 环境变量 `AGY_ECOM_PYTHON`（若已配置）；
  2. 本插件/仓库根目录下的 `.venv/Scripts/python.exe`（Windows）或 `.venv/bin/python`（macOS/Linux）；
  3. 宿主已激活虚拟环境或系统 `python3` / `python`（确认可 `import edge_tts, faster_whisper, numpy, PIL`）。
- **无版权中文字体探测顺序**（拷贝至工程 `assets/fonts/` 并以 `@font-face` 加载）：
  1. 环境变量 `AGY_ECOM_FONT`；
  2. Windows：`C:\Windows\Fonts\NotoSansSC-VF.ttf`（首选）→ 系统黑体；
  3. macOS：`~/Library/Fonts/NotoSansSC-VF.ttf` → `/Library/Fonts/NotoSansSC-VF.ttf` → 系统苹方；
  4. Linux：`/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc` 或用户字体目录。
- **浏览器沙盒上传注意**：`browser_sandbox/uploads/` 在浏览器子代理回合退出后会自动清空，恢复上传前须重新拷贝**单段英文文件名**；若安全策略拦截自动 `setInputFiles`，引导用户在已打开的 Flow 项目弹窗手动点 `Upload media` 上传后无缝续跑。
- **协同插件/技能**：`antigravity-flow`（Google Flow 自动化）、`hyperframes`、`motion-doctrine`、`cut-the-curve`、`captions-overlay`、`gemini-frontend-design`。

---

## 双门控端到端工作流（固定深度对齐 → 0积分首帧把关 → 全自动出片）

### 阶段 0 / Gate 0：素材读尽 + 固定 2–3 轮深度对齐（确认后再花积分）
**无论用户首轮提供了多少信息，开新片前都必须先走完 2–3 轮结构化深度对齐**：
1. **素材事实锁定**：读取项目目录内全部实拍图、包装图、透明 PNG、卖点/参数表；锁定真实外观比例、配色、核心规格、包装文字与该品类对应的合规边界（绝不臆造未验证参数或违规宣称）。
2. **Round 1–2 深度导演对齐**（品类、风格、排版全部按本单自由定制，不套固定行业模板）：
   - 明确投放目标/时长/目标受众与核心卖点主线；
   - 对齐视觉风格、专属色板、节奏密度、是否需要痛点特效 / 直观机理或微距卖点展示 / 高定棚拍尾屏；
   - 对齐口播音色、语速（如 `+10%` 商业快节奏）、BGM 情绪预设（或用户外挂自定义音频路径）。
3. **Round 3 确认稿（Gate 0 放行条件）**：输出
   - **极简纯台词表**（附 TTS 读音改写与多音字/数字核对：如 `18g → 十八克`，字幕保持规范书写）；
   - **逐拍混合分镜表**（明确标出 Flow 镜头 vs HyperFrames 动效拍、每段 Flow 时长 `4s / 6s / 8s` 与是否先出首帧）；
   - **Google Flow 积分预算明细与总上限**。
   经用户明确确认后，进入制作阶段。

---

### 阶段 1：分拍配音与 `faster-whisper` 毫秒级时间轴
运行本 Skill 同目录 `scripts/build_vo_timeline.py`（自动按句合成 `edge-tts`、裁切首尾冗余静音、拼接 48kHz 立体声人声并用 `faster-whisper` 提取逐字毫秒时间戳）：
```bash
<PYTHON> "<SKILL_DIR>/scripts/build_vo_timeline.py" \
  --shots "<work_dir>/shots.json" \
  --out-dir "<work_dir>" \
  --voice "zh-CN-XiaoxiaoNeural" \
  --rate "+10%"
```
输出：`<work_dir>/audio/master_vo.wav` 与 `<work_dir>/timeline_vo.json`。

---

### 阶段 2 / Gate 1：`Nano Banana 2.1`（0 积分）首帧与素材定妆把关
严格遵循 `antigravity-flow` 插件规则（入口始终直达 `https://flow.google.com/`，保持 `Manual Mode` / `Flow Agent` OFF，复用同一 `browser` 子代理）：
1. **先图后动（默认图像模型：`Nano Banana 2.1`，`0 credits`）**：
   - 为需要稳定构图、精准包装还原、微距/3D 卖点展示或同底色高定尾屏的场景，先批量生成定妆首帧/素材图（`9:16` 用于首帧，`1:1` 用于原料/卖点卡片或尾屏主图，可开 `x2` 择优）。
   - **单品完整包装防吃盖挂载铁律**：生成完整闭合瓶盖/盒装产品镜头时，**只挂载清晰闭合的官方正面图**；严禁同时挂载开盖图或手持局部图，防止模型吃掉瓶盖或扭曲包装比例。
   - 全部 0 积分图片按 `1K Original size`（`0 credits`）下载。
2. **Gate 1 视觉把关**：把全部首帧与素材图拼成联系表，用 `read_file` 自检后发给用户确认；不满意可 `0 credits` 定向重抽，**用户明确点头放行后再启动消耗积分的视频生成**。

---

### 阶段 3：Google Flow 批量生视频（全自动）与降级暂停红线
Gate 1 通过后，在已打开的 Flow 项目中批量生成全部分镜视频：
1. **视频模型默认铁律**：
   - 锁定 **`Mode: Video` → `Frames`**（挂载已通过 Gate 1 的定妆首帧），模型锁定 **`Omni 1.1 Flash`**、`720p`、`9:16`、`x1`，时长严格按镜头需要选用 **`4s / 6s / 8s`**（严禁无脑拉满 `8s` 浪费积分）。
   - 每次点击生成前核对实时 `Generating will use <N> credits` 提示，确保不超 Gate 0 批复预算。
2. **严格下线/不可用暂停请示红线**：
   - 若 `Omni 1.1 Flash` 在 Flow 界面已下线、灰显或不可用，**必须立即停止生成并向用户汇报当前可用视频模型与实时积分单价，等用户明确确认后再切换**，严禁静默降级或私自改用其他模型。
3. **0 积分下载**：全部视频仅下载 **`1080p Upscaled`（0 cr）或 `720p Original size`（0 cr）**，**严禁误点 `4K Upscaled · 50 credits`**。

---

### 阶段 4：视频抽帧质检、防乱码截段、网格测距与统一调色
每条 Flow 视频入工程前必须逐一检查（禁止盲目直接拖进工程）：
1. **去黑边 & 统一商业调色**：抽 4–6 帧联系表肉眼核验；若偶发上下黑边立即裁切；全部实拍段统一转码为无音轨、高精准帧定位规范（`1080×1920 @ 30fps, -g 15, -crf 17, yuv420p, -an`），并按本片定调做一致性商业调色。
2. **FFmpeg 光流慢镜防侧面乱码截段术**：
   - 若 AI 产品运镜在 `1.0–1.5s` 后因旋转角度过大露出侧面 AI 乱码文字，直接截取前段最锐利的纯正面光扫片段（如 `-t 0.95`），用光流补帧丝滑慢放覆盖整拍，零额外积分彻底根治乱码：
     ```bash
     ffmpeg -y -v error -t 0.95 -i "raw_product.mp4" \
       -vf "setpts=3.5*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
       -c:v libx264 -preset fast -crf 17 -g 15 -pix_fmt yuv420p -an "assets/product_hero_graded.mp4"
     ```
3. **局部特效/呼出标注必先实测坐标（`drawgrid`）**：
   - 凡需在人像部位或产品局部叠加光环、脉冲、指示线或呼出牌时，**必须先用 FFmpeg 抽 `10×10` 黄色网格图并用 `read_file` 读准像素坐标**，严禁盲猜坐标：
     ```bash
     ffmpeg -y -v error -i "clip_graded.mp4" \
       -vf "fps=1,drawgrid=w=iw/10:h=ih/10:t=3:c=yellow@0.55,scale=360:640,tile=4x1" \
       -frames:v 1 "qa/clip_grid.jpg"
     ```

---

### 阶段 5：通用音频混音与 `-14 LUFS` 响度母带
根据 `timeline_vo.json` 毫秒字级时间戳编写 `<work_dir>/sfx_events.json`（按需组合 `whoosh` / `hit` / `tick` / `pulse` / `shimmer` / `swell`），调用内置通用混音器 `scripts/build_audio_mix.py`：
```bash
<PYTHON> "<SKILL_DIR>/scripts/build_audio_mix.py" \
  --vo "<work_dir>/audio/master_vo.wav" \
  --events "<work_dir>/sfx_events.json" \
  --bgm-preset luxury_tech \
  --out "<work_dir>/audio/master_mix.wav"
```
- **内置 3 种情绪 BGM 预设**：`luxury_tech`（轻奢科技）/ `warm_lifestyle`（温暖生活）/ `energetic_promo`（快剪节奏）；若用户提供外部配乐，直接加 `--bgm-file "<音乐路径>"` 替代合成 BGM，脚本自动循环/裁切、淡入淡出、RMS 人声闪避（`-20dB` 语中 / `-13dB` 停顿）并过 FFmpeg `loudnorm=I=-14:TP=-1.5:LRA=9` 母带。

---

### 阶段 6：HyperFrames 工程编排与硬性防错底线
初始化工程（Windows 用 `cmd /c "npx -y hyperframes init ..."`，macOS/Linux 直接 `npx -y hyperframes init ...`）：
```bash
npx -y hyperframes init "<work_dir>/hf_project" --skip-skills --skill=hyperframes
```

**视觉风格、色板、版式、动效与特效完全根据本单 Gate 0 对齐结果现场自由创作**；仅强制遵守以下 **6 条硬性防错底线**：
1. **字号与可读性底线**：全部可读文字（含底部合规/注脚小字）`>= 28px`；重要单行文案加 `white-space: nowrap` 防止孤字换行；实拍叠字与呼出签必须高对比度、手机小屏一眼清晰。
2. **安全区与零遮挡底线**：严禁贴片/角标/字幕遮挡人物面部或核心产品包装；注意转场缩放（如 `scale: 1.14`）时元素向外扩散的边界余量，避免贴边裁切。
3. **无白边融合底线**：严禁把白底电商图生硬贴在深色背景上；深底主图/尾屏优先用 `Nano Banana 2.1` 直出同底色高定棚拍 + CSS 径向羽化遮罩（`mask-image: radial-gradient(...)`）；悬浮小物件、Logo、资质徽标必做真 Alpha 透明抠图。
4. **Smart Split 智能字幕分流（遵循 `captions-overlay`）**：全局字幕层仅在**实拍/生活场景段**展示（`bottom: 220–240px` 避开平台底部商品卡，单行精炼 + 高对比描边）；在本身已承载超大字排版、核心数据、资质证言或品牌尾屏的镜头**自动隐藏底字**，杜绝双重文字打架。
5. **速度匹配与确定性动效底线（遵循 `motion-doctrine` / `cut-the-curve`）**：镜头衔接优先使用速度匹配转场（`cut-the-curve` / `zoom-through` / `inverse zoom`）；禁止 `repeat: -1` 无意义闲置晃动、`Date.now()`、`Math.random()`。
6. **HyperFrames 零报错渲染底线**：初始隐藏元素用 CSS `opacity: 0` + timeline 外部 `gsap.set(...)`（禁止在 paused timeline 的 `0` 秒位置调用 `tl.set`）；`<video class="clip">` 放在未计时 stage 容器内且带 `muted playsinline`；`<audio>` 带 `id`；根 `#root` 设不透明底色防转场白闪；同场景复用同一图片时区分文件名避免 `duplicate_media_discovery_risk`。

---

### 阶段 7：串行双重视觉终检 + 标准交付包
1. **渲染前串行体检与全拍快照**（**严禁并行执行两条 `hyperframes` 命令**；Windows 加 `cmd /c`）：
   ```bash
   npx -y hyperframes check --json
   npx -y hyperframes snapshot --at "<全片各拍峰值时间点列表>" --output ../qa/snaps
   ```
   将全片关键帧拼成预览宫格，必须用 `read_file` 逐帧肉眼排查遮脸、裁边、杂字、白边与排版疏密——**发现任何瑕疵立刻修正再渲染**。
2. **高码率硬件渲染**：
   ```bash
   npx -y hyperframes render --output "<project_dir>/<产品名>_成片_9x16.mp4" --fps 30 --quality high
   ```
3. **渲染后成片 12 宫格终检与标准交付**：
   - 直接用 `ffprobe` 校验音视频流/时长，并用 FFmpeg 逐时间点 `-ss <t> -frames:v 1` 从**最终成片 MP4** 抽取 **12 宫格终版视觉自检图 JPG**，经 `read_file` 二次确认无误；
   - **标准交付 5 件套**：终版成片 MP4（`1080×1920 @ 30fps, high`）+ 12 宫格终版自检图 JPG + 可复改 HyperFrames 工程目录 + 音频母带与毫秒时间轴 + Google Flow 积分消耗明细（并附 HyperFrames 桌面端可视化精修提示）。
