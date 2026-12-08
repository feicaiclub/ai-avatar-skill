<a href="https://www.feicaiclub.cn"><img src="https://raw.githubusercontent.com/feicaiclub/knowledge-easy/72b9b5bc71a460aaef7dc2fbbe55b0d1d0ca703f/assets/readme/feicai-club.jpg" width="100%" alt="Feicai Club (废才俱乐部) · Visit the community for AI builders"></a>

**Feicai Club · 废才俱乐部**　I share hands-on filmmaking tutorials on Bilibili and YouTube. The club is where you can get each episode’s project resources, work through the full production process, and compare notes with other people making AI films.

[Visit Feicai Club](https://www.feicaiclub.cn) · [Bilibili tutorials](https://space.bilibili.com/3546566589679687) · [YouTube](https://www.youtube.com/@feicaiclub)

# AI Avatar · A talking-head video skill

[简体中文](README.md) · **English**　|　[Install](#install) · [Make your first clip](#make-your-first-clip) · [Model access](#model-access)

Give your agent a photo of the speaker in their setting, a script, and a voice. For a product demo, add a photo of the object and tie the gesture to a word in the script. The skill guides the shoot, edit, and dub, delivering **a finished MP4** and **a separate 48 kHz voice track**.

<img src="assets/readme/avatar-portrait.webp" width="100%" alt="Feicai with his compact camera, shown in warm studio light alongside a cobalt halftone digital portrait">

## Install

Run this in your production project.

```bash
npx skills add feicaiclub/ai-avatar-skill
```

The installer detects available agents. In an interactive terminal you can choose the targets. When run inside an agent, the installer can select it automatically. The same command works for Cursor, OpenCode, Gemini CLI, GitHub Copilot, Claude Code, and Codex. [Supported agents and install paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

To install for every agent supported by the installer in the current project, use `--all`.

```bash
npx skills add feicaiclub/ai-avatar-skill --all
```

Clients that share `.agents/skills/` read the same copy. If the installer reports `project directory not found` for a client, initialize that client in the project and rerun the command to create its link.

The default scope is the current project. Add `-g` to use the skill across projects. For a manual install in a tool that supports Agent Skills, copy the whole [ai-avatar directory](skills/ai-avatar) into its skill directory. Start a new conversation and ask for `ai-avatar` by name. [Installer options](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)

The installer requires Node.js 22.20 or later. Local frame extraction, editing, and audio replacement also use Python 3 and the `ffmpeg` and `ffprobe` commands. [FFmpeg downloads](https://ffmpeg.org/download.html)

## Make your first clip

For a first shoot, prepare `speaker.jpg` (you in the actual setting), `camera.jpg` (the product), and the words you want to say. Set up model access, then send this prompt. Replace “Studio voice” with the name of the voice registered in your account. [Model access](#model-access)

> Use the ai-avatar skill with Higgsfield to shoot a 16:9 camera demo. Use speaker.jpg for me and the room, and camera.jpg for the product. Lock the shot. My right hand grips the camera body and my left supports the lens. On the word “turn,” my left fingertips turn the aperture ring. My script is “I carry this camera every day. Watch how a small turn of this ring changes the aperture.” Say it once, dub it with my “Studio voice,” and deliver an MP4 and a separate voice WAV.

For direct access, ask for “the Gemini API for video and BytePlus ModelArk in Singapore for Seed Audio.” Replace the registered voice with “use my `voice.wav` as the voice reference.” To preview the plan, ask “Give me the line breaks, pronunciations, and shot prompts first. Wait for my review before generating.”

### Start from the material you have

| You have | Give the agent | What you can get directly |
| --- | --- | --- |
| A photo of the speaker in the setting | Approved script and chosen voice. For a demo, also give the product photo and gesture. | Finished video in the chosen voice and an isolated voice track |
| Takes with their original dialogue | The spoken script, plus the pauses to shorten or gestures to preserve | An edited `picture-lock.mp4` |
| A locked MP4 | Full spoken script and a registered voice name or reference recording | `seed-dry.wav` and the revoiced `final.mp4` |

## From reference photos to the final cut

<img src="assets/readme/production-workflow.webp" width="100%" alt="Four production stages. Combine the photos and script, film the performance with Omni, lock the edit, then dub to picture with Seed and deliver MP4 and WAV.">

- **Fit the take to the words.** Keep a short script in one shot. For longer scripts, estimate duration from how the words are spoken and split at a complete thought. A Mandarin model number ending in “43” might be read digit by digit, while “43 mm” is a measurement. The script checker catches missing or repeated text across takes.
- **Carry a gesture across a cut.** Pick a frame near the cut where the grip and eyeline are clear. Give the next take that frame alongside the original reference photos. The speaker can repeat a short phrase on set, then the editor keeps it once in the cut.
- **Record the final voice against the edit.** Settle the pace, breaths, and hand movement before dubbing the full cut. Start with existing takes for a recut, or with a locked MP4 for a voice change. The finishing script checks the encoded picture and frame timing after it replaces the soundtrack.

## Models

| Model | Job | Output |
| --- | --- | --- |
| **Gemini Omni 1.2 Flash** | Uses the speaker, setting, and product photos to generate a performance with the requested words and actions | A take with synchronized dialogue, 720p by default |
| **Seed Audio 1.5** | Uses the locked cut and the chosen voice to perform the full script against the speaker’s mouth movements and pauses | A 48 kHz voice WAV |

## Model access

### Use Higgsfield

**Let your agent run the jobs.** Install the official CLI, sign in to an account with access to both models, and have your voice ready in that account. The last two commands show the parameters available for each model. [Higgsfield CLI setup](https://higgsfield.ai/cli)

```bash
npm install -g @higgsfield/cli
higgsfield auth login
higgsfield model get gemini_omni_flash_1_2
higgsfield model get seed_audio_1_5
```

**Use the website yourself.** Ask the agent to prepare a prompt for each take. In the video generator, choose **Gemini Omni Flash 1.2 → References**, add the photos and the take prompt, then download the footage. Once you have a locked cut, open **Audio → Seed Audio 1.5**, add the cut, voice, and full script, and export a WAV. Give the WAV and locked cut back to the agent to finish. [Higgsfield](https://higgsfield.ai) · [Shot and dubbing prompts](skills/ai-avatar/references/prompts.md)

### Connect the two model APIs yourself

Enable the video model in Google AI Studio and the audio model in Volcengine Ark or BytePlus ModelArk. Set `GEMINI_API_KEY` and `ARK_API_KEY` in the environment that launches your agent. Ask for direct API access and name your Ark region so the agent can call each provider.

| Stage | Request |
| --- | --- |
| Shoot the take | Select `gemini-omni-1.2-flash` in Google’s Interactions API. Send the photos as visual references with the shot direction and the lines for this take. Save the video with its original dialogue as `take-01.mp4`. [Google API examples](https://ai.google.dev/gemini-api/docs/omni) |
| Dub the locked cut | Send three inputs to your region’s `POST /api/v3/contents/generations` endpoint. Supply a text prompt with the full spoken script, the locked MP4 as `reference_video`, and the voice sample as `reference_audio`. Use media URLs the provider can read or its documented upload method. Set `output_format` to `wav` and `audio_config.sample_rate` to `48000`. Download the result as `seed-dry.wav`. [Volcengine example](https://docs.volcengine.com/docs/ark/seed-audio-1-5?lang=zh) · [BytePlus example](https://docs.byteplus.com/en/docs/modelark/seed-audio-1-5) |

For Volcengine Ark in Beijing, use `https://ark.cn-beijing.volces.com` and model ID `doubao-seed-audio-1-5-261128`. For BytePlus in Singapore, use `https://ark.ap-southeast.bytepluses.com` and `dola-seed-audio-1-5-261128`. Between the two calls, edit the downloaded takes into `picture-lock.mp4` and send that version for dubbing.

## Match a gesture across a cut

<img src="assets/readme/match-cut.webp" width="100%" alt="Three illustrated frames of Feicai holding a camera. His left hand grips the lens, a frame records that grip, then the fingers continue to turn the ring.">

Watch where the left fingertips meet the lens ring. The blue corners in the middle mark a good reference frame, with the hand already supporting the lens. Start the next take with the same grip and continue the turn. On playback, the hand should reach the lens once. If the takes share a phrase, keep one reading in the edit. [Gesture-matching guide](skills/ai-avatar/references/editing.md#持物动作跨段时)

### Check the export

| What you notice | Where to look |
| --- | --- |
| A model number, unit, or final syllable sounds wrong | Listen to the original take. If the error is there, fix that take. If it first appears in the WAV, correct the spoken script for Seed and redo the dub. |
| The hand reaches for the object twice | Watch the cut on mute. Match the height, grip, and direction on either side. If the poses never match, use a frame from the first take to reshoot the second. |
| The voice consistently lands late | Check the opening, a cut, and the last line. If the offset is the same at all three, advance the voice by the measured amount. If a single line drifts, align that line separately. |

To replace the soundtrack locally, run this from the production project root. Set `SKILL_DIR` to the installed skill directory. The example uses the shared project path. If the voice measures 50 ms late throughout, append `--advance-ms 50`.

```bash
SKILL_DIR=.agents/skills/ai-avatar
python3 "$SKILL_DIR/scripts/edit.py" finish picture-lock.mp4 seed-dry.wav final.mp4
```

## Inside the skill

| File | What it does |
| --- | --- |
| [SKILL.md](skills/ai-avatar/SKILL.md) | The agent’s production instructions, from choosing a starting point to reviewing the export |
| [prompts.md](skills/ai-avatar/references/prompts.md) | Prompt templates for the first take, the next take, Mandarin numbers, and the final dub |
| [editing.md](skills/ai-avatar/references/editing.md) | How to match a gesture, tighten a pause, choose a cut, and check sync |
| [inputs.py](skills/ai-avatar/scripts/inputs.py) | Check dialogue splits, assemble prompts, look up Higgsfield voices, and verify job receipts |
| [edit.py](skills/ai-avatar/scripts/edit.py) | Extract a reference frame, join takes, and replace the soundtrack with picture verification |

## License and artwork

Code and documentation text are available under the [MIT License](LICENSE), © 2026 Feicai Club. The portrait, production diagram, and match-cut illustrations were made using Feicai’s own portrait and camera-handling references.
