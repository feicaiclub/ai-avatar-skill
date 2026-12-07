"""Extract a native pose, trim and join reviewed takes, or replace a picture's soundtrack."""

import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from fractions import Fraction


def ffmpeg(args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


def probe(path, *args):
    cmd = ["ffprobe", "-v", "error", *args, "-of", "json", str(path)]
    return json.loads(subprocess.check_output(cmd, text=True))


def video(path):
    streams = probe(path, "-select_streams", "v:0", "-show_streams")["streams"]
    if not streams:
        raise ValueError(f"找不到画面轨：{path}")
    return streams[0]


def timeline(path, stream):
    frames = probe(path, "-select_streams", "v:0", "-show_frames", "-show_entries",
                   "frame=best_effort_timestamp_time,duration_time,pkt_duration_time")["frames"]
    times = [float(f["best_effort_timestamp_time"]) for f in frames]
    if not times:
        raise ValueError(f"视频没有可解码画帧：{path}")
    if stream.get("duration_ts") is not None:
        length = float(int(stream["duration_ts"]) * Fraction(stream["time_base"]))
    else:
        last = frames[-1].get("duration_time") or frames[-1].get("pkt_duration_time")
        step = float(last) if last else float(1 / Fraction(stream["avg_frame_rate"]))
        length = times[-1] - times[0] + step
    return [t - times[0] for t in times] + [length]


def pose(args, dest):
    if args.index < 0 or dest.suffix.lower() != ".png":
        raise ValueError("使用非负原始帧号和 PNG 输出路径。")
    ffmpeg(["-i", args.video, "-map", "0:v:0", "-vf", f"select=eq(n\\,{args.index})",
            "-frames:v", "1", "-fps_mode", "passthrough", dest])
    if not dest.is_file():
        raise ValueError("该帧号超出了原片范围。")


def join(args, dest):
    command, filters, pairs = [], [], []
    first, first_format = None, None
    for i, (media, start, stop) in enumerate(args.take):
        stream = video(media)
        shape = tuple(stream.get(k) for k in ("width", "height", "sample_aspect_ratio", "pix_fmt",
                                               "color_space", "color_transfer", "color_primaries", "color_range"))
        if first is None:
            first, first_format = stream, shape
        elif shape != first_format:
            raise ValueError("两段画幅或色彩参数不同。先核实素材与拟采用的剪辑方式。")
        edges = timeline(media, stream)
        begin = int(start)
        end = len(edges) - 1 if stop == "end" else int(stop)
        if not 0 <= begin < end < len(edges):
            raise ValueError(f"无效帧范围：{media} [{begin}, {end})")
        left, right = edges[begin], edges[end]
        duration = right - left
        feather = min(.005, duration / 4)
        command.extend(["-i", media])
        filters.append(f"[{i}:v:0]trim=start_frame={begin}:end_frame={end},setpts=PTS-STARTPTS[v{i}]")
        filters.append(f"[{i}:a:0]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,"
                       f"atrim=start={left:.9f}:end={right:.9f},asetpts=PTS-STARTPTS,"
                       f"apad,atrim=duration={duration:.9f},afade=t=in:d={feather:.6f},"
                       f"afade=t=out:st={duration-feather:.9f}:d={feather:.6f}[a{i}]")
        pairs.append(f"[v{i}][a{i}]")
    filters.append("".join(pairs) + f"concat=n={len(pairs)}:v=1:a=1[v][a]")
    command.extend(["-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-bf", "0",
                    "-fps_mode:v", "vfr", "-enc_time_base:v", "1/90000", "-video_track_timescale", "90000"])
    for field, option in (("color_space", "-colorspace"), ("color_transfer", "-color_trc"),
                          ("color_primaries", "-color_primaries"), ("color_range", "-color_range")):
        value = first.get(field)
        if value and value not in ("unknown", "unspecified", "reserved"):
            command.extend([option, value])
    ffmpeg([*command, "-c:a", "aac", "-ar", "48000", "-b:a", "256k", "-movflags", "+faststart", dest])


def picture_digest(path):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-map", "0:v:0", "-c:v", "copy",
           "-f", "hash", "-hash", "sha256", "-"]
    return subprocess.check_output(cmd)


