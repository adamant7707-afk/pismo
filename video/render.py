import subprocess, numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

U = "/root/.claude/uploads/4b62e4ad-8abe-5f74-845f-fcb1d49af4a6/"
REF = U + "d9f980a1-7735976002014418356.mp4"
OUT = sys.argv[1]
W, H, FPS = 1080, 1920, 30
DUR = 12.25
NF = int(DUR * FPS)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"

V = dict(
    walk=U + "32696d96-IMG_9447.mp4",
    tux=U + "cbb8952e-IMG_3386.mp4",
    dinner=U + "44cc20c2-6C448CB1-99D5-466F-98FD-FC0C595E5199.mp4",
    bracelet=U + "45e31b3d-10C418A9-6C1B-4749-87E5-8845048CD504.mp4",
    drive=U + "7ead1d21-AB2801D6-BDC7-4400-9828-B17D6EDCB451.mp4",
    terrace=U + "3260d368-5ADBAB84-0F15-4703-B976-A5B70253D8B4.mp4",
    sea=U + "e57cfee6-IMG_7500.mov",
)
P = dict(
    rolls=U + "4a39e5f5-image.jpg", gclass=U + "07d75748-image.jpg", roma=U + "1698aa85-image.jpg",
    suit=U + "784286cc-image.jpg", garage=U + "0267b012-image.jpg", vs=U + "83997394-image.jpg",
    f8=U + "dab3c379-image.jpg", atv=U + "00b4a433-image.jpg",
)

# shot: (t0, t1, kind, src, src_start, cx, cy, zoom0, zoom1, mode)
#   cx,cy = focus point (0..1) in source; zoom = 1 means the 9:16 window just covers the source
S = [
    (0.0, 1.0, "img", "suit", 0, .42, .45, 1.00, 1.14, "bw"),
    # money-flash macro cuts
    (1.0, 1.1, "vid", "bracelet", 2.0, .45, .42, 1.9, 2.0, "col"),
    (1.1, 1.2, "vid", "dinner", 0.4, .55, .35, 1.7, 1.8, "col"),
    (1.2, 1.3, "img", "rolls", 0, .37, .20, 2.2, 2.35, "col"),
    (1.3, 1.4, "img", "f8", 0, .585, .76, 2.6, 2.75, "col"),
    (1.4, 1.5, "vid", "drive", 0.8, .20, .32, 2.2, 2.3, "col"),
    (1.5, 3.6, "vid", "walk", 0.0, .5, .5, 1.0, 1.10, "bw"),
    (3.6, 4.4, "vid", "tux", 0.0, .5, .45, 1.08, 1.14, "bw"),
    (4.4, 4.6, "img", "roma", 0, .5, .45, 1.05, 1.12, "col"),
    (4.6, 4.7, "img", "garage", 0, .52, .55, 1.0, 1.04, "col"),
    (4.7, 4.8, "img", "gclass", 0, .30, .55, 1.0, 1.04, "col"),
    (4.8, 4.9, "img", "rolls", 0, .50, .24, 1.95, 2.0, "col"),
    (4.9, 5.6, "vid", "walk", 2.1, .5, .5, 1.10, 1.16, "bw"),
    (5.6, 6.6, "vid", "tux", 0.8, .5, .45, 1.14, 1.24, "bw"),
    (6.6, 7.0, "vid", "drive", 1.6, .5, .5, 1.0, 1.06, "col"),
    (7.0, 8.0, "vid", "walk", 2.8, .5, .45, 1.16, 1.26, "bw"),
    (8.0, 8.9, "vid", "tux", 3.6, .5, .45, 1.06, 1.14, "bw"),
    # final colour montage
    (8.9, 9.27, "vid", "drive", 9.6, .5, .5, 1.0, 1.08, "col"),
    (9.27, 9.6, "img", "rolls", 0, .50, .24, 1.9, 2.05, "col"),
    (9.6, 9.93, "vid", "sea", 3.0, .5, .55, 1.0, 1.06, "col"),
    (9.93, 10.27, "img", "gclass", 0, .42, .55, 1.0, 1.07, "col"),
    (10.27, 10.6, "vid", "terrace", 16.5, .47, .5, 1.0, 1.06, "col"),
    (10.6, 10.93, "img", "atv", 0, .55, .55, 1.0, 1.08, "col"),
    (10.93, 11.27, "vid", "dinner", 6.5, .5, .5, 1.0, 1.06, "col"),
    (11.27, 11.6, "img", "vs", 0, .55, .45, 1.0, 1.07, "col"),
    (11.6, 12.25, "img", "f8", 0, (.30, .62), .62, 1.0, 1.06, "col"),
]

