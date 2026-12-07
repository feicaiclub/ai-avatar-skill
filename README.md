<a href="https://www.feicaiclub.cn"><img src="https://raw.githubusercontent.com/feicaiclub/knowledge-easy/72b9b5bc71a460aaef7dc2fbbe55b0d1d0ca703f/assets/readme/feicai-club.jpg" width="680" alt="废才俱乐部 · AI Builder 实战社区，点击进入官网"></a>

**废才俱乐部**　想看一个 AI 视频项目从第一张参考照做到最后一帧？我在 B 站和 YouTube 分享实战教程，每期资源包、完整工作流和会员社群都在俱乐部。欢迎带着自己的片子来交流。

[进入废才俱乐部](https://www.feicaiclub.cn) · [B 站教程](https://space.bilibili.com/3546566589679687) · [YouTube](https://www.youtube.com/@feicaiclub)

# AI Avatar · 数字人口播制作 Skill

**简体中文** · [English](README.en.md)

给 Agent 一张人物与场景照、一份口播稿和指定音色，它就能按稿制作一条数字人口播。讲产品时再给一张产品图，让讲者拿起它、看向它，边演示边说话。最后可以拿到**可播放的 MP4** 和**单独的 48 kHz 人声 WAV**。

```mermaid
flowchart TD
    A["人物与场景照 · 可选产品图 · 本段台词"] --> B["Omni 拍摄带同期对白的原片"]
    B --> C["按换气和动作剪出定剪版"]
    C --> D["Seed 看定剪画面配音"]
    V["指定音色 · 完整朗读稿"] --> D
    D --> W["干净人声 WAV"]
    C --> M["成片 MP4"]
    W -->|换入人声| M
```

## 它怎么处理一条口播

- **先看原稿能不能一镜讲完。** 型号、数值和单位按实际念法估时。比如型号里的「43」可以按指定读法念「四三」，而「43 毫米」要念「四十三毫米」。拆成长短不同的几段后，脚本会逐字核对有没有漏句或重句。
- **让动作接得上。** 需要续拍时，从上一段剪点附近取一张手势和视线都清楚的原帧，连同原始参考照片一起交给下一段。两段可以在拍摄时重说几个字，剪完只留一遍。
- **让声音跟着定剪走。** 先剪好语速、换气和手势，再让 Seed 看整条视频一次配音。已有原片可以直接重剪，已有定剪可以直接换声。换轨脚本会核对导出前后的画面码流和逐帧时间。

### Skill 包含什么

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](skills/ai-avatar/SKILL.md) | Agent 的制作说明，负责选入口、分段、审片和交付 |
| [prompts.md](skills/ai-avatar/references/prompts.md) | 首段拍摄、接下一段、中文数字读法和整条配音的模板 |
| [editing.md](skills/ai-avatar/references/editing.md) | 怎样找剪点、接持物动作、收紧空拍和检查口型 |
| [inputs.py](skills/ai-avatar/scripts/inputs.py) | 校对分段台词、组装提示词，以及查询 Higgsfield 音色、核对任务回执 |
| [edit.py](skills/ai-avatar/scripts/edit.py) | 按帧提取参考图、拼接原片、替换并验证音轨 |

## 用到的模型

| 模型 | 在这条工作流里做什么 | 产物 |
| --- | --- | --- |
| **Gemini Omni 1.2 Flash** | 参考人物、场景和产品照片，让讲者在说台词时完成指定动作 | 带同期对白的视频原片，默认 720p |
| **Seed Audio 1.5** | 参考定剪视频的嘴形与停连，用指定音色念完整朗读稿 | 48 kHz 人声 WAV |

## 安装

在制作项目的目录里运行下面的命令。安装器需要 Node.js 22.20 或更新版本。本地剪辑需要 Python 3 和 FFmpeg，请确保终端能找到 `ffmpeg` 和 `ffprobe`。[安装器说明](https://github.com/vercel-labs/skills) · [FFmpeg 下载](https://ffmpeg.org/download.html)

```bash
npx skills add feicaiclub/ai-avatar-skill --skill ai-avatar -a codex
```

使用 Claude Code 时，把最后的 `codex` 改为 `claude-code`。希望所有项目都能用时，加上 `-g`。也可以手动复制整个 [ai-avatar 目录](skills/ai-avatar) 到项目下的 `.agents/skills/ai-avatar/`（Codex）或 `.claude/skills/ai-avatar/`（Claude Code）。在该项目中开启新对话，点名使用 `ai-avatar`。

## 选择使用方式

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

## 做第一条口播

把自己的 `speaker.jpg`（人在实际拍摄环境里）和 `lamp.jpg`（产品图）放进制作目录。在对话里发下面这段话，把「书桌旁」替换成自己已登记的音色名称。

> 用 $ai-avatar，通过 Higgsfield 帮我拍一条 16:9 台灯口播。人物和房间参考 speaker.jpg，台灯参考 lamp.jpg。机位固定，我说到「压低」时伸手把灯头往下压一点。请把「这是我每天都用的台灯。晚上看书，我会把灯头压低一点。」完整说一遍。用我的「书桌旁」音色配音，交付 MP4 和单独的人声 WAV。

用自己的 API 时，把「通过 Higgsfield」改为「用 Gemini API 拍视频，用火山方舟北京区的 Seed Audio API 配音」，并把音色名换成「用我提供的 `voice.wav` 作音色参考」。

稿子较长时，可以把扶住和压低灯头的动作连拍成两段。

```mermaid
flowchart LR
    A["前段 · 手刚扶住灯头"] --> B["在剪点附近取原帧"]
    B --> C["后段 · 从同一握姿接着往下压"]
```

回放时听一遍台词，再静音看手有没有抬两次。画面定下来后，让 Agent 用定剪版配音。要自己完成最后一步，可以在制作项目根目录运行以下命令（以项目内的 Codex 安装为例）。

```bash
python3 .agents/skills/ai-avatar/scripts/edit.py finish picture-lock.mp4 seed-dry.wav final.mp4
```

## 许可

代码和文档采用 [MIT 许可证](LICENSE)，© 2026 废才俱乐部。
