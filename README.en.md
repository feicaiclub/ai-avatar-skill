## About Feicai Club

I share hands-on tutorials on AI video production, agents, and AI workflows on Bilibili and YouTube. The project files, complete workflows, and member community are available through Feicai Club.

If you find this project useful, feel free to give it a star. If you run into a problem or have a better way to make these videos, open an issue on GitHub. I'd love to hear about it.

[Visit Feicai Club](https://www.feicaiclub.cn) · [Bilibili tutorials](https://space.bilibili.com/3546566589679687) · [YouTube](https://www.youtube.com/@feicaiclub)

<a href="https://www.feicaiclub.cn"><img src="https://raw.githubusercontent.com/feicaiclub/knowledge-easy/72b9b5bc71a460aaef7dc2fbbe55b0d1d0ca703f/assets/readme/feicai-club.jpg" width="100%" alt="Feicai Club (废才俱乐部) · Visit the community for AI builders"></a>

---

# AI Avatar · A skill for AI talking-head videos

[简体中文](README.md) · **English**　|　[Install](#install) · [Make your first clip](#make-your-first-clip) · [Model access](#model-access)

Getting an AI avatar to talk is relatively easy. Turning that into a video you'd actually want to publish is a different story.

Say you're making a product review in your own voice. You want the speaker to pick up the product at just the right moment and demonstrate it while talking. If the script is long enough to need several takes, how do you keep the speaker, setting, and gestures consistent across cuts? And when the model mispronounces a product name, a number, or a foreign word, replacing the voice alone may not fix the lip sync.

I put together this skill to help with that entire process, and I'm sharing it here as an open-source project.

You can use it directly in agents like Claude Code, Codex, and Cursor. Give the agent a reference photo of the speaker in their filming environment, a script, and a voice to use. For a product demo, add a product photo and describe the actions you want. The agent helps you generate the footage, edit it, and dub it, delivering **a finished MP4 and a separate 48 kHz voice WAV file**.

<img src="assets/readme/avatar-portrait.webp" width="100%" alt="Feicai with his compact camera, shown in warm studio light alongside a cobalt halftone digital portrait">

## From reference photos to the final cut

The workflow uses two models: **Gemini Omni 1.2 Flash** and **Seed Audio 1.5**.

The idea is to use Omni to generate the performance first, edit the footage, and then use Seed to dub the finished edit in your chosen voice. That editing step matters, especially when you're stitching several AI-generated takes together.

<img src="assets/readme/production-workflow.webp" width="100%" alt="Use the speaker, setting, and product photos with the script to generate a performance in Omni, edit the footage, then dub to picture with Seed and export MP4 and WAV.">

Here's how it works:

1. **Break down the script.** Estimate the running time based on how the lines are actually spoken. Keep it in one take if you can; otherwise, split it at natural breaths or the end of a thought. Check the pronunciation of product names, numbers, and units in advance. In Mandarin, for example, “43” in a model name may be read digit by digit, while “43 mm” is read as a measurement. A script checker makes sure the split dialogue hasn't dropped or duplicated any text.
2. **Generate the footage with Gemini Omni 1.2 Flash.** Use reference photos of the speaker, setting, and product to generate a performance with the requested dialogue and gestures. When you need another take, extract a frame near the planned cut and include it with the original photos to help match the pose and movement. The footage includes synchronized dialogue and is generated at 720p by default.
3. **Edit the footage.** Assemble the takes, tighten unnecessary pauses, match gestures across cuts, and get the pacing right. Check that the entire script is spoken and that the movements and lip sync look right. Once you're happy with the picture, save it as `picture-lock.mp4`.
4. **Dub the video with Seed Audio 1.5.** Give Seed the full edited video, the spoken script, and the voice you want to use. It generates a new voice track against the speaker's mouth movements and pauses. Save it as `seed-dry.wav`, replace the original audio, and export `final.mp4`. The finishing script verifies that the encoded picture and frame timing are preserved when replacing the soundtrack.

One important thing: **if Omni mispronounces a word in the original take, fix that take first.** The mouth movements were generated for the original pronunciation, so swapping in the correct audio later may not solve the problem. Seed generates the audio in this workflow; it doesn't redraw the speaker's mouth.

## Install

Open the project directory where you plan to make your video and run:

```bash
npx skills add feicaiclub/ai-avatar-skill
```

The installer detects available agents. You can choose your target in an interactive terminal or ask your agent to run the installer for you. The same command works with Claude Code, Codex, Cursor, OpenCode, Gemini CLI, and GitHub Copilot. [Supported agents and installation paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

To install for all supported agents in the current project, add `--all`:

```bash
npx skills add feicaiclub/ai-avatar-skill --all
```

By default, the skill is installed in the current project. Add `-g` to use it across projects. You can also install it manually by copying the entire [ai-avatar directory](skills/ai-avatar) into the skill directory of any compatible Agent Skills client.

Once it's installed, start a new conversation and ask your agent to use the `ai-avatar` skill.

Agents that share the `.agents/skills/` directory read the same copy of the skill. If the installer reports `project directory not found` for a client, initialize that client in the current project and run the installer again to create the link. [More installation options](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)

**Requirements:** The installer needs Node.js 22.20 or later. Local frame extraction, editing, and audio replacement also require Python 3, with `ffmpeg` and `ffprobe` available in your terminal. [Download FFmpeg](https://ffmpeg.org/download.html)

The skill itself is open source. Video and audio generation require your own model account or API credentials, and usage costs depend on the providers. The example below uses Higgsfield, but you can also connect the two model APIs directly.

## Make your first clip

I'd suggest starting with a short script. Let's say you're making a camera demo. Prepare:

- `speaker.jpg`: a reference photo of yourself in the actual filming environment.
- `camera.jpg`: a photo of the camera you want to demonstrate. You don't need a product photo for a regular talking-head clip.
- Your final script and the voice you want to use.

Once you've set up [model access](#model-access), send your agent something like this:

> Use the ai-avatar skill with Higgsfield to make a 16:9 camera demo. Use speaker.jpg as the reference for me and the room, and camera.jpg for the camera. Keep the camera position fixed. My right hand holds the camera body and my left hand supports the lens. When I say “turn,” have my left fingertips gently turn the aperture ring.
>
> Script: “I carry this camera every day. See how a little turn of this ring changes the aperture?”
>
> Say the full script once, dub it with my “Studio voice,” and give me an MP4 and a separate voice WAV.

Replace “Studio voice” with the name of a voice you've registered in your account.

If you're using the model APIs directly, ask for “the Gemini API for video and BytePlus ModelArk in Singapore for Seed Audio,” and tell the agent to use your `voice.wav` as the voice reference.

You can also ask to review the plan before generating anything: “Show me how you'd split the script, how the numbers should be pronounced, and the prompt for each take. Wait for my approval before generating.”

### Start from the material you have

You don't have to start with reference photos every time. If you already have the footage and just want to recut it or change the voice, you can pick up from the relevant stage without regenerating the earlier material.

| What you already have | What else to provide | What you'll get |
| --- | --- | --- |
| A reference photo of the speaker in the setting | The script and chosen voice; add a product photo and action instructions for a demo | A finished MP4 in the chosen voice and a separate voice WAV |
| Footage with its original synchronized dialogue | The spoken script, pauses to tighten, or gestures to preserve | An edited `picture-lock.mp4` |
| An edited MP4 | The full spoken script and a registered voice name or reference recording | `seed-dry.wav` and the revoiced `final.mp4` |

## Model access

There are two ways to access the models: use both through Higgsfield, or connect directly to the official APIs from Google and Volcengine Ark (or BytePlus).

### Option 1: Use Higgsfield

To let your agent run generation jobs, install the official Higgsfield CLI and sign in to an account with access to both models. Make sure the voice you want to use is available in that account.

```bash
npm install -g @higgsfield/cli
higgsfield auth login
higgsfield model get gemini_omni_flash_1_2
higgsfield model get seed_audio_1_5
```

The last two commands show the parameters currently available for each model. [Higgsfield CLI setup](https://higgsfield.ai/cli)

If you prefer generating on the website yourself, that's fine too. Ask the agent to prepare the prompt for each take, then:

1. In the Higgsfield video generator, choose **Gemini Omni Flash 1.2 → References**, upload the reference photos, enter the prompt for the take, and download the generated footage.
2. Have your agent edit the footage.
3. In **Audio → Seed Audio 1.5**, upload the edited video, select a voice, enter the full spoken script, and export a WAV.
4. Give the WAV and the edited video back to the agent to replace the soundtrack and check the final export.

[Higgsfield website](https://higgsfield.ai) · [Shot and dubbing prompt templates](skills/ai-avatar/references/prompts.md)

### Option 2: Connect the model APIs directly

Enable the corresponding models in Google AI Studio and Volcengine Ark (or BytePlus ModelArk). Set `GEMINI_API_KEY` and `ARK_API_KEY` in the environment that launches your agent. Tell the agent to use direct API access and specify your Ark region.

| Stage | Request |
| --- | --- |
| Generate video | Select `gemini-omni-1.2-flash` in Google's Interactions API. Pass the reference photos along with the dialogue and action instructions for the take. Save the video with its original dialogue as `take-01.mp4`. [Google API documentation](https://ai.google.dev/gemini-api/docs/omni) |
| Dub the video | Call your region's `POST /api/v3/contents/generations` endpoint. Include the full spoken script in the text prompt, the edited video as `reference_video`, and the voice sample as `reference_audio`. Use media URLs the provider can access or its documented upload method. Set `output_format` to `wav` and `audio_config.sample_rate` to `48000`, then download the result as `seed-dry.wav`. [Volcengine example](https://docs.volcengine.com/docs/ark/seed-audio-1-5?lang=zh) · [BytePlus example](https://docs.byteplus.com/en/docs/modelark/seed-audio-1-5) |

| Service | API endpoint | Model ID |
| --- | --- | --- |
| Volcengine Ark (Beijing) | `https://ark.cn-beijing.volces.com` | `doubao-seed-audio-1-5-261128` |
| BytePlus ModelArk (Singapore) | `https://ark.ap-southeast.bytepluses.com` | `dola-seed-audio-1-5-261128` |

As with Higgsfield, edit the original takes into `picture-lock.mp4` before sending that version for dubbing. Both approaches use the same local editing and audio replacement scripts.

## Match a gesture across a cut

Here's an example. In the first take, the speaker's left hand is already supporting the lens. If the second take begins with the speaker reaching for it again, the audience will see the same gesture twice, even if the dialogue flows perfectly.

<img src="assets/readme/match-cut.webp" width="100%" alt="Three illustrated frames of Feicai holding a camera. His left hand supports the lens, a reference frame records that grip, then the fingers continue to turn the ring.">

Pick a reference frame close to the planned cut in the first take, preferably one with a clear hand position, product orientation, and eyeline. The frame marked in blue above is a good example: the left hand is already supporting the lens, so the next take can continue the motion by turning the aperture ring from that position.

You can also repeat a short phrase across the two takes to give yourself more room to edit. Just keep one reading of it in the final cut.

For details on extracting frames, choosing cut points, and matching movements, see the [gesture-matching guide](skills/ai-avatar/references/editing.md#持物动作跨段时).

### Check the export

| Problem | What to try |
| --- | --- |
| A model number, unit, or final syllable is mispronounced | Listen to the original dialogue first. If the mistake is in the original take, fix that take. If it only appears in the WAV, correct the spoken script and redo the dub with Seed. |
| The same gesture happens twice across a cut | Watch the cut on mute. Look for matching hand height, grip, and direction of movement. If you can't find a suitable cut, use a frame from the first take as a reference to regenerate the second. |
| The voice is late, or one line is out of sync | Check the opening, a cut, and the last line. If the delay is constant, shift the voice by the measured offset. If only one line is off, adjust that line separately. |

If you only need to replace the soundtrack locally, you can use the included script. Set `SKILL_DIR` to your installed skill directory; the example below uses the shared project path. Make sure the new voice track is correct and its timing matches the edited video before running it.

```bash
SKILL_DIR=.agents/skills/ai-avatar
python3 "$SKILL_DIR/scripts/edit.py" finish picture-lock.mp4 seed-dry.wav final.mp4
```

If the entire voice track is 50 ms late, for example, append `--advance-ms 50` to the command. I still recommend watching the final export from start to finish to check the dialogue, gestures, and lip sync.

## Inside the skill

| File | What it does |
| --- | --- |
| [SKILL.md](skills/ai-avatar/SKILL.md) | Production instructions for the agent, covering model access, script splitting, generation, review, and delivery |
| [prompts.md](skills/ai-avatar/references/prompts.md) | Prompt templates for the first take, subsequent takes, Mandarin number pronunciation, and the final dub |
| [editing.md](skills/ai-avatar/references/editing.md) | How to choose cuts, match gestures, adjust pacing, and check audio-video sync |
| [inputs.py](skills/ai-avatar/scripts/inputs.py) | Check dialogue splits, assemble prompts, look up Higgsfield voices, and verify generation job receipts |
| [edit.py](skills/ai-avatar/scripts/edit.py) | Extract reference frames, join takes, replace the soundtrack, and verify the picture |

## License and artwork

The code and documentation text are available under the [MIT License](LICENSE), © 2026 Feicai Club. The avatar portrait, workflow diagram, and match-cut illustrations were made using my own portrait and camera-handling references. Please use photos, product images, and voice samples you have the right to use.