# text events: (t0, t1, layout, words)
T = [
    (0.0, 0.3, "stack", ["MONEY"]),
    (0.3, 0.7, "stack", ["MONEY", "MONEY"]),
    (0.7, 1.0, "stack", ["MONEY", "MONEY", "MONEY"]),
    (1.5, 1.6, "one", ["WHAT"]), (1.6, 1.7, "one", ["DO"]), (1.7, 2.0, "one", ["YOU"]),
    (2.0, 2.3, "one", ["PLANNING"]), (2.3, 2.5, "one", ["TO"]), (2.5, 2.9, "one", ["DO"]),
    (2.9, 3.0, "one", ["WITH"]), (3.0, 3.2, "one", ["ALL"]), (3.2, 3.4, "one", ["YOUR"]),
    (3.4, 3.6, "one", ["MONEY"]),
    (3.6, 3.8, "mm", ["MAKE"]), (3.8, 4.0, "mm", ["MAKE", "MORE"]), (4.0, 4.4, "mm", ["MAKE", "MORE", "MONEY"]),
    (4.9, 5.1, "one", ["AND"]), (5.1, 5.2, "one", ["WITH"]), (5.2, 5.4, "one", ["THAT"]),
    (5.4, 5.7, "one", ["MONEY"]), (5.7, 6.0, "one", ["MAKE"]), (6.0, 6.2, "one", ["MORE"]),
    (6.2, 6.6, "one", ["MONEY"]),
    (7.0, 7.2, "one", ["AND"]), (7.2, 7.4, "one", ["WITH"]), (7.4, 7.6, "one", ["THAT"]),
    (7.6, 8.0, "one", ["MONEY"]),
    (8.1, 8.3, "mm", ["MAKE"]), (8.3, 8.5, "mm", ["MAKE", "MORE"]), (8.5, 8.9, "mm", ["MAKE", "MORE", "MONEY"]),
]

STRETCH = 1.32
_font_cache = {}


def word_img(word, size):
    key = (word, size)
    if key in _font_cache:
        return _font_cache[key]
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = f.getbbox(word)
    im = Image.new("L", (r - l + 20, b - t + 20), 0)
    ImageDraw.Draw(im).text((10 - l, 10 - t), word, font=f, fill=255)
    im = im.resize((int(im.width * STRETCH), im.height), Image.LANCZOS)
    _font_cache[key] = im
    return im


def fit_word(word, maxw, maxsize):
    size = maxsize
    while size > 20:
        im = word_img(word, size)
        if im.width <= maxw:
            return im
        size -= 6
    return word_img(word, size)


