---
name: antigravity-flow-hyperframes-ecom
description: >-
  Universal cross-platform (Windows & macOS/Linux) 9:16 / 3:4 e-commerce short-video production
  pipeline powered by Google Flow (WeZZard/antigravity-flow) + HyperFrames + edge-tts +
  faster-whisper word-level sync + JSON-driven audio mastering + FFmpeg. Category-agnostic
  and completely isolated from other local video skills/plugins. Use when creating high-craft
  commercial product short videos combining realistic AI live-action / hero product shots
  (Nano Banana 2.1 + Omni 1.2 Flash via Video -> Ingredients multi-reference) with zero-garble
  motion graphics, visual callouts, smart captions, and mastered commercial sound design.
---

# Antigravity Flow + HyperFrames 通用电商短视频流水线（v2.2 · 跨平台便携版）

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

## 四节点门控端到端工作流（节点 A 开拍总表 → 节点 B 首帧验收 → 节点 C 整批出视频 → 节点 D 原片验收）

### 阶段 0 / 节点 A（Gate A · 必须用户确认）：素材读尽 + 深度对齐与开拍总表
**无论用户首轮提供了多少信息，开新片前都必须先走完纯文本深度对齐（避免弹窗打断），经用户确认后再进 Flow**：
1. **素材事实锁定**：读取项目目录内全部实拍图、包装图、透明 PNG、卖点/参数表；锁定真实外观比例、配色、核心规格、包装文字与该品类对应的合规边界（绝不臆造未验证参数或违规宣称）。
2. **深度导演对齐**（品类、风格、排版全部按本单自由定制，不套固定行业模板）：
   - 明确投放目标/画幅（如 `9:16` / `3:4`）/时长/目标受众与核心卖点主线；
   - 对齐视觉风格、专属色板、节奏密度、镜头亮点与高级感调性；
   - 对齐口播音色、语速、BGM 情绪预设（或用户外挂自定义音频路径）。
3. **节点 A 确认稿（放行条件）**：输出
   - **极简纯台词表**（附 TTS 读音改写与多音字/数字核对：如 `18g → 十八克`，字幕保持规范书写）；
   - **逐拍分镜与纯中文提示词总表**：每镜提供**纯中文生图提示词** + **详细秒级分段纯中文生视频提示词** + **参考图挂载顺序清单**（参考图 1 为首帧图，参考图 2~N 为官方高清产品原图；需锁尺寸形状时多挂几张多角度/手持比例原图）+ **最短够用秒数（如 `4s / 6s`）**；
   - **Google Flow 积分预算明细**。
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

### 阶段 2 / 节点 B（Gate B · 必须用户确认）：`Nano Banana 2.1`（0 积分）首帧定妆把关
严格遵循 `antigravity-flow` 插件规则（入口始终直达 `https://flow.google.com/`，保持 `Manual Mode` / `Flow Agent` OFF，复用同一 `browser` 子代理，暂不启用固定 `Characters` 角色资产）：
1. **0 积分高定首帧生成（默认图像模型：`Nano Banana 2.1`，`Thinking: High`，`0 credits`）**：
   - **画幅统一默认 `9:16`**（若目标成片为 `3:4`，在 `9:16` 首帧中预留居中 `3:4` 安全区，后期裁切不拉伸变形），可开 `x2` 择优，**全程使用纯中文提示词**。
   - **多原图参考挂载原则**：需要锁定包装文字、真实大小与形状的镜头，从 `Uploads` 挂载对应的官方清晰正面图及多角度/手持实拍比例原图；闭合整盒/整瓶镜头避免混入容易导致“吃盖”的开盖局部图。
   - 全部 0 积分首帧按 `1K Original size`（`0 credits`）下载并放大核验。
2. **节点 B 视觉把关**：把全部首帧拼成联系表，用 `read_file` 自检后发给用户确认；不满意可 `0 credits` 定向重抽。**用户点头通过后，直接整批自动进入节点 C 生成视频**。

---

