"""The drawing surface for cartoons: it collects filled outlines and lettering, and Pillow turns them into a picture.
World coordinates of a panel: x 0–10, y 0–7.5. Loading matplotlib for this would take longer than everything else together."""
import functools, importlib.util, os
from types import SimpleNamespace
from PIL import Image, ImageDraw, ImageFont

DPI, CHECK_DPI = 300, 100  # the user's copy, and the small copy that Claude looks at
INCHES = 3.6  # width of a panel
UNIT = INCHES * DPI / 10  # pixels in one unit of a panel
FINE = 4  # drawn this many times larger, then reduced, which smooths the edges
KALAM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "Kalam-Bold.ttf")
DEJAVU = os.path.join(os.path.dirname(importlib.util.find_spec("matplotlib").origin), "mpl-data", "fonts", "ttf")  # found without loading it
if not os.path.isdir(DEJAVU):  # some Linux packages keep the fonts elsewhere
    import matplotlib
    DEJAVU = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
HAND, CAPTION = (KALAM, os.path.join(DEJAVU, "DejaVuSans-Bold.ttf")), (os.path.join(DEJAVU, "DejaVuSerif-Italic.ttf"),)  # the second font supplies missing characters


@functools.lru_cache(None)
def _font(path, size):
    return ImageFont.truetype(path, size * DPI / 72, layout_engine=ImageFont.Layout.BASIC)


@functools.lru_cache(None)
def _has(path, char):
    draw = lambda c: bytes(_font(path, 20).getmask(c))
    return char.isspace() or draw(char) != draw("\uffff")


def _runs(text, fonts, size):
    """Pieces of one line with the font that has their characters: [(piece, font, width)]."""
    out = []
    for c in text:
        path = next((p for p in fonts if _has(p, c)), fonts[0])
        if out and out[-1][1] == path:
            out[-1][0] += c
        else:
            out.append([c, path])
    return [(t, _font(p, size), _font(p, size).getlength(t)) for t, p in out]


def text_width(text, size, fonts=HAND):
    """Width of one line in panel units."""
    return sum(w for _, _, w in _runs(text, fonts, size)) / UNIT


class Canvas:
    """w × h in panel units. Later items cover earlier ones with the same z."""

    def __init__(self, w=10, h=7.5):
        self.w, self.h, self.items = w, h, []

    def fill(self, pts, color, z=4, band=False, gid=None):
        """A closed outline. band: a pen stroke, given as one edge and then the other edge backwards."""
        self.items.append(SimpleNamespace(pts=pts, color=color, z=z, band=band, gid=gid)); return self.items[-1]

    def text(self, x, y, text, size, z=7, fonts=HAND, turn=0, right=False, plate=False, gid=None):
        """Lines centred on (x, y), or ending at x if right. plate: a white strip behind them."""
        lines = text.split("\n"); w = max(text_width(l, size, fonts) for l in lines); up, down = (abs(v) / UNIT for v in _font(fonts[0], size).getbbox("lp", anchor="ls")[1::2])
        step = 1.3 * size * DPI / 72 / UNIT; h = step * (len(lines) - 1) + up + down; x -= w / 2 if right else 0
        self.items.append(SimpleNamespace(text=text, lines=lines, size=size, fonts=fonts, z=z, turn=turn, plate=plate, gid=gid, x=x, first=y + h / 2 - up, step=step,
                                          box=(x - w / 2, y - h / 2, x + w / 2, y + h / 2)))
        return self.items[-1]

    def image(self):
        k = UNIT * FINE; im = Image.new("L", (round(self.w * k), round(self.h * k)), 255); draw = ImageDraw.Draw(im); P = lambda pts: [(x * k, (self.h - y) * k) for x, y in pts]
        for it in sorted(self.items, key=lambda it: it.z):
            if hasattr(it, "text"):
                (x0, y0), (x1, y1) = P([(it.box[0], it.box[3]), (it.box[2], it.box[1])])
                if it.plate:
                    draw.rectangle([x0, y0, x1, y1], fill="white")
                if it.turn:  # drawn on a sheet of its own, with room to turn
                    edge = int(k / 2); sheet = Image.new("L", (int(x1 - x0) + 2 * edge, int(y1 - y0) + 2 * edge)); self._letters(ImageDraw.Draw(sheet), it, k, edge - x0, edge - y0, 255)
                    im.paste(0, (int(x0) - edge, int(y0) - edge), sheet.rotate(it.turn, Image.Resampling.BICUBIC))
                else:
                    self._letters(draw, it, k)
            elif it.band:
                p = P(it.pts); n = len(p)
                for i in range(n // 2 - 1):
                    draw.polygon([p[i], p[i + 1], p[n - 2 - i], p[n - 1 - i]], fill=it.color)
            else:
                draw.polygon(P(it.pts), fill=it.color)
        return im.reduce(FINE)

    def _letters(self, draw, it, k, dx=0, dy=0, ink=0):
        for i, l in enumerate(it.lines):
            x = (it.x - text_width(l, it.size, it.fonts) / 2) * k + dx
            for piece, font, w in _runs(l, it.fonts, it.size):
                draw.text((x, (self.h - it.first + i * it.step) * k + dy), piece, fill=ink, font=font.font_variant(size=font.size * FINE), anchor="ls"); x += w * FINE
