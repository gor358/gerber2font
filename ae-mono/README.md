# ae mono

![Specimen](ae-mono-specimen.png)

A monospaced font of A2E Tech, drawn as a PCB: every character is one Gerber RS-274X file, a centreline and a round aperture, turned into outlines by `gerber2font`.

- **Regular** uses an 8 mil aperture, **Bold** 10 mil, the stroke of the ae logo.
- Letters are 3 strokes wide with a corner radius of 1.5 strokes.
- Heights are the mean of 20 common fonts: x-height 516, capitals 689, ascender 730, descender -200 of 1000.
- 241 drawn characters: Ukrainian, Latin, Polish, German, digits and signs. Advance 550.
- The ae logo from its own Gerber: `U+E000` letters, `U+E001` letters in the frame, two cells wide.
- Not based on any other typeface.

## Build

```bash
pip install shapely fonttools brotli
cd ae-mono
python build.py out
```

## Licence

All rights reserved, see [LICENSE.txt](LICENSE.txt). The MIT licence of this repository covers the program, not this folder.