### 阶段 3 / 节点 C（整批自动顺跑）：Google Flow 路线 B（`Video → Ingredients`）批量生视频
节点 B 通过后，在已打开的 Flow 项目中**直接整批自动执行全部镜头的视频生成**（不再逐条弹窗确认；仅遇登录/CAPTCHA/积分异常，或单镜自动重抽满 2 次仍不达标时暂停汇报）：
1. **默认视频路线与挂图结构（路线 B · 方式 B）**：
   - 锁定 **`Mode: Video` → `Ingredients`（多参考图生视频）**，保持 `Manual Mode`（`Flow Agent` OFF）。
   - **默认挂载顺序**：**第 1 张参考图默认挂载通过节点 B 的 `9:16` 定妆首帧图**（固定开场场景、机位与光影）；**第 2~N 张依次挂载官方原始高清产品图**（凡需要确认产品真实大小和形状的镜头，多挂几张不同角度/手持实拍比例原图，锚定尺寸、形状与清晰包装原文）。
2. **视频模型与规格铁律**：
   - **默认视频模型**：锁定 **`Omni 1.2 Flash`**；若该模型在 Flow 界面下线、灰显或不可用，**必须立即暂停并向用户汇报当前可用模型与实时积分单价，等用户明确确认后再切换**，严禁静默降级。
   - **默认参数**：分辨率锁最高 **`720p`** · 画幅 **`9:16`** · 单次输出数 **`x1`**（发现瑕疵再定向重抽） · 时长**按口播拍长选最短够用秒数（如 `4s / 6s`）**。
   - **0 积分下载**：全部视频默认下载 **`1080p Upscaled`（0 credits）**，**严禁误点 `4K Upscaled · 50 credits`**。
3. **纯中文秒级分段提示词与防糊字运镜铁律**：
   - **全流程纯中文提示词**，写详写细：
     - **开头默认写明「以参考图一为首帧……」**（用于确定开场场景与构图，并明确参考图二~N 的产品外形、真实尺寸与包装原文职责；视具体镜头需求灵活调整，不必死板硬套）；
     - **主体按「几秒到几秒」（如 `0-1.5秒` / `1.5-3秒` / `3-4秒`）逐段详述**运镜幅度、人物/手部动作、产品交互与光影流转节奏。
   - **包装防糊字运镜铁律**：正面展示中文包装文字的镜头，严禁大角度环绕旋转、剧烈移焦或大幅晃动，改用**正面微推 / 固定机位 + 光影流转或局部手部轻动**来呈现高级动态感。

---

### 阶段 4 / 节点 D（Gate D · 必须用户确认）：原片抽帧务实质检、定向重抽与原片验收
每条 Flow 视频下载后必须逐一抽帧质检，严禁盲目直接拖进后期工程：
1. **务实包装文字与画面质检标准**：
   - 抽 4–6 帧联系表并放大核验：
     - **核心字硬门槛**：品牌 Logo、品名大字、核心标签、规格参数与资质/注册证编号必须 **100% 清晰零错字**；
     - **极小说明字务实原则**：6~8px 极小说明文字受 `720p` 视频像素限制可允许自然柔和，只要不出现明显刺眼的错乱伪字即可放行；
     - 同时核验产品真实尺寸形状、手部物理自然度与黑边。
2. **不达标定向重抽红线（禁用静态图扫光兜底）**：
   - 凡画面不达标，**严禁私自退回“静态图加扫光”凑数兜底**；一律先通过**微调纯中文提示词 / 调整原图挂载顺序与张数**定向重抽；
   - **单镜最多自动重抽 2 次**；若自修重抽 2 次后仍不理想，**立即暂停并将对比抽帧图发给用户拍板**（由用户决定继续调优、改镜头设计或改由外部平台替换）。
3. **节点 D 视频原片验收把关**：
   - 全部镜头通过自检后，先整理**视频原片抽帧验片表**发给用户确认；**用户点头确认后再进入统一调色裁切、音频混音与 HyperFrames 后期合成**。
4. **去黑边统一调色与局部坐标实测（`drawgrid`）**：
   - 全部通过节点 D 的视频统一转码裁切为目标画幅无音轨规范（如 `1080×1920` 或 `1080×1440 @ 30fps, -g 15, -crf 17, yuv420p, -an`）并做一致性商业调色；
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

**视觉风格、色板、版式、动效与特效完全根据本单节点 A（Gate A）对齐结果现场自由创作**；仅强制遵守以下 **6 条硬性防错底线**：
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
