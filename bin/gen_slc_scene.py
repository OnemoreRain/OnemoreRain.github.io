# Salt Lake City scene for the homepage header: snow-capped Wasatch peaks, foothills, and a
# downtown skyline with the Capitol dome (light and dark versions, as SVG data URIs).
# Writes _sass/_scene.scss; run from the repository root:  python3 bin/gen_slc_scene.py
# then format it:  npx prettier --write _sass/_scene.scss
# Pure standard library and fixed random seeds, so the output is the same on every run.
import random
import urllib.parse

H = 240           # band height in SVG units (all layers)
TILE_W = 1600     # repeating layers (mountains, foothills) are seamless tiles of this width
CITY_W = 2400     # the city is one non-repeating image, centered under the header


def ridge(seed, base, amp, rough, iters, smooth=0):
    """Periodic midpoint displacement: y values (smaller = higher), y[0] == y[-1]."""
    r = random.Random(seed)
    pts = [base, base]
    a = amp
    for _ in range(iters):
        new = []
        for i in range(len(pts) - 1):
            new.append(pts[i])
            new.append((pts[i] + pts[i + 1]) / 2 + r.uniform(-a, a))
        new.append(pts[-1])
        pts = new
        a *= rough
    n = len(pts)
    k = max(3, n // 12)  # blend the end into the start so the tile repeats seamlessly
    for j in range(k):
        t = j / k
        pts[n - 1 - j] = pts[n - 1 - j] * t + pts[0] * (1 - t)
    pts[-1] = pts[0]
    for _ in range(smooth):
        pts = [pts[0]] + [(pts[i - 1] + 2 * pts[i] + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)] + [pts[0]]
    return pts


def xy(pts, w):
    n = len(pts) - 1
    return [(w * i / n, y) for i, y in enumerate(pts)]


def fill_path(points, w):
    d = "M0,%d" % H + "".join(" L%.1f,%.1f" % p for p in points) + " L%d,%d Z" % (w, H)
    return d


def tiled(polys, closed=True):
    """Path data for polygons/polylines, drawn at -TILE_W, 0 and +TILE_W so shapes that cross
    the tile edge still join up when the tile repeats."""
    out = []
    for pts in polys:
        xs = [x for x, _ in pts]
        offs = [0] + ([TILE_W] if min(xs) < 0 else []) + ([-TILE_W] if max(xs) > TILE_W else [])  # copies only where needed
        for off in offs:
            d = "M" + " L".join("%.1f,%.1f" % (x + off, y) for x, y in pts)
            out.append(d + (" Z" if closed else ""))
    return " ".join(out)


def snow_fields(points, seed, snow_line, max_depth, tongues):
    """Snow on the upper slopes: down to a ragged snowline that follows the ridge, with tongues
    of snow running down gullies below it."""
    r = random.Random(seed)
    n = len(points)
    edge = ridge(seed=seed + 7, base=0, amp=11, rough=0.76, iters=8)
    tongue = [0.0] * n
    for _ in range(tongues):
        c, half, depth = r.randrange(n), r.randint(1, 3), r.uniform(8, 22)
        for k in range(-half, half + 1):
            j = (c + k) % n
            tongue[j] = max(tongue[j], depth * (1 - abs(k) / (half + 1)) ** 1.5)
    fields, cur = [], []
    for i, (x, y) in enumerate(points):
        bottom = min(y + max_depth, snow_line + edge[int(i / (n - 1) * (len(edge) - 1))]) + tongue[i]
        if bottom > y + 1.0:
            cur.append((x, y, bottom))
        elif cur:
            fields.append(cur)
            cur = []
    if cur:
        fields.append(cur)
    return [[(x, y) for x, y, _ in f] + [(x, b) for x, _, b in reversed(f)] for f in fields if len(f) > 2]


def shading(points, peaks, seed):
    """Light comes from the right (the sun), so each summit's left face is in shadow.
    Returns the shadow faces (flank from the col up to the summit, closed by the summit's ridge
    running down to the right and by the gully below the col running down to the left) and the
    rock ribs along the upper part of each summit ridge."""
    r = random.Random(seed)
    n = len(points)

    def pt(i):  # indices may run below 0 (wrapping to the previous tile)
        x, y = points[i % (n - 1)]
        return (x - TILE_W if i < 0 else x, y)

    tops = []
    for px, *_ in sorted(peaks):
        c = int(round(px / TILE_W * (n - 1)))
        tops.append(min(range(max(0, c - 10), min(n - 1, c + 10) + 1), key=lambda i: points[i][1]))
    faces, ribs = [], []
    for k, s in enumerate(tops):
        prev = tops[k - 1] if k else tops[-1] - (n - 1)
        v = max(range(prev + 1, s), key=lambda i: pt(i)[1]) if prev + 1 < s else s - 1
        sx, sy = pt(s)
        vx, vy = pt(v)
        drift = r.uniform(0.32, 0.5) * (H - sy)
        spur = [(sx + drift * t ** 0.85 + r.uniform(-3, 3) * (1 - t), sy + (H - sy) * t) for t in (j / 8 for j in range(1, 9))]
        g = -r.uniform(0.16, 0.3) * (H - vy)
        gully = [(vx + g * t + r.uniform(-3, 3) * t, vy + (H - vy) * t) for t in (j / 6 for j in range(6, 0, -1))]
        faces.append(gully + [pt(i) for i in range(v, s + 1)] + spur)
        ribs.append([(sx, sy)] + spur[: r.randint(3, 4)])
    return faces, ribs


def peaks_range(peaks, base, floor, n=321, seed=0, jag=15.0):
    """A seamless mountain front: summits rise from a continuous, uneven ridge.
    Each peak is (x, height, left_half_width, right_half_width, flank_exponent); the profile takes
    the highest of the peaks and the ridge floor at each x (distances wrap around the tile so it
    repeats), plus periodic jaggedness from the midpoint-displacement ridge."""
    noise = ridge(seed=seed, base=0, amp=jag, rough=0.72, iters=8)
    floor_noise = ridge(seed=seed + 1, base=0, amp=floor * 0.45, rough=0.5, iters=5, smooth=1)
    pts = []
    for i in range(n):
        x = TILE_W * i / (n - 1)
        u = i / (n - 1)
        top = floor + floor_noise[int(u * (len(floor_noise) - 1))]
        for px, h, lw, rw, e in peaks:
            dx = x - px
            if dx > TILE_W / 2:
                dx -= TILE_W
            if dx < -TILE_W / 2:
                dx += TILE_W
            hw = lw if dx < 0 else rw                # asymmetric flanks
            if abs(dx) < hw:
                top = max(top, h * (1 - abs(dx) / hw) ** e)
        pts.append((x, base - top + noise[int(u * (len(noise) - 1))]))
    pts[-1] = (TILE_W, pts[0][1])
    return pts


# ---- mountains and foothills (seamless tiles) ----
# Wasatch-like front: a few dominant summits (only the tall ones hold snow) over a lower ridge
FAR_PEAKS = [(70, 104, 150, 210, 1.15), (250, 82, 120, 90, 1.3), (430, 72, 110, 140, 1.2),
             (600, 126, 190, 150, 1.1), (735, 96, 80, 120, 1.35), (930, 88, 150, 110, 1.2),
             (1090, 136, 170, 220, 1.08), (1290, 80, 110, 130, 1.3), (1450, 112, 160, 140, 1.15)]
FAR = peaks_range(FAR_PEAKS, base=172, floor=44, seed=27)
MID = xy(ridge(seed=5, base=176, amp=22, rough=0.55, iters=6, smooth=2), TILE_W)
FAR_D = fill_path(FAR, TILE_W)
SNOW_D = tiled(snow_fields(FAR, seed=3, snow_line=100, max_depth=42, tongues=18))
_faces, _ribs = shading(FAR, FAR_PEAKS, seed=4)
SHADE_D = tiled(_faces)
RIBS_D = tiled(_ribs, closed=False)
MID_D = fill_path(MID, TILE_W)


# ---- city (one image) ----
def city_shapes(seed):
    """Return (silhouette path, list of window rects) for downtown plus scattered low-rise."""
    r = random.Random(seed)
    rects, windows = [], []

    def building(x, w, h, top="flat"):
        y = H - h
        if top == "flat":
            rects.append("M%.1f,%d L%.1f,%.1f L%.1f,%.1f L%.1f,%d Z" % (x, H, x, y, x + w, y, x + w, H))
        elif top == "step":   # setback crown
            s = w * 0.22
            rects.append("M%.1f,%d L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%d Z" % (
                x, H, x, y + 9, x + s, y + 9, x + s, y, x + w - s, y, x + w - s, y + 9, x + w, y + 9, x + w, H))
        elif top == "mast":   # flat roof with a thin antenna
            rects.append("M%.1f,%d L%.1f,%.1f L%.1f,%.1f L%.1f,%d Z" % (x, H, x, y, x + w, y, x + w, H))
            m = x + w * 0.5
            rects.append("M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" % (m - 0.8, y, m - 0.8, y - 16, m + 0.8, y - 16, m + 0.8, y))
        elif top == "slant":  # sloped roof line
            rects.append("M%.1f,%d L%.1f,%.1f L%.1f,%.1f L%.1f,%d Z" % (x, H, x, y + 8, x + w, y, x + w, H))
        if h > 26:  # window grid (used only at night)
            for wy in range(int(y + 6), H - 6, 6):
                for wx in range(int(x + 3), int(x + w - 3), 5):
                    if r.random() < 0.26:
                        windows.append((wx, wy))

    # Capitol Hill: a low mound with the domed Capitol on it (left of downtown)
    cx = 820
    hill = "M%d,%d C%d,%d %d,%d %d,%d C%d,%d %d,%d %d,%d Z" % (
        cx - 230, H, cx - 150, H - 26, cx - 70, H - 34, cx, H - 34, cx + 70, H - 34, cx + 150, H - 26, cx + 230, H)
    hy = H - 34
    capitol = [
        "M%d,%d L%d,%d L%d,%d L%d,%d Z" % (cx - 62, hy + 2, cx - 62, hy - 14, cx + 62, hy - 14, cx + 62, hy + 2),     # wings
        "M%d,%d L%d,%d L%d,%d L%d,%d Z" % (cx - 22, hy - 13, cx - 22, hy - 22, cx + 22, hy - 22, cx + 22, hy - 13),   # portico block
        "M%d,%d L%d,%d L%d,%d L%d,%d Z" % (cx - 13, hy - 21, cx - 13, hy - 31, cx + 13, hy - 31, cx + 13, hy - 21),   # drum
        "M%d,%d C%d,%d %d,%d %d,%d C%d,%d %d,%d %d,%d Z" % (
            cx - 13, hy - 30, cx - 13, hy - 44, cx - 4, hy - 49, cx, hy - 49, cx + 4, hy - 49, cx + 13, hy - 44, cx + 13, hy - 30),  # dome
        "M%.1f,%d L%.1f,%d L%.1f,%d L%.1f,%d Z" % (cx - 2.2, hy - 48, cx - 2.2, hy - 56, cx + 2.2, hy - 56, cx + 2.2, hy - 48),  # lantern
    ]

    # Downtown cluster (heights in band units; the tallest ~ 40% of the band)
    downtown = [
        (1040, 22, 30, "flat"), (1064, 30, 54, "slant"), (1096, 18, 40, "flat"), (1116, 34, 78, "step"),
        (1152, 24, 62, "flat"), (1178, 40, 96, "mast"), (1220, 26, 70, "flat"), (1248, 30, 86, "step"),
        (1280, 20, 48, "flat"), (1302, 36, 66, "slant"), (1340, 24, 58, "flat"), (1366, 28, 74, "flat"),
        (1396, 18, 44, "flat"), (1416, 32, 52, "step"), (1450, 22, 36, "flat"), (1474, 30, 42, "flat"),
    ]
    for x, w, h, t in downtown:
        building(x, w, h, t)
    # scattered low-rise toward both sides, getting sparser
    # low-rise fabric just around downtown (continuous, getting lower toward the edges)
    for x0, x1, hmin, hmax in [(940, 1036, 10, 22), (1506, 1640, 8, 20), (1640, 1760, 5, 12)]:
        x = x0
        while x < x1:
            w = r.randint(12, 20)
            building(x, w, r.randint(hmin, hmax), "flat")
            x += w + r.randint(1, 4)
    return hill + " " + " ".join(capitol) + " " + " ".join(rects), windows


CITY_D, WINDOWS = city_shapes(seed=11)


def q(svg):
    return 'url("data:image/svg+xml,%s")' % urllib.parse.quote(svg, safe="/:='(), ")  # '#' must stay encoded (%23) inside a data URI


def grad(top, bottom, start=0.15):
    return ("<defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'>"
            "<stop offset='%s' stop-color='%s'/><stop offset='1' stop-color='%s'/></linearGradient></defs>") % (start, top, bottom)


RIDGE_LINE = "M" + " L".join("%.1f,%.1f" % p for p in FAR)


def far_svg(rock_top, rock_bottom, snow, snow_shadow, rib, rib_op, edge, edge_op):
    """Flat rock; snow in two tones (white on the sunlit right faces, pale blue on the shaded left
    faces, the shading clipped to the snow so the rock stays clean); a thin ridge line in the snow."""
    # the snow outline is stored once (#n) and reused for the clip, the thin rim under it, and the snow itself
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d'>%s"
            "<defs><path id='n' d='%s'/><clipPath id='s'><use href='#n'/></clipPath></defs>"
            "<path fill='url(#g)' d='%s'/>"
            "<use href='#n' fill='%s' transform='translate(0 2.5)'/><use href='#n' fill='%s'/>"
            "<g clip-path='url(#s)'><path fill='%s' d='%s'/>"
            "<path fill='none' stroke='%s' stroke-opacity='%s' stroke-width='1' stroke-linecap='round' stroke-linejoin='round' d='%s'/></g>"
            "<path fill='none' stroke='%s' stroke-opacity='%s' stroke-width='1' stroke-linejoin='round' d='%s'/>"
            "</svg>") % (
        TILE_W, H, grad(rock_top, rock_bottom), SNOW_D, FAR_D, snow_shadow, snow, snow_shadow, SHADE_D, rib, rib_op, RIBS_D,
        edge, edge_op, RIDGE_LINE)