def text_mask(layout, words, age):
    m = Image.new("L", (W, H), 0)
    pop = 1.0 + 0.10 * max(0.0, 1 - age / 0.1)  # tiny punch-in when a word lands
    if layout == "one":
        im = fit_word(words[0], 980, 300)
        im = im.resize((int(im.width * pop), int(im.height * pop)), Image.LANCZOS)
        m.paste(im, ((W - im.width) // 2, int(H * .52) - im.height // 2))
    elif layout == "stack":
        n = len(words)
        ims = [fit_word(w, 1000, 280) for w in words]
        hgt = ims[0].height
        gap = int(hgt * .08)
        total = n * hgt + (n - 1) * gap
        y = int(H * .50) - total // 2
        for i, im in enumerate(ims):
            if i == n - 1:
                im = im.resize((int(im.width * pop), int(im.height * pop)), Image.LANCZOS)
            m.paste(im, ((W - im.width) // 2, y))
            y += hgt + gap
    elif layout == "mm":
        right = W - 70
        y = int(H * .55)
        for i, wd in enumerate(words[:2]):
            im = word_img(wd, 92)
            if i == len(words) - 1:
                im = im.resize((int(im.width * pop), int(im.height * pop)), Image.LANCZOS)
            m.paste(im, (right - im.width, y))
            y += im.height - 8
        if len(words) == 3:
            im = fit_word("MONEY", 1000, 300)
            im = im.resize((int(im.width * pop), int(im.height * pop)), Image.LANCZOS)
            m.paste(im, ((W - im.width) // 2, y + 6))
    return np.asarray(m, dtype=np.float32) / 255.0


def load_img(name):
    return Image.open(P[name]).convert("RGB")


def read_video(name, start, nframes):
    # decode at 30 fps, rotation applied automatically
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", V[name], "-vf", "fps=30",
           "-frames:v", str(nframes + 2), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-show_entries", "stream_side_data=rotation", "-of", "default=nw=1:nk=1", V[name]],
                        capture_output=True, text=True).stdout.split()
    w, h = int(pr[0]), int(pr[1])
    rot = [x for x in pr[2:] if x.lstrip("-").isdigit()]
    if rot and abs(int(rot[0])) in (90, 270):
        w, h = h, w
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    arr = np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)
    return [Image.fromarray(a) for a in arr]


def crop916(img, cx, cy, zoom):
    sw, sh = img.size
    # largest 9:16 window
    if sw / sh > W / H:
        bh = sh; bw = sh * W / H
    else:
        bw = sw; bh = sw * H / W
    cw, ch = bw / zoom, bh / zoom
    x0 = min(max(cx * sw - cw / 2, 0), sw - cw)
    y0 = min(max(cy * sh - ch / 2, 0), sh - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.55 * (((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2)
VIG = np.clip(VIG, 0.35, 1)[..., None]
rng = np.random.default_rng(7)


def grade(arr, mode, fi):
    a = arr.astype(np.float32) / 255.0
    if mode == "bw":
        g = a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11
        g = np.clip((g - .5) * 1.45 + .47, 0, 1)
        g = g ** 1.1
        a = np.repeat(g[..., None], 3, axis=2)
        a *= VIG
        a *= 1 + 0.035 * np.sin(fi * 2.1)  # projector flicker
        noise = rng.normal(0, .055, (H // 2, W // 2)).astype(np.float32)
        noise = np.repeat(np.repeat(noise, 2, 0), 2, 1)[..., None]
        a = a + noise
    else:
        a = np.clip((a - .5) * 1.12 + .5, 0, 1)
        lum = a.mean(axis=2, keepdims=True)
        a = lum + (a - lum) * 1.12  # a bit more saturation
        a[..., 0] *= 1.03; a[..., 2] *= .96  # warm
        a *= (VIG * .6 + .4)
        noise = rng.normal(0, .025, (H // 2, W // 2)).astype(np.float32)
        a = a + np.repeat(np.repeat(noise, 2, 0), 2, 1)[..., None]
    return np.clip(a, 0, 1)


enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-i", REF, "-map", "0:v", "-map", "1:a", "-t", str(DUR),
                        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

fi = 0
for (t0, t1, kind, src, ss, cx, cy, z0, z1, mode) in S:
    f0, f1 = round(t0 * FPS), min(round(t1 * FPS), NF)
    n = f1 - f0
    frames = read_video(src, ss, n) if kind == "vid" else [load_img(src)]
    for k in range(n):
        p = k / max(n - 1, 1)
        e = p * p * (3 - 2 * p)
        z = z0 + (z1 - z0) * e
        z *= 1 + 0.06 * max(0, 1 - k / 4)  # cut punch
        src_img = frames[min(k, len(frames) - 1)]
        # tiny handheld shake on BW sections
        jx = jy = 0
        if mode == "bw":
            jx = 0.004 * np.sin(fi * 1.7); jy = 0.004 * np.cos(fi * 1.3)
        cxx = cx[0] + (cx[1] - cx[0]) * e if isinstance(cx, tuple) else cx
        fr = crop916(src_img, cxx + jx, cy + jy, z)
        if src == "walk":
            fr = Image.fromarray(np.clip((np.asarray(fr, np.float32) / 255) ** 0.6 * 255 * 1.1, 0, 255).astype(np.uint8))
        a = grade(np.asarray(fr), mode, fi)
        t = fi / FPS
        for (a0, a1, lay, words) in T:
            if a0 <= t + 1e-6 < a1:
                m = text_mask(lay, words, t - a0)[..., None]
                lum = np.asarray(Image.fromarray((a.mean(axis=2) * 255).clip(0, 255).astype(np.uint8)).resize((W // 16, H // 16), Image.BOX).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BILINEAR), np.float32)[..., None] / 255; inv = np.clip((lum - .42) / .12, 0, 1); col = 0.97 * (1 - inv) + 0.04 * inv; a = a * (1 - m) + col * m  # difference blend: inverts over bright areas
                break
        enc.stdin.write((np.clip(a, 0, 1) * 255).astype(np.uint8).tobytes())
        fi += 1
    print(f"{t0:5.2f}-{t1:5.2f} {src} {n}f", flush=True)

enc.stdin.close(); enc.wait()
print("frames", fi, "done", OUT)
