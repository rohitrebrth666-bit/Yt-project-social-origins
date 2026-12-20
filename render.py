import subprocess
from pathlib import Path
from app.config import settings

RATIOS = {"9:16": (1080, 1920), "16:9": (1920, 1080)}

def render_final(clips: list[Path], audio: Path | None, output: Path, ratio: str):
    if not clips:
        raise ValueError("No generated clips were provided.")
    output.parent.mkdir(parents=True, exist_ok=True)
    width, height = RATIOS[ratio]
    concat_file = output.parent / f"{output.stem}_concat.txt"
    concat_file.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in clips), encoding="utf-8")
    silent = output.parent / f"{output.stem}_silent.mp4"
    cmd = [settings.ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
           "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1",
           "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-an", str(silent)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    if audio and audio.exists():
        subprocess.run([settings.ffmpeg_bin, "-y", "-i", str(silent), "-i", str(audio),
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                        "-shortest", "-movflags", "+faststart", str(output)],
                       check=True, capture_output=True, text=True)
    else:
        silent.replace(output)
    return output
