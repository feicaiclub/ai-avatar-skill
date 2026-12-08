<a href="https://www.feicaiclub.cn"><img src="https://raw.githubusercontent.com/feicaiclub/knowledge-easy/72b9b5bc71a460aaef7dc2fbbe55b0d1d0ca703f/assets/readme/feicai-club.jpg" width="100%" alt="废才俱乐部 · AI Builder 实战社区，点击进入官网"></a>

**废才俱乐部**　想看一个 AI 视频项目从第一张参考照做到最后一帧？我在 B 站和 YouTube 分享实战教程，每期资源包、完整工作流和会员社群都在俱乐部。欢迎带着自己的片子来交流。

[进入废才俱乐部](https://www.feicaiclub.cn) · [B 站教程](https://space.bilibili.com/3546566589679687) · [YouTube](https://www.youtube.com/@feicaiclub)

# AI Avatar · 数字人口播制作 Skill

**简体中文** · [English](README.en.md)　｜　[安装](#安装) · [做第一条口播](#做第一条口播) · [模型接入](#模型接入)

给 Agent 一张人物与场景照、一份口播稿和指定音色，它就能把这段话拍成数字人口播。讲产品时再给一张产品图，写清讲到哪个词时拿起它、看向它，或转动哪个部件。最后可以拿到**可播放的 MP4** 和**单独的 48 kHz 人声 WAV**。

<img src="assets/readme/avatar-portrait.webp" width="100%" alt="废才手持相机出镜，暖光中的本人肖像与钴蓝网点数字肖像并置">

## 安装

在制作项目的目录里运行这一条命令。

```bash
npx skills add feicaiclub/ai-avatar-skill
```

安装器会识别可用的 Agent。在交互式终端里可以选择安装目标，在 Agent 内运行时也可由它自动选择。Cursor、OpenCode、Gemini CLI、GitHub Copilot、Claude Code 和 Codex 都可以使用同一条命令。[支持的 Agent 与安装目录](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

要在当前项目中一次装给安装器支持的所有 Agent，可以使用 `--all` 参数。

```bash
npx skills add feicaiclub/ai-avatar-skill --all
```

共用 `.agents/skills/` 的客户端会读取同一份 skill。如果某个客户端显示 `project directory not found`，在这个项目里初始化该客户端后，再运行一次同样的命令即可建立链接。

默认安装在当前项目，加 `-g` 可跨项目使用。手动接入兼容 Agent Skills 的工具时，把整个 [ai-avatar 目录](skills/ai-avatar) 复制到该工具的技能目录。新开一次对话，用自然语言点名 `ai-avatar` 即可。[安装选项](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)

安装器需要 Node.js 22.20 或更新版本。要在本地抽帧、剪辑和换轨，还需要 Python 3，以及终端能找到的 `ffmpeg` 和 `ffprobe`。[FFmpeg 下载](https://ffmpeg.org/download.html)

## 做第一条口播

第一次拍摄可以准备 `speaker.jpg`（你在实际拍摄环境里的照片）、`camera.jpg`（要演示的产品）和一段确认好的台词。选好模型入口后，把下面这段话发给 Agent，并将「工作室」换成你在账号中登记的音色名称。[模型接入](#模型接入)

> 请用 ai-avatar 技能，通过 Higgsfield 拍一条 16:9 的相机口播。人物和房间参考 speaker.jpg，相机参考 camera.jpg。机位固定，右手握机身，左手托住镜头。说到「转」时，左手手指轻轻转一下光圈环。请把「这是我每天都带着的相机。你看，轻轻转一下这里，就能调光圈。」完整说一遍。用我的「工作室」音色配音，交付 MP4 和单独的人声 WAV。

自己配置 API 时，把模型入口换成「用 Gemini API 拍视频，用火山方舟北京区的 Seed Audio API 配音」，音色换成「用我提供的 `voice.wav` 作参考」。想先看方案时，可以直接说「先给我分段、数字读法和每段的拍摄提示词，等我看过再生成」。

### 已有素材，从哪一步开始

| 手头已有 | 还要给 Agent 什么 | 可以直接拿到什么 |
| --- | --- | --- |
| 人物与环境照 | 确认稿、指定音色。演示产品时再加产品图和动作 | 带指定音色的成片和独立人声 |
| 带同期对白的原片 | 朗读稿，以及想收紧的停顿或想保住的动作 | 剪好节奏的 `picture-lock.mp4` |
| 定剪 MP4 | 完整朗读稿、已登记的音色名或参考录音 | `seed-dry.wav` 和换好人声的 `final.mp4` |

## 从参考照到成片

<img src="assets/readme/production-workflow.webp" width="100%" alt="四步制作图。人物照、产品图与台词交给 Omni 拍表演，剪好画面再由 Seed 按指定音色配音，导出 MP4 和 WAV。">

- **先看原稿能不能一镜讲完。** 型号、数值和单位按实际念法估时。比如型号里的「43」可以按指定读法念「四三」，而「43 毫米」要念「四十三毫米」。拆成长短不同的几段后，脚本会逐字核对有没有漏句或重句。
- **让动作接得上。** 需要续拍时，从上一段剪点附近取一张手势和视线都清楚的原帧，连同原始参考照片一起交给下一段。两段可以在拍摄时重说几个字，剪完只留一遍。
- **让声音跟着定剪走。** 先剪好语速、换气和手势，再让 Seed 看整条视频一次配音。已有原片可以直接重剪，已有定剪可以直接换声。换轨脚本会核对导出前后的画面码流和逐帧时间。

## 用到的模型

| 模型 | 在这条工作流里做什么 | 产物 |
| --- | --- | --- |
| **Gemini Omni 1.2 Flash** | 参考人物、场景和产品照片，让讲者在说台词时完成指定动作 | 带同期对白的视频原片，默认 720p |
| **Seed Audio 1.5** | 参考定剪视频的嘴形与停连，用指定音色念完整朗读稿 | 48 kHz 人声 WAV |

## 模型接入

### 通过 Higgsfield 使用

**让 Agent 操作。** 安装官方 CLI，登录可以使用这两个模型的账号，并在账号里准备好自己的音色。后两条命令可以查看模型当前支持的参数。[Higgsfield CLI 安装说明](https://higgsfield.ai/cli)

```bash
npm install -g @higgsfield/cli
higgsfield auth login
higgsfield model get gemini_omni_flash_1_2
higgsfield model get seed_audio_1_5
```

**自己操作网页。** 让 Agent 按模板写出每段拍摄提示词。在 Higgsfield 视频生成页选择 **Gemini Omni Flash 1.2 → References**，放入照片和本段提示词，生成并下载原片。剪出定剪版后，在 **Audio → Seed Audio 1.5** 放入定剪视频、音色和完整朗读稿，导出 WAV，再让 Agent 换轨。[Higgsfield 网页](https://higgsfield.ai) · [拍摄与配音模板](skills/ai-avatar/references/prompts.md)

### 分别配置视频和配音 API

在 Google AI Studio 和火山方舟或 BytePlus ModelArk 开通相应模型，把 `GEMINI_API_KEY` 和 `ARK_API_KEY` 配置在启动 Agent 的环境里。告诉 Agent 使用直连 API 和你的方舟区域，它会按下面的约定调用各自的官方接口。

| 工序 | 调用方法 |
| --- | --- |
| 拍原片 | Google Interactions API 选择 `gemini-omni-1.2-flash`。把照片作为参考图，和含本段台词的动作提示词一并传入。将返回的带声视频保存为 `take-01.mp4`。[Google 接口与示例](https://ai.google.dev/gemini-api/docs/omni) |
| 给定剪配音 | 调用对应区域的 `POST /api/v3/contents/generations`。文本里写入完整朗读稿，把定剪视频标为 `reference_video`，音色样本标为 `reference_audio`。用服务可读的素材 URL，或按文档上传。设置 `output_format` 为 `wav`、`audio_config.sample_rate` 为 `48000`，下载为 `seed-dry.wav`。[火山方舟示例](https://docs.volcengine.com/docs/ark/seed-audio-1-5?lang=zh) · [BytePlus 示例](https://docs.byteplus.com/en/docs/modelark/seed-audio-1-5) |

火山方舟北京区使用 `https://ark.cn-beijing.volces.com` 和模型 ID `doubao-seed-audio-1-5-261128`。BytePlus 新加坡区使用 `https://ark.ap-southeast.bytepluses.com` 和 `dola-seed-audio-1-5-261128`。两次生成之间，先用下载的原片剪出 `picture-lock.mp4`，再把这一版送去配音。

## 怎样接好一个动作

<img src="assets/readme/match-cut.webp" width="100%" alt="动作接段示意。从左到右，废才托住镜头、选取剪点附近的握姿、在同一握姿上继续转动镜环。">

看左手和镜环的接触点。中间蓝框标出了适合作参考的一帧，手指已经托稳镜头。后段从相同握姿继续转，剪进来时手只抬一次。两段都说到的短语，成片中只留一遍。[持物动作的接法](skills/ai-avatar/references/editing.md#持物动作跨段时)

### 交片前排查

| 回放时发现 | 先检查哪一步 |
| --- | --- |
| 型号、单位或最后一个字读错 | 先听带同期对白的原片。原片读错就修那一段。原片读对而 WAV 读错，就改 Seed 的朗读稿并重配。 |
| 手在剪点抬了两次 | 静音回放剪点两侧，找手的高度、握姿和运动方向都接近的两帧。找不到时，用前段的原帧补拍后段。 |
| 声音整条都比嘴形晚 | 对照开头、剪点和末句。如果三处都晚相同的时间，按实测值前移人声。只有一句跑偏时，单独对齐那句。 |

本地换轨时，在制作项目根目录运行下面的命令。`SKILL_DIR` 指向安装后的技能目录，示例采用项目内的共享路径。若实测人声全程晚 50 毫秒，可在命令末尾加 `--advance-ms 50`。

```bash
SKILL_DIR=.agents/skills/ai-avatar
python3 "$SKILL_DIR/scripts/edit.py" finish picture-lock.mp4 seed-dry.wav final.mp4
```

## Skill 包含什么

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](skills/ai-avatar/SKILL.md) | Agent 的制作说明，负责选入口、分段、审片和交付 |
| [prompts.md](skills/ai-avatar/references/prompts.md) | 首段拍摄、接下一段、中文数字读法和整条配音的模板 |
| [editing.md](skills/ai-avatar/references/editing.md) | 怎样找剪点、接持物动作、收紧空拍和检查口型 |
| [inputs.py](skills/ai-avatar/scripts/inputs.py) | 校对分段台词、组装提示词，以及查询 Higgsfield 音色、核对任务回执 |
| [edit.py](skills/ai-avatar/scripts/edit.py) | 按帧提取参考图、拼接原片、替换并验证音轨 |

## 许可与配图

代码和说明文字采用 [MIT 许可证](LICENSE)，© 2026 废才俱乐部。本页的数字人肖像、制作流程与接段示意图，以废才本人的正面照和持机姿态为参考绘制。
