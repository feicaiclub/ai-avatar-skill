## 关于废才俱乐部

我平时会在 B 站和 YouTube 分享 AI 视频制作、Agent 和各种 AI 工作流的实战教程。每期教程的资源包、完整工作流和会员社群都在废才俱乐部。

如果这个项目对你有帮助，欢迎给它点个 Star。如果使用过程中遇到什么问题，或者你有更好的制作思路，也欢迎在 GitHub 提 Issue，大家一起交流。

[进入废才俱乐部](https://www.feicaiclub.cn) · [B 站教程](https://space.bilibili.com/3546566589679687) · [YouTube](https://www.youtube.com/@feicaiclub)

<a href="https://www.feicaiclub.cn"><img src="https://raw.githubusercontent.com/feicaiclub/knowledge-easy/72b9b5bc71a460aaef7dc2fbbe55b0d1d0ca703f/assets/readme/feicai-club.jpg" width="100%" alt="废才俱乐部 · AI Builder 实战社区，点击进入官网"></a>

---

# AI Avatar · 数字人口播制作 Skill

**简体中文** · [English](README.en.md)　｜　[安装](#安装) · [做第一条口播](#做第一条口播) · [模型接入](#模型接入)

做数字人口播，生成一段人物开口说话的视频其实不难。难的是把它做成一条真正能用的成片。

比如，你想用自己的音色来讲解一个产品，人物要在讲到某个地方的时候拿起产品，还要配合台词做出相应的动作。如果稿子比较长，需要分成好几段来生成，前后的人物、场景和动作又该怎么接上？碰到型号、数字或者英文单词读错了，直接换个配音，口型可能还是对不上。

所以我把这套制作流程整理成了一个 Skill，开源给大家使用。

你可以直接在 Claude Code、Codex、Cursor 等 Agent 里使用它。给 Agent 人物和拍摄环境的参考照、口播稿，以及你想用的音色；如果要做产品介绍，再提供产品图和动作要求。Agent 会帮你完成从视频生成、剪辑到配音的整个流程，最后交付 **MP4 视频和单独的 48 kHz 人声 WAV 文件**。

<img src="assets/readme/avatar-portrait.webp" width="100%" alt="废才手持相机出镜，暖光中的本人肖像与钴蓝网点数字肖像并置">

## 从参考照到成片

这里用到了两个模型：**Gemini Omni 1.2 Flash** 和 **Seed Audio 1.5**。

我的思路是先用 Omni 把人物的表演拍好，再用 Seed 根据剪好的视频，换成自己想要的声音。中间的剪辑很重要，尤其是需要把多段口播接成一条视频的时候。

<img src="assets/readme/production-workflow.webp" width="100%" alt="人物、场景和产品参考图与台词交给 Omni 生成视频，剪好画面后由 Seed 按指定音色配音，最后导出 MP4 和 WAV。">

整个流程可以分成四步：

1. **拆分口播稿。** 先按照实际语速估算时长，能一次讲完就尽量一次生成。如果稿子比较长，就在自然的换气或语义停顿处拆成几段。型号、数字和单位要提前确认读法，比如型号里的「43」可以念成「四三」，但「43 毫米」要念成「四十三毫米」。脚本会逐字检查分段后的台词，避免漏句或重复。
2. **用 Gemini Omni 1.2 Flash 生成视频。** 根据人物、场景和产品参考图，让人物一边说台词，一边完成指定动作。需要接着拍下一段时，可以从上一段剪点附近提取一张原帧，连同最初的参考图一起交给模型，让前后的人物姿态和动作尽可能保持一致。原片带有同期对白，默认使用 720p。
3. **剪辑。** 把生成的原片剪到一起，处理多余的停顿、换气、动作衔接和节奏。在这一步就要确认台词有没有说全，手势和口型有没有问题。画面确认之后，保存为 `picture-lock.mp4`。
4. **用 Seed Audio 1.5 配音。** 把剪好的整条视频、完整朗读稿和指定音色交给 Seed，让它参考人物的口型和停顿重新配音，得到 `seed-dry.wav`。最后替换原视频的音轨，导出 `final.mp4`。换轨脚本会检查替换前后的画面码流和逐帧时间，不会为了换声音而重新生成画面。

有一点要特别注意：**如果 Omni 生成的原片就读错了，最好先修正那一段视频。** 因为人物的口型也是跟着当时的发音生成的，后面只换声音不一定能解决问题。Seed 在这套流程里负责生成音频，并不会重新绘制口型。

## 安装

打开你准备用来制作视频的项目目录，在终端里运行：

```bash
npx skills add feicaiclub/ai-avatar-skill
```

安装器会识别可用的 Agent，你可以在交互式终端里选择安装目标，也可以直接让 Agent 帮你安装。Claude Code、Codex、Cursor、OpenCode、Gemini CLI 和 GitHub Copilot 都可以使用同一条命令。[查看支持的 Agent 和安装目录](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

想一次性安装到当前项目里所有受支持的 Agent，可以加上 `--all`：

```bash
npx skills add feicaiclub/ai-avatar-skill --all
```

默认安装在当前项目。如果希望跨项目使用，加上 `-g` 即可。也可以手动安装，把整个 [ai-avatar 目录](skills/ai-avatar) 复制到兼容 Agent Skills 的工具的技能目录。

安装完成后，新开一个对话，告诉 Agent 使用 `ai-avatar` 这个 Skill 就可以了。

如果几个 Agent 共用 `.agents/skills/` 目录，它们会读取同一份 Skill。遇到 `project directory not found` 的提示，可以先在当前项目里初始化对应的客户端，再重新安装以建立链接。[更多安装选项](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)

**运行环境：** 安装器需要 Node.js 22.20 或更新版本。本地抽帧、剪辑和替换音轨还需要 Python 3，以及可以在终端里直接调用的 `ffmpeg` 和 `ffprobe`。[FFmpeg 下载](https://ffmpeg.org/download.html)

Skill 本身是开源的，视频和音频生成需要你自己的模型账号或 API，相关费用以服务商的计费规则为准。下面以 Higgsfield 为例，你也可以分别配置两个模型的官方 API。

## 做第一条口播

第一次使用，建议先拿一小段口播来试。假设你想做一条相机介绍视频，可以准备：

- `speaker.jpg`：你在实际拍摄环境里的参考照片。
- `camera.jpg`：要介绍的相机参考图。如果只是普通口播，不需要产品图。
- 一份确认好的口播稿，以及你想用的音色。

配置好[模型接入](#模型接入)之后，把类似下面这段话直接发给 Agent 就行：

> 请用 ai-avatar 这个 Skill，通过 Higgsfield 帮我做一条 16:9 的相机口播视频。人物和房间参考 speaker.jpg，相机参考 camera.jpg。机位固定，右手握住机身，左手托住镜头。讲到「转」这个字的时候，用左手手指轻轻转一下光圈环。
>
> 台词：「这是我每天都带着的相机。你看，轻轻转一下这里，就能调光圈。」
>
> 完整说一遍，用我的「工作室」音色配音，最后给我一条 MP4 视频和一份单独的人声 WAV。

这里的「工作室」是示例音色名称，使用时换成你自己账号里登记的音色即可。

如果你用的是自己配置的 API，可以把模型接入方式改成「用 Gemini API 生成视频，用火山方舟北京区的 Seed Audio API 配音」，再告诉 Agent「用我提供的 `voice.wav` 作参考」。

如果你想先确认一下拍摄方案，不着急生成，也可以直接说：「先帮我把口播稿分段，确认一下数字的读法，再给我每一段的拍摄提示词。等我确认之后再生成。」

### 已有素材，从哪一步开始

不一定每次都要从参考图开始。如果你已经有生成好的口播视频，只想重新剪辑或者换个音色，也可以直接从对应的步骤开始，不用把之前的素材重新生成一遍。

| 你已经有的素材 | 还需要提供什么 | 可以交付什么 |
| --- | --- | --- |
| 人物与环境参考照 | 口播稿、指定音色；做产品演示时再加产品图和动作要求 | 带指定音色的 MP4 成片和独立人声 WAV |
| 带同期对白的视频原片 | 朗读稿，以及想调整的停顿或需要保留的动作 | 剪辑完成的 `picture-lock.mp4` |
| 已经剪好的 MP4 | 完整朗读稿、已登记的音色名或参考录音 | `seed-dry.wav` 和换好人声的 `final.mp4` |

## 模型接入

目前有两种接入方式：通过 Higgsfield 使用两个模型，或者直接调用 Google 和火山方舟（或 BytePlus）的官方 API。

### 方式一：通过 Higgsfield 使用

如果希望 Agent 帮你直接调用模型，可以安装 Higgsfield 的官方 CLI，并登录一个能够使用这两个模型的账号。提前在账号里准备好你要使用的音色。

```bash
npm install -g @higgsfield/cli
higgsfield auth login
higgsfield model get gemini_omni_flash_1_2
higgsfield model get seed_audio_1_5
```

最后两条命令用来查看模型当前支持的参数。[Higgsfield CLI 安装说明](https://higgsfield.ai/cli)

如果你更习惯在网页上自己生成，也没问题。让 Agent 帮你准备每一段的提示词，然后：

1. 在 Higgsfield 的视频生成页面选择 **Gemini Omni Flash 1.2 → References**，上传参考图，填入本段提示词，生成并下载视频原片。
2. 让 Agent 帮你剪好画面。
3. 在 **Audio → Seed Audio 1.5** 上传定剪视频，选择音色，填入完整朗读稿并导出 WAV。
4. 把 WAV 和定剪视频交给 Agent，完成音轨替换和最后的检查。

[Higgsfield 网页](https://higgsfield.ai) · [拍摄与配音提示词模板](skills/ai-avatar/references/prompts.md)

### 方式二：分别配置视频和配音 API

在 Google AI Studio 和火山方舟（或 BytePlus ModelArk）开通相应模型，把 `GEMINI_API_KEY` 和 `ARK_API_KEY` 配置在启动 Agent 的环境里。告诉 Agent 使用直连 API，并指定你使用的方舟区域。

| 工序 | 调用方法 |
| --- | --- |
| 生成视频 | 在 Google Interactions API 中选择 `gemini-omni-1.2-flash`，把照片作为参考图，与本段台词、动作提示词一起传入，保存带同期对白的视频为 `take-01.mp4`。[Google API 文档](https://ai.google.dev/gemini-api/docs/omni) |
| 配音 | 调用对应区域的 `POST /api/v3/contents/generations`。文本中写入完整朗读稿，定剪视频标记为 `reference_video`，音色样本标记为 `reference_audio`。使用服务能够读取的素材 URL，或按官方文档上传。将 `output_format` 设为 `wav`，`audio_config.sample_rate` 设为 `48000`，下载为 `seed-dry.wav`。[火山方舟示例](https://docs.volcengine.com/docs/ark/seed-audio-1-5?lang=zh) · [BytePlus 示例](https://docs.byteplus.com/en/docs/modelark/seed-audio-1-5) |

| 服务 | API 地址 | 模型 ID |
| --- | --- | --- |
| 火山方舟（北京） | `https://ark.cn-beijing.volces.com` | `doubao-seed-audio-1-5-261128` |
| BytePlus ModelArk（新加坡） | `https://ark.ap-southeast.bytepluses.com` | `dola-seed-audio-1-5-261128` |

和 Higgsfield 的方式一样，先把原片剪成 `picture-lock.mp4`，再用这一版视频去配音。两种接入方式共用同一套本地剪辑和换轨脚本。

## 怎样接好一个动作

我举个例子。假设第一段视频里，人物的左手已经托住镜头了。第二段如果又从抬手开始生成，即使台词剪得很连贯，观众也会看到同一个动作做了两遍。

<img src="assets/readme/match-cut.webp" width="100%" alt="动作接段示意。从左到右，废才托住镜头、选取剪点附近的握姿、在同一握姿上继续转动镜环。">

这时候可以从上一段里选一张靠近剪点的原帧，最好手部姿势、产品位置和人物视线都比较清楚。像图里蓝框标出来的那一帧，左手已经托稳镜头，就可以把它作为下一段的参考，让人物从这个姿势继续转动光圈环。

两段视频的台词也可以适当重叠几个字，这样剪辑的时候会多一些选择，最终只保留一遍就好。

具体怎么抽帧、怎么找剪点，以及怎么处理动作衔接，都写在了[剪辑说明](skills/ai-avatar/references/editing.md#持物动作跨段时)里。

### 交片前排查

| 遇到的问题 | 可以怎么解决 |
| --- | --- |
| 型号、单位或最后一个字读错了 | 先听原片里的对白。如果原片就读错了，优先修那一段视频；如果只是 WAV 里读错了，修改 Seed 的朗读稿，再配一次音。 |
| 同一个动作在剪点前后做了两遍 | 关掉声音，检查剪点两侧手的高度、握姿和运动方向是否一致。如果找不到合适的剪点，可以用前一段的原帧重新生成后一段。 |
| 声音比口型慢，或者有一句对不上 | 分别检查视频开头、剪点和最后一句。如果几个位置都是固定延迟，就按实测时间平移人声；如果只有某一句跑偏，就单独调整那一句。 |

如果只需要在本地替换音轨，也可以直接使用 Skill 里的脚本。下面的 `SKILL_DIR` 是 Skill 的安装目录，示例使用项目内的共享路径。运行前先确认配音内容正确、时长和定剪视频匹配。

```bash
SKILL_DIR=.agents/skills/ai-avatar
python3 "$SKILL_DIR/scripts/edit.py" finish picture-lock.mp4 seed-dry.wav final.mp4
```

如果测出来整条人声都比口型晚了 50 毫秒，在命令末尾加上 `--advance-ms 50` 即可。最终还是建议完整回看一遍视频，确认台词、动作和口型都没有明显问题。

## Skill 包含什么

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](skills/ai-avatar/SKILL.md) | 给 Agent 的完整制作说明，包括模型接入、台词分段、视频生成、审片和交付 |
| [prompts.md](skills/ai-avatar/references/prompts.md) | 首段拍摄、后续接段、中文数字读法和整条视频配音的提示词模板 |
| [editing.md](skills/ai-avatar/references/editing.md) | 如何找剪点、衔接动作、调整口播节奏和检查音画同步 |
| [inputs.py](skills/ai-avatar/scripts/inputs.py) | 校对分段台词、组装提示词、查询 Higgsfield 音色和核对生成任务回执 |
| [edit.py](skills/ai-avatar/scripts/edit.py) | 按帧提取参考图、拼接原片、替换音轨并验证画面 |

## 许可与配图

代码和说明文字采用 [MIT 许可证](LICENSE)，© 2026 废才俱乐部。本页的数字人肖像、制作流程图和动作接段示意图，均以我本人的正面照和手持相机的姿态为参考绘制。请使用自己有权使用的人物照片、产品图和音色素材。
