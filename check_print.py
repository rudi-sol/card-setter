"""Check actual PDF pages with Poppler: python3 check_print.py [--all-widths]."""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path
from tentcard import sign


def check_page(folder, paper, width, rows):
    # Include PDF delimiters, ascenders and descenders. Fill each line exactly.
    word = (r"Qj()g|\MÊÿÅÉçßØœ" * 4)[:width]
    pdf = folder / "test.pdf"
    pdf.write_bytes(sign(" ".join([word] * rows), width, paper))
    actual = subprocess.check_output(["pdftotext", "-raw", pdf, "-"]).decode()
    assert actual.split() == [word] * (2 * rows), (paper, width, rows, actual)
    # P5 from Poppler at 12 pixels/mm, white=255. Ignore the grey guide ink.
    raw = subprocess.check_output(["pdftoppm", "-r", "304.8", "-gray", "-singlefile", pdf])
    magic, dims, maxval, pixels = raw.split(b"\n", 3)
    w, h = map(int, dims.split())
    assert magic == b"P5" and maxval == b"255" and len(pixels) == w*h
    expected = {"a4": (2520,3564), "letter": (2591,3353)}[paper]
    assert max(abs(w-expected[0]), abs(h-expected[1])) <= 1, (w,h)
    bounds = []
    for lo, hi in [(0,h//2),(h//2,h)]:
        occupied = []
        last = None
        bands = 0
        for y in range(lo,hi):
            line = pixels[y*w:(y+1)*w]
            left = re.search(rb"[\x00-\x3f]", line)
            if left:
                if last != y-1:
                    bands += 1
                last = y
                right = w - 1 - re.search(rb"[\x00-\x3f]", line[::-1]).start()
                occupied.append((left.start(),right,y))
        assert bands == rows, (bounds,width,rows,bands)
        bounds.append((min(t[0] for t in occupied), max(t[1] for t in occupied),
                       occupied[0][2], occupied[-1][2]))
    l,r,t,b = bounds[0]
    L,R,T,B = bounds[1]
    assert max(abs(l+R-w), abs(r+L-w), abs(t+B-h), abs(b+T-h)) <= 4, bounds
    assert min(l-(w/2-1080), (w/2+1080)-r, t-(h/2-1020), h/2-b) >= 48, bounds


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--all-widths", action="store_true")
    args = p.parse_args()
    widths = range(4,65) if args.all_widths else [4,18,64]
    with tempfile.TemporaryDirectory() as d:
        alphabet = "".join(c for c in bytes(range(33,256)).decode("cp1252", "ignore")
                           if c.isprintable())
        blocks = [alphabet[i:i+32] for i in range(0,len(alphabet),32)]
        pdf = Path(d) / "alphabet.pdf"
        pdf.write_bytes(sign(" ".join(blocks),32))
        assert subprocess.check_output(["pdftotext","-raw",pdf,"-"]).decode().split() == blocks*2
        for paper in ["a4","letter"]:
            for width in widths:
                for rows in range(1,9):
                    check_page(Path(d), paper, width, rows)
    print(16 * len(widths), "rendered pages: both faces fit and all lines survive")
