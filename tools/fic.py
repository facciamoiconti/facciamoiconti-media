#!/usr/bin/env python3
"""Facciamo i Conti: kit grafico per video (1080x1920) e caroselli (1080x1350).

Video:   from fic import *;  scene functions take a Frame `f`, then video(SCENES, out_dir, name)
         python3 script.py preview  -> contact.png with one frame per scene
Carosello: im, d = slide(n, N, label, source); para(d, ...); save_slides(slides, out_dir)

Stile: fondo blu notte (14,26,43), accento ambra (255,176,32), font Inter / Inter Display.
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/opentype/inter/"
BLACK, XB, SB, REG = "InterDisplay-Black.otf", "InterDisplay-ExtraBold.otf", "Inter-SemiBold.otf", "Inter-Regular.otf"
BG, WHITE, GREY, SOFT, ACCENT, BAR2, PANEL = (14, 26, 43), (255, 255, 255), (184, 194, 209), (213, 220, 230), (255, 176, 32), (58, 74, 99), (26, 42, 66)
_fc = {}
def F(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + name, size)
    return _fc[k]

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def blend(c, a, bg=BG):
    a = max(0.0, min(1.0, a))
    return tuple(int(bg[i] + (c[i] - bg[i]) * a) for i in range(3))

def wrap(text, font, maxw):
    out, cur = [], ""
    for w in text.split():
        s = (cur + " " + w).strip()
        if font.getlength(s) <= maxw:
            cur = s
        else:
            if cur:
                out.append(cur)
            cur = w
    out.append(cur)
    return out

# ---------------------------------------------------------------- VIDEO
W, H, FPS = 1080, 1920, 30

class Frame:
    def __init__(self, t, dur, gt, total):
        self.t, self.dur, self.gt, self.total = t, dur, gt, total
        self.img = Image.new("RGB", (W, H), BG)
        self.d = ImageDraw.Draw(self.img)
        # progress bar
        self.d.rectangle([0, H - 10, int(W * min(1, gt / total)), H], fill=ACCENT)

    def a(self, start, length=0.35):
        al = ease((self.t - start) / length)
        if self.dur is not None and self.t > self.dur - 0.3:
            al *= max(0.0, (self.dur - self.t) / 0.3)
        return al

    def header(self, text):
        self.d.text((90, 150), text, font=F(SB, 34), fill=GREY)
        self.d.rectangle([90, 210, 210, 218], fill=ACCENT)

    def text(self, xy, s, font, color, start=0.0, length=0.35, rise=24):
        al = self.a(start, length)
        if al <= 0:
            return
        x, y = xy
        self.d.text((x, y + int(rise * (1 - al))), s, font=font, fill=blend(color, al))

    def para(self, xy, s, font, color, start=0.0, lh=1.18, maxw=900, length=0.35):
        x, y = xy
        al = self.a(start, length)
        for ln in wrap(s, font, maxw):
            if al > 0:
                self.d.text((x, y + int(20 * (1 - al))), ln, font=font, fill=blend(color, al))
            y += int(font.size * lh)
        return y

    def source(self, s, start=0.6):
        self.para((90, H - 230), s, F(REG, 30), GREY, start, maxw=900)

def tag(f, text, start=0.0, color=ACCENT):
    al = f.a(start, 0.25)
    if al <= 0:
        return
    font = F(XB, 40)
    w = font.getlength(text)
    f.d.rounded_rectangle([90, 300, 90 + w + 48, 370], radius=10, fill=blend(color, al))
    f.d.text((114, 312), text, font=font, fill=BG)

def big(f, s, y, start=0.2, size=200, color=ACCENT):
    f.text((90, y), s, F(BLACK, size), color, start, 0.35, rise=0)

def bars(f, rows, y0, vmax, maxw=600, step=200, fmt=lambda v: str(v)):
    """rows: [(label, value, color, start)]"""
    for i, (lab, v, col, st) in enumerate(rows):
        y = y0 + i * step
        al = f.a(st, 0.3)
        if al <= 0:
            continue
        f.text((90, y), lab, F(SB, 38), WHITE, st)
        bw = max(14, int(maxw * v / vmax * ease((f.t - st) / 0.8)))
        f.d.rectangle([90, y + 56, 90 + bw, y + 136], fill=blend(col, al))
        f.text((90 + bw + 20, y + 62), fmt(v), F(BLACK, 58), ACCENT if col == ACCENT else WHITE, st + 0.4, rise=0)

def _frame(scenes, i, t):
    total = sum(d for _, d in scenes)
    gt = sum(d for _, d in scenes[:i]) + t
    fn, dur = scenes[i]
    f = Frame(t, None if i == len(scenes) - 1 else dur, gt, total)
    fn(f)
    return f.img

def video(scenes, out_dir, name):
    """Render, or with argv 'preview' write contact.png (one frame near the end of each scene)."""
    os.makedirs(out_dir, exist_ok=True)
    if sys.argv[1:2] == ["preview"]:
        ims = [_frame(scenes, i, d - 0.5).resize((270, 480)) for i, (_, d) in enumerate(scenes)]
        c = Image.new("RGB", (len(ims) * 280, 480), "white")
        for k, im in enumerate(ims):
            c.paste(im, (k * 280, 0))
        c.save(os.path.join(out_dir, "contact.png"))
        return os.path.join(out_dir, "contact.png")
    parts = []
    for i, (fn, dur) in enumerate(scenes):
        p = os.path.join(out_dir, f"s{i}.mp4")
        pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                               "-pix_fmt", "yuv420p", p], stdin=subprocess.PIPE)
        for k in range(int(round(dur * FPS))):
            pr.stdin.write(_frame(scenes, i, k / FPS).tobytes())
        pr.stdin.close()
        if pr.wait() != 0:
            sys.exit("ffmpeg failed")
        parts.append(p)
    lst = os.path.join(out_dir, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    out = os.path.join(out_dir, name)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-f", "lavfi",
                    "-i", "anullsrc=r=44100:cl=stereo", "-c:v", "copy", "-c:a", "aac", "-shortest", out], check=True)
    return out

# ---------------------------------------------------------------- CAROSELLO
CW, CH, X0, MAXW = 1080, 1350, 96, 888

def para(d, y, t, f, c, lh=1.2, mw=MAXW, x=X0):
    for ln in wrap(t, f, mw):
        d.text((x, y), ln, font=f, fill=c)
        y += f.size * lh
    return y

def slide(n, N, label, source=None, first=False, first_note=""):
    im = Image.new("RGB", (CW, CH), BG)
    d = ImageDraw.Draw(im)
    d.text((X0, 96), label, font=F(SB, 26), fill=GREY)
    d.text((CW - X0, 96), f"{n} / {N}", font=F(SB, 26), fill=GREY, anchor="ra")
    d.rectangle([X0, 150, X0 + 120, 158], fill=ACCENT)
    if first:
        d.text((X0, CH - 130), first_note, font=F(REG, 26), fill=GREY)
        d.text((CW - X0 - 60, CH - 130), "Scorri", font=F(SB, 28), fill=WHITE, anchor="ra")
        d.line([(CW - X0 - 46, CH - 116), (CW - X0, CH - 116)], fill=WHITE, width=4)
        d.line([(CW - X0 - 14, CH - 128), (CW - X0, CH - 116), (CW - X0 - 14, CH - 104)], fill=WHITE, width=4)
    elif source:
        para(d, CH - 96 - 34, source, F(REG, 26), GREY)
    return im, d

def cbars(d, y, rows, vmax, fmt, barmax=560):
    """rows: [(label, value, color)]"""
    for lab, v, col in rows:
        d.text((X0, y), lab, font=F(SB, 36), fill=WHITE); y += 52
        bw = max(12, int(barmax * v / vmax))
        d.rectangle([X0, y, X0 + bw, y + 68], fill=col)
        d.text((X0 + bw + 24, y + 4), fmt(v), font=F(BLACK, 54), fill=col if col == ACCENT else WHITE)
        y += 120
    return y

def cta(d, text, y=860):
    d.rounded_rectangle([X0, y, X0 + MAXW, y + 200], radius=16, fill=ACCENT)
    para(d, y + 40, text, F(XB, 50), BG, 1.15, mw=MAXW - 80, x=X0 + 40)
    d.text((X0, y + 240), "@facciamoiconti.italia", font=F(SB, 30), fill=GREY)

def save_slides(slides, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for i, im in enumerate(slides, 1):
        im.save(os.path.join(out_dir, f"slide_{i}.jpg"), quality=92)
    cols = 3
    rows = (len(slides) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 370, rows * 460), "white")
    for i, im in enumerate(slides):
        sheet.paste(im.resize((360, 450)), ((i % cols) * 370, (i // cols) * 460))
    sheet.save(os.path.join(out_dir, "contact.png"))
    return os.path.join(out_dir, "contact.png")