def mid_svg(top, bottom):
    return "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d'>%s<path fill='url(#g)' d='%s'/></svg>" % (
        TILE_W, H, grad(top, bottom), MID_D)


def city_svg(top, bottom, window_color=None):
    wins = ""
    if window_color:
        wins = "<g fill='%s' opacity='.75'>%s</g>" % (
            window_color, "".join("<rect x='%d' y='%d' width='2' height='2.6'/>" % p for p in WINDOWS))
    return "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d'>%s<path fill='url(#g)' d='%s'/>%s</svg>" % (
        CITY_W, H, grad(top, bottom, 0.35), CITY_D, wins)


PAL = {
    # far rock (top, bottom), snow, snow in shadow, rock ribs (colour, opacity), ridge outline (colour, opacity);
    # foothills (top, bottom); city (top, bottom = page background)
    "light": dict(far=("#9aabc3", "#c2cede"), snow="#fdfeff", snow_shadow="#c9d6e7", rib=("#6b7f9e", 0.45), edge=("#7f93b1", 0.55),
                  mid=("#8ea3bd", "#fbfaf8"), city=("#4f6687", "#fbfaf8"), win=None),
    "dark": dict(far=("#3a4870", "#28345a"), snow="#cdd6ea", snow_shadow="#8d9bbd", rib=("#2a3660", 0.55), edge=("#5a6a96", 0.5),
                 mid=("#283763", "#0f1522"), city=("#121b33", "#0f1522"), win="#f2c98f"),
}

if __name__ == "__main__":
    lines = []
    for mode, p in PAL.items():
        lines.append("  --slc-%s-far: %s;" % (mode, q(far_svg(p["far"][0], p["far"][1], p["snow"], p["snow_shadow"], p["rib"][0], p["rib"][1], p["edge"][0], p["edge"][1]))))
        lines.append("  --slc-%s-mid: %s;" % (mode, q(mid_svg(*p["mid"]))))
        lines.append("  --slc-%s-city: %s;" % (mode, q(city_svg(p["city"][0], p["city"][1], p["win"]))))
    with open("_sass/_scene.scss", "w") as f:
        f.write("// Generated by bin/gen_slc_scene.py -- do not edit by hand.\n:root {\n" + "\n".join(lines) + "\n}\n")
    print("wrote _sass/_scene.scss")