def has_audible_tail(path, trim):
    # Only inspect sound that would be discarded. A few milliseconds of codec
    # padding are benign; a sustained signal deserves an actual listening edit.
    filters = (f"{trim},asetpts=PTS-STARTPTS,"
               "silenceremove=start_periods=1:start_duration=0.03:start_threshold=-46dB,"
               "asetpts=PTS-STARTPTS,atrim=duration=0.05")
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-map", "0:a:0",
           "-af", filters, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"]
    return len(subprocess.check_output(cmd)) >= 320


def finish(args, dest):
    stream = video(args.video)
    times = timeline(args.video, stream)
    duration = times[-1]
    if not math.isfinite(args.advance_ms) or abs(args.advance_ms) >= duration * 1000:
        raise ValueError("音轨位移超出了画面范围。")
    filters = ["aresample=48000", "asetpts=PTS-STARTPTS"]
    shift = round(args.advance_ms * 48)
    if shift > 0:
        if has_audible_tail(args.voice, f"atrim=end={shift/48000:.9f}"):
            raise ValueError("这次前移会剪到开头的可闻声音，请单独对齐开头后再换轨。")
        filters.extend([f"atrim=start_sample={shift}", "asetpts=PTS-STARTPTS"])
    elif shift < 0:
        filters.append(f"adelay={-shift}S:all=1")
    if args.silent_from is None and has_audible_tail(args.voice, f"atrim=start={duration+shift/48000:.9f}"):
        raise ValueError("画面结束之后仍有可闻声音，请先听明末字并对齐长音轨。")
    filters.extend(["apad", f"atrim=end_sample={round(duration*48000)}"])
    if args.silent_from is not None:
        if not 0 < args.silent_from <= duration:
            raise ValueError("静音起点须在已复核的末字之后、画面结束之前。")
        fade = min(.008, args.silent_from)
        filters.append(f"afade=t=out:st={args.silent_from-fade:.9f}:d={fade:.9f}")
    cmd = ["-i", args.video, "-i", args.voice, "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "copy", "-af", ",".join(filters), "-c:a", "aac", "-ar", "48000", "-b:a", "256k"]
    tb = Fraction(stream["time_base"])
    if tb.numerator == 1:
        cmd.extend(["-video_track_timescale", str(tb.denominator)])
    ffmpeg([*cmd, "-movflags", "+faststart", dest])
    result = timeline(dest, video(dest))
    if (len(result) != len(times) or max(abs(a-b) for a, b in zip(result, times)) > .0015
            or picture_digest(args.video) != picture_digest(dest)):
        raise ValueError("换轨后画面码流或画帧时间与定剪版有差异，未发布成片。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True)
    frame = sub.add_parser("frame", help="Extract a zero-based source frame at its native dimensions")
    frame.add_argument("video")
    frame.add_argument("index", type=int)
    frame.add_argument("output", type=Path)
    frame.set_defaults(run=pose)
    cut = sub.add_parser("join", help="Join reviewed matching native takes at quiet boundaries")
    cut.add_argument("--take", nargs=3, metavar=("VIDEO", "FIRST_FRAME", "END_EXCLUSIVE"), action="append", required=True)
    cut.add_argument("output", type=Path)
    cut.set_defaults(run=join)
    mux = sub.add_parser("finish", help="Replace the audio of an approved MP4 and verify picture and frame times")
    mux.add_argument("video")
    mux.add_argument("voice")
    mux.add_argument("output", type=Path)
    mux.add_argument("--advance-ms", type=float, default=0, help="Positive advances a late voice; negative delays it")
    mux.add_argument("--silent-from", type=float, help="Confirmed silence start on the final picture timeline, seconds")
    mux.set_defaults(run=finish)
    args = parser.parse_args()
    out = args.output.expanduser().absolute()
    suffix = ".png" if args.run == pose else ".mp4"
    if out.suffix.lower() != suffix:
        raise ValueError(f"输出文件需要 {suffix} 扩展名。")
    if out.exists():
        raise FileExistsError(f"已有同名文件，请给新版本单独命名：{out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as scratch:
        staged = Path(scratch) / ("output" + suffix)
        args.run(args, staged)
        os.link(staged, out)
    print(out)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
