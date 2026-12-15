"""Encode a sequence of fitted UHD PNGs into a silent H.264 slideshow."""
import argparse
from fractions import Fraction
from pathlib import Path
import tempfile

import av
from PIL import Image

FPS = 30
FRAME = (3840, 2160)
DEFAULT_SECONDS = 3


def duration(value):
    try:
        seconds = float(value)
        if not 0 < seconds < float("inf"):
            raise ValueError
        return seconds
    except (ValueError, OverflowError) as exc:
        raise argparse.ArgumentTypeError("Use a positive number of seconds per photo.") from exc


def render(paths, output, seconds=DEFAULT_SECONDS):
    """Write only a complete file. Keep each picture for the nearest whole frame."""
    paths = list(paths)
    if not paths:
        raise ValueError("No converted photos to display.")
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    count = max(1, round(Fraction(str(duration(seconds))) * FPS))
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        staged = Path(temp) / "slideshow.mp4"
        with av.open(str(staged), "w", options={"movflags": "+faststart"}) as movie:
            stream = movie.add_stream("libx264", rate=FPS)
            stream.cctx.width, stream.cctx.height = FRAME
            stream.cctx.pix_fmt = "yuv420p"
            stream.cctx.options = {"crf": "17", "preset": "veryfast", "tune": "stillimage"}
            stream.codec_context.thread_count = 4
            stream.codec_context.max_b_frames = 0
            for index, path in enumerate(paths):
                with Image.open(path) as photo:
                    if photo.size != FRAME:
                        raise ValueError(f"{path} must be 3840 x 2160")
                    frame = av.VideoFrame.from_image(photo.convert("RGB")).reformat(format="yuv420p")
                for offset in range(count):
                    frame.pts = index * count + offset
                    frame.time_base = Fraction(1, FPS)
                    frame.pict_type = av.video.frame.PictureType.I if offset == 0 else av.video.frame.PictureType.NONE
                    for packet in stream.encode(frame):
                        movie.mux(packet)
            for packet in stream.encode():
                movie.mux(packet)
        with av.open(str(staged)) as check:
            video = check.streams.video[0]
            if ((video.cctx.width, video.cctx.height) != FRAME or video.frames != count * len(paths)
                    or video.duration * video.time_base != Fraction(count * len(paths), FPS)):
                raise RuntimeError("Unexpected video size, frame count or duration.")
        staged.rename(output)
    print(f"{output} ({len(paths)} photos, {count/FPS:g} s each, {len(paths)*count/FPS:g} s total)")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Existing results folder containing numbered 4K PNGs")
    parser.add_argument("--seconds", type=duration, default=DEFAULT_SECONDS, help="Seconds per photo (default 3)")
    args = parser.parse_args()
    files = sorted((p for p in args.folder.glob("*_4K.png") if p.name.split("_")[0].isdigit()),
                   key=lambda p: (int(p.name.split("_")[0]), p.name))
    render(files, args.folder / f"slideshow-{args.seconds:g}s.mp4", args.seconds)
