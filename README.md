# Card setter

Turn a short message into a table tent readable from either side. Use Python 3;
the generated PDF opens offline. Nothing to install. [Example PDF](boat.pdf).

    echo 'Please leave the light on for the last boat' | python3 tentcard.py 18 > boat.pdf

For US Letter add `--paper letter`; the default is A4. Print at actual size. Cut along the solid border and fold the dotted line into a ridge, ink out.
The two faces look upside-down relative to one another on the flat sheet;
both will be upright on the table.

The number is a line width in monospace cells, not a font size. The setter
first minimizes the number of lines, then balances their lengths (including
the last). Tied layouts favor the fuller first differing line. The table tent
rejects more than eight lines rather than spilling onto a second sheet.
If your message looks too small, try a narrower width or fewer words.

Want just the centered text? Substitute setcard.py:

    $ echo 'Please leave the light on for the last boat' | python3 setcard.py 18
     Please leave the
       light on for
      the last boat

Use printable ASCII words; whitespace between them collapses. The one extra
character is a nonbreaking space (U+00A0): use it between words that must
stay together, such as “not enter”. The program won't guess where splitting
changes your meaning. An unbreakable word or phrase wider than the line fails.

Run the checks with `python3 check.py`.
For a print check, install Poppler's command line tools and run
`python3 check_print.py`. It extracts both copies of the text and rasterizes
the PDF, checking the line count, clearance around the ink and the placement
of one face relative to the other. Add `--all-widths` for the full sweep.
These are digital checks, not a physical print trial.

The code and sample are dedicated to the public domain under CC0 (see LICENSE).
