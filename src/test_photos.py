import csv
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import av
import photos

from PIL import Image
from photos import convert, FRAME, ROOT, select, folder_url


def verify(path, stats):
    w, h, fw, fh, left, top = map(int, stats)
    scale = min(3840/w, 2160/h)
    assert abs(fw - w*scale) <= 0.51 and abs(fh - h*scale) <= 0.51
    assert abs(3840-fw-2*left) <= 1 and abs(2160-fh-2*top) <= 1
    with Image.open(path) as frame:
        assert frame.size == FRAME and frame.format == "PNG"
        assert frame.mode == "RGB"
        frame.load()
        right, bottom = left+fw, top+fh
        for rect in [(0,0,left,2160),(right,0,3840,2160),(0,0,3840,top),(0,bottom,3840,2160)]:
            if rect[2]>rect[0] and rect[3]>rect[1]:
                assert frame.crop(rect).getbbox() is None, (path, rect)
        assert frame.crop((left,top,right,bottom)).getbbox() is not None


def verify_run(folder, count):
    with (folder / "report.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))[1:]
    assert len(rows) == count == len(list(folder.glob("*.png")))
    assert len(set(r[0] for r in rows)) == count
    for row in rows:
        assert row[-1] == "ok"
        verify(folder / row[1], row[2:8])
    print("Verified", count, "frames,", sum(int(r[2]) < int(r[3]) for r in rows), "portrait")


class PhotoTests(unittest.TestCase):
    def test_slideshow_pipeline(self):
        def download(id, output, **kwargs):
            Image.new("RGB", (160, 90), id).save(output, "PNG")

        files = [SimpleNamespace(path=f"{color}.png", id=color) for color in ("red", "blue")]
        for options, frames in [([], 90), (["--seconds", "0.5"], 15), (["--photos-only"], 0)]:
            with self.subTest(options=options), tempfile.TemporaryDirectory(dir=ROOT) as folder:
                root = Path(folder)
                with (patch.object(photos, "ROOT", root),
                      patch.object(photos.gdown, "download_folder", return_value=files),
                      patch.object(photos.gdown, "download", side_effect=download),
                      patch("sys.argv", ["photos.py", "https://drive.google.com/drive/folders/demo", *options])):
                    self.assertEqual(photos.main(), 0)
                run = next((root / "results").iterdir())
                verify_run(run, 2)
                mp4 = run / "slideshow.mp4"
                if not frames:
                    self.assertFalse(mp4.exists())
                    continue
                with av.open(str(mp4)) as movie:
                    stream = movie.streams.video[0]
                    self.assertEqual(stream.cctx.name, "h264")
                    self.assertEqual(stream.frames, frames * 2)
                    self.assertEqual(stream.average_rate, 30)
                    self.assertEqual(stream.duration * stream.time_base, frames * 2 / 30)
                    for n, frame in enumerate(movie.decode(video=0)):
                        self.assertEqual((frame.width, frame.height), FRAME)
                        if n in (0, frames - 1, frames, 2 * frames - 1):
                            pixel = frame.to_image().getpixel((1920, 1080))
                            self.assertGreater(pixel[2 if n < frames else 0], 240)
                    self.assertEqual(n + 1, frames * 2)

    def test_invalid_seconds(self):
        for value in ("0", "-1", "inf", "nan", "hello"):
            with self.assertRaises(photos.argparse.ArgumentTypeError):
                photos.duration(value)

    def test_extensions(self):
        names = ["a.JPG","b.pNg","c.TIFF","d.jpeg","e.tif","f.mp4","g.jpg.exe","h.gif"]
        files = [SimpleNamespace(path=n,id=str(i)) for i,n in enumerate(names)]
        self.assertEqual(select(files), files[:3])
        self.assertEqual(select(files,2), [files[0], files[2]])
        with self.assertRaises(ValueError):
            folder_url("https://example.com/drive/folders/123")

    def test_geometry(self):
        for name, size, orient in [("p.png",(300,500),1),("wide.tiff",(4200,1600),1),
                                   ("rotate.jpg",(500,300),6),("frame.png",FRAME,1)]:
            with self.subTest(name=name), tempfile.TemporaryDirectory(dir=ROOT) as d:
                source, result = Path(d)/name, Path(d)/"out.png"
                photo = Image.new("RGB",size,"white")
                exif = Image.Exif()
                exif[274] = orient
                photo.save(source,exif=exif)
                stats = convert(source,name,result)
                self.assertEqual(stats[:2],size[::-1] if orient==6 else size)
                verify(result,stats)
                with Image.open(result) as image:
                    self.assertEqual(image.getbbox(),(stats[4],stats[5],stats[4]+stats[2],stats[5]+stats[3]))

    def test_false_extension(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            src = Path(d)/"fake.jpg"
            Image.new("RGB",(2,2)).save(src,format="GIF")
            with self.assertRaises(OSError):
                convert(src,src.name,Path(d)/"out.png")


if __name__ == "__main__":
    unittest.main()
