<a href="https://www.feicaiclub.cn"><img src="https://raw.githubusercontent.com/feicaiclub/knowledge-easy/72b9b5bc71a460aaef7dc2fbbe55b0d1d0ca703f/assets/readme/feicai-club.jpg" width="680" alt="Feicai Club (废才俱乐部) · Visit the community for AI builders"></a>

**Feicai Club · 废才俱乐部**　I share hands-on filmmaking tutorials on Bilibili and YouTube. The club is where you can get each episode’s project resources, work through the full production process, and compare notes with other people making AI films.

[Visit Feicai Club](https://www.feicaiclub.cn) · [Bilibili tutorials](https://space.bilibili.com/3546566589679687) · [YouTube](https://www.youtube.com/@feicaiclub)

# AI Avatar · A talking-head video skill

[简体中文](README.md) · **English**

Give your agent a photo of the speaker in their setting, a script, and a voice. For a product demonstration, add a photo of the object and describe what the speaker should do with it. The skill guides the agent through shooting, editing, and dubbing to deliver **a finished MP4** and **a separate 48 kHz voice track**.

```mermaid
flowchart TD
    A["Speaker and setting · optional product photo · lines for this take"] --> B["Omni films the performance with dialogue"]
    B --> C["Cut on breaths and gestures to lock the picture"]
    C --> D["Seed dubs the locked cut"]
    V["Chosen voice · full spoken script"] --> D
    D --> W["Isolated voice WAV"]
    C --> M["Finished MP4"]
    W -->|Replace the dialogue track| M
```

## How it handles a take

- **Fit the take to the words.** Keep a short script in one shot. For longer scripts, estimate duration from how the words are spoken and split at a complete thought. A Mandarin model number ending in “43” might be read digit by digit, while “43 mm” is a measurement. The script checker catches missing or repeated text across takes.
- **Carry a gesture across a cut.** Pick a frame near the cut where the grip and eyeline are clear. Give the next take that frame alongside the original reference photos. The speaker can repeat a short phrase on set, then the editor keeps it once in the cut.
- **Record the final voice against the edit.** Settle the pace, breaths, and hand movement before dubbing the full cut. Start with existing takes for a recut, or with a locked MP4 for a voice change. The finishing script checks the encoded picture and frame timing after it replaces the soundtrack.

### Inside the skill

| File | What it does |
| --- | --- |
| [SKILL.md](skills/ai-avatar/SKILL.md) | The agent’s production instructions, from choosing a starting point to reviewing the export |
| [prompts.md](skills/ai-avatar/references/prompts.md) | Prompt templates for the first take, the next take, Mandarin numbers, and the final dub |
| [editing.md](skills/ai-avatar/references/editing.md) | How to match a gesture, tighten a pause, choose a cut, and check sync |
| [inputs.py](skills/ai-avatar/scripts/inputs.py) | Check dialogue splits, assemble prompts, look up Higgsfield voices, and verify job receipts |
| [edit.py](skills/ai-avatar/scripts/edit.py) | Extract a reference frame, join takes, and replace the soundtrack with picture verification |

## Models

| Model | Job | Output |
| --- | --- | --- |
| **Gemini Omni 1.2 Flash** | Uses the speaker, setting, and product photos to generate a performance with the requested words and actions | A take with synchronized dialogue, 720p by default |
| **Seed Audio 1.5** | Uses the locked cut and the chosen voice to perform the full script against the speaker’s mouth movements and pauses | A 48 kHz voice WAV |

## Install

Run the command below in your production project. The installer requires Node.js 22.20 or later. Local editing uses Python 3 and FFmpeg, with both `ffmpeg` and `ffprobe` on your path. [Installer guide](https://github.com/vercel-labs/skills) · [FFmpeg downloads](https://ffmpeg.org/download.html)

```bash
npx skills add feicaiclub/ai-avatar-skill --skill ai-avatar -a codex
```

For Claude Code, change the final `codex` to `claude-code`. Add `-g` to install across projects. To install manually, copy the entire [ai-avatar directory](skills/ai-avatar) into your project as `.agents/skills/ai-avatar/` for Codex or `.claude/skills/ai-avatar/` for Claude Code. Start a new chat in the project and ask for `ai-avatar` by name.

## Choose how to run the models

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

## Make your first clip

Put your own `speaker.jpg` (the speaker in the actual setting) and `lamp.jpg` (the product) in the production directory. Send this prompt, substituting the name of your registered voice for “Desk voice.”

> Use $ai-avatar with Higgsfield to make a 16:9 desk lamp demo. Use speaker.jpg for the person and room, and lamp.jpg for the product. Keep the camera fixed. When I say “tilt,” have me reach over and tilt the lamp head down a little. My script is “I use this lamp every day. When I read at night, I tilt the head down a little.” Say it once, in full. Dub it with my “Desk voice” and deliver an MP4 and a separate voice WAV.

For direct APIs, replace “with Higgsfield” with “use the Gemini API for video and BytePlus ModelArk in Singapore for Seed Audio.” Replace the registered voice name with “use my `voice.wav` recording as the voice reference.”

For a longer script, the reach and the tilt can span two takes.

```mermaid
flowchart LR
    A["Take 1 · hand reaches the lamp head"] --> B["Extract a frame near the cut"]
    B --> C["Take 2 · same grip, tilt continues down"]
```

Listen once for the words, then watch on mute to check that the hand reaches for the lamp only once. When the picture is locked, ask the agent to dub that version. To do the last step yourself, run this from the project root with a project-local Codex installation.

```bash
python3 .agents/skills/ai-avatar/scripts/edit.py finish picture-lock.mp4 seed-dry.wav final.mp4
```

## License

Code and documentation are available under the [MIT License](LICENSE), © 2026 Feicai Club.
