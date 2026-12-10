"""Write a single-page fold-over table sign to stdout, as a PDF."""
import argparse
import sys
from setcard import setcard


def sign(message, width=18, paper="a4"):
    if not 4 <= width <= 64:
        raise ValueError("choose a width from 4 to 64 cells")
    rows = setcard(message, width)
    if not rows:
        raise ValueError("the sign is empty")
    if len(rows) > 8:
        raise ValueError("more than eight lines: widen the sign or shorten the message")
    pw, ph = {"a4": (595.276, 841.890), "letter": (612, 792)}[paper]
    mm = 72 / 25.4
    # Draw in millimetres. Upright face below the ridge, rotated face above.
    ops = [f"q {mm:.9f} 0 0 {mm:.9f} {(pw-180*mm)/2:.5f} {(ph-170*mm)/2:.5f} cm",
           "0.5 G .25 w 0 0 180 170 re S [1 1.5] 0 d 0 85 m 180 85 l S"]
    font = min(168 / (.6 * width), 73 / (1.2 * len(rows)))
    for matrix in ("1 0 0 1 0 0", "-1 0 0 -1 180 170"):
        ops.append(f"q {matrix} cm BT /F1 {font:.6f} Tf")
        for i, row in enumerate(rows):
            x = 90 - .3 * len(row) * font
            y = 42.5 + ((len(rows)-1)/2 - i) * 1.2*font - .24*font
            literal = "".join(("\\" if c in "()\\" else "") + c for c in row)
            # Octal keeps the PDF itself ASCII even for accented names.
            literal = "".join(c if ord(c) < 128 else f"\\{c.encode('cp1252')[0]:03o}"
                              for c in literal)
            ops.append(f"1 0 0 1 {x:.5f} {y:.5f} Tm ({literal}) Tj")
        ops.append("ET Q")
    stream = ("\n".join(ops) + "\nQ\n").encode("ascii")
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
               (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw} {ph}] "
                "/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>").encode(),
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>",
               f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"endstream"]
    data = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f"{i} 0 obj\n".encode() + obj + b"\nendobj\n")
    start = len(data)
    data.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets:
        data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
    return bytes(data)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("width", nargs="?", type=int, default=18)
    p.add_argument("--paper", choices=["a4", "letter"], default="a4")
    args = p.parse_args()
    try:
        sys.stdout.buffer.write(sign(sys.stdin.read(), args.width, args.paper))
    except ValueError as exc:
        p.error(str(exc))
