"""Check dialogue, prepare prompts, find cloned voices, and verify Higgsfield receipts."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


def content(path):
    value = Path(path).read_text(encoding="utf-8-sig").rstrip("\r\n")
    if not value.strip():
        raise ValueError(f"文件为空：{path}")
    return value


def check_lines(args):
    full = content(args.master).replace("\n", "")
    parts = "".join(content(path).replace("\n", "") for path in args.parts)
    if full != parts:
        index = next((i for i, (a, b) in enumerate(zip(full, parts)) if a != b), min(len(full), len(parts)))
        raise ValueError(f"第 {index + 1} 个字符开始不一致。原稿 {full[index:index+18]!r}，分段 {parts[index:index+18]!r}")
    print(f"{len(args.parts)} 段已还原原稿。")


def make_prompt(args):
    instructions, words = content(args.directions), content(args.dialogue)
    quoted = f"“{words}”"
    if quoted in instructions or instructions == words:
        raise ValueError("方向说明中已有完整台词，请直接使用已确认的提示词，或只保留说明。")
    print(f"{instructions}\n\n{quoted}")


def resolve_voice(args):
    matches, seen = {}, set()
    cursor = None
    while True:
        cmd = ["higgsfield", "voices", "list", "--size", "100", "--json"]
        if cursor:
            cmd.extend(["--cursor", cursor])
        page = json.loads(subprocess.check_output(cmd, text=True))
        for voice in page["items"]:
            if voice["name"] == args.name and voice.get("voice_type") == "element":
                matches[voice["id"]] = voice
        cursor = page.get("cursor")
        if not cursor:
            break
        if cursor in seen:
            raise ValueError("音色列表重复返回同一游标，未能核实所有同名音色。")
        seen.add(cursor)
    ready = [v for v in matches.values() if v.get("status") == "completed"
             and (args.id is None or args.id == v["id"])]
    if len(ready) != 1:
        available = ", ".join(f"{v['id']} ({v.get('status')})" for v in matches.values()) or "无"
        raise ValueError(f"需要定位唯一可用的克隆音色「{args.name}」。同名候选：{available}")
    print(ready[0]["id"])


def verify_receipt(args):
    payload = json.loads(content(args.receipt))
    if isinstance(payload, list):
        if len(payload) != 1:
            raise ValueError("该回执应对应单次生成的一条结果。")
        payload = payload[0]
    p = payload["params"]
    omni = args.stage == "omni"
    model = "gemini_omni_flash_1_2" if omni else "seed_audio_1_5"
    roles = ["image" if omni else "video"] * len(args.ref)
    media = p["medias"]
    expected = {"mode": "reference-to-video" if omni else "generate",
                "batch_size": 1, "prompt": content(args.prompt)}
    if omni:
        if args.seconds is None:
            raise ValueError("Omni 回执需要对照 --seconds。")
        expected.update(duration=args.seconds, resolution=args.resolution, aspect_ratio=args.aspect)
    else:
        if len(args.ref) != 1 or not args.voice_id:
            raise ValueError("Seed 回执需要一个定剪视频 ID 以及 --voice-id。")
        expected.update(voice_id=args.voice_id, voice_type="element", format="wav", sample_rate=48000)
    checks = {"model": payload.get("job_type") == model, "status": payload.get("status") == "completed",
              "result_url": bool(payload.get("result_url")), "roles": [m.get("role") for m in media] == roles,
              "reference IDs": [m["data"].get("id") for m in media] == args.ref}
    for key, value in expected.items():
        checks[key] = p.get(key) == value
    if not omni and p.get("voice"):
        checks["resolved voice"] = p["voice"].get("id") == args.voice_id
    failed = [label for label, ok in checks.items() if not ok]
    if failed:
        raise ValueError("回执不匹配：" + ", ".join(failed))
    print(payload["result_url"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    lines = subs.add_parser("lines", help="Compare a master script with the concatenation of its parts")
    lines.add_argument("master")
    lines.add_argument("parts", nargs="+")
    lines.set_defaults(run=check_lines)
    prompt = subs.add_parser("prompt", help="Append a single, clearly delimited spoken script")
    prompt.add_argument("directions")
    prompt.add_argument("dialogue")
    prompt.set_defaults(run=make_prompt)
    voice = subs.add_parser("voice", help="Resolve a ready custom voice by exact name (read-only)")
    voice.add_argument("name")
    voice.add_argument("--id", help="Disambiguate two user-confirmed voices with the same name")
    voice.set_defaults(run=resolve_voice)
    receipt = subs.add_parser("receipt", help="Validate a completed CLI job and print its result URL")
    receipt.add_argument("stage", choices=["omni", "dub"])
    receipt.add_argument("receipt")
    receipt.add_argument("prompt")
    receipt.add_argument("--ref", action="append", required=True, help="Actual upload IDs in submission order")
    receipt.add_argument("--seconds", type=int)
    receipt.add_argument("--aspect", default="16:9")
    receipt.add_argument("--resolution", default="720p")
    receipt.add_argument("--voice-id")
    receipt.set_defaults(run=verify_receipt)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
