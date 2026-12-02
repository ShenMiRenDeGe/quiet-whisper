#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地一键转写：音频 -> demucs 分离人声 -> faster-whisper 转写 -> SRT
全程本地运行，不外发任何数据。
"""
import os
import sys
import subprocess
import argparse
from pathlib import Path

BASE = Path(r"F:\audio-tools")
VENV_PY = BASE / "venv" / "Scripts" / "python.exe"
OUT_ROOT = BASE / "output"
MODEL = "htdemucs_ft"
WHISPER_SIZE = "small"  # 可改 medium / large-v3


def separate(src: Path) -> Path:
    """用 demucs 分离人声，返回 vocals 路径。已有则跳过。"""
    stem_dir = OUT_ROOT / MODEL / src.stem
    vocals = stem_dir / "vocals.flac"
    if vocals.exists():
        print(f"[分离] 已存在，跳过: {vocals}")
        return vocals

    print(f"[分离] demucs 处理中（CPU，3分钟歌约8分钟）...")
    env = os.environ.copy()
    env["HF_ENDPOINT"] = "https://hf-mirror.com"
    cmd = [
        str(VENV_PY), "-m", "demucs",
        "-n", MODEL, "--two-stems", "vocals", "--flac",
        "-o", str(OUT_ROOT), str(src),
    ]
    r = subprocess.run(cmd, env=env)
    if r.returncode != 0 or not vocals.exists():
        raise RuntimeError("demucs 分离失败")
    print(f"[分离] 完成: {vocals}")
    return vocals


def transcribe(audio: Path, language: str) -> None:
    """faster-whisper 转写并输出 SRT + txt，均保存在音频同目录。"""
    from faster_whisper import WhisperModel

    print(f"[转写] 加载 {WHISPER_SIZE} 模型（CPU/int8，首次已缓存）...")
    model = WhisperModel(WHISPER_SIZE, device="cpu", compute_type="int8")
    print(f"[转写] 处理中...")
    segments, info = model.transcribe(
        str(audio),
        language=language if language != "auto" else None,
        beam_size=5,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500),
    )
    segments = list(segments)

    # Whisper 中文常输出繁体，转简体（仅中文时）
    cc = None
    if language in ("zh", "auto") and (info.language or "").startswith("zh"):
        try:
            from opencc import OpenCC
            cc = OpenCC("t2s")
        except Exception as e:
            print(f"[提示] 繁转简未启用: {e}")

    srt_path = audio.with_suffix(".srt")
    txt_path = audio.with_suffix(".txt")
    with open(srt_path, "w", encoding="utf-8-sig") as fs, \
         open(txt_path, "w", encoding="utf-8-sig") as ft:
        for i, seg in enumerate(segments, 1):
            def ts(t):
                h = int(t // 3600)
                m = int((t % 3600) // 60)
                s = t % 60
                return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")
            line = seg.text.strip()
            if cc:
                line = cc.convert(line)
            fs.write(f"{i}\n{ts(seg.start)} --> {ts(seg.end)}\n{line}\n\n")
            ft.write(f"[{seg.start:6.1f} --> {seg.end:6.1f}] {line}\n")

    print(f"[完成] 检测语言: {info.language} ({info.language_probability:.0%})")
    print(f"[完成] SRT: {srt_path}")
    print(f"[完成] TXT: {txt_path}")


def main():
    ap = argparse.ArgumentParser(description="本地音频转写（不外发）")
    ap.add_argument("audio", help="音频文件路径")
    ap.add_argument("--lang", default="auto", help="语言: zh/en/yue/ja/ko/auto")
    ap.add_argument("--skip-separate", action="store_true", help="跳过人声分离")
    args = ap.parse_args()

    src = Path(args.audio).resolve()
    if not src.exists():
        print(f"[错误] 文件不存在: {src}")
        sys.exit(1)

    print(f"[输入] {src}")
    audio = src if args.skip_separate else separate(src)
    transcribe(audio, args.lang)


if __name__ == "__main__":
    main()
