"""Render one sing-along nursery rhyme video (1280x720, 30 fps, MP4).

usage: python make_video.py <rhyme_index> <variant> <out.mp4> [thumb.png]
The variant number picks the colour theme, key, tempo and instrument, so the
same rhyme looks and sounds different each time it comes round.
"""
import math, random, subprocess, sys, wave, os, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rhymes import RHYMES, parse_line

W, H, FPS, SR = 1280, 720, 30, 44100
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

THEMES = [  # (top, bottom, text, highlight, ball, shapes)
    ((255, 214, 165), (255, 158, 170), (70, 40, 90), (230, 60, 110), (255, 255, 255), [(255, 255, 255), (255, 235, 130)]),
    ((160, 220, 255), (120, 170, 250), (25, 45, 100), (255, 120, 40), (255, 230, 80), [(255, 255, 255), (200, 240, 255)]),
    ((190, 240, 190), (120, 205, 160), (25, 80, 55), (240, 90, 60), (255, 255, 255), [(255, 250, 200), (255, 255, 255)]),
    ((215, 195, 255), (160, 140, 235), (55, 30, 110), (255, 90, 160), (255, 240, 120), [(255, 255, 255), (255, 210, 240)]),
    ((255, 245, 170), (255, 200, 110), (110, 55, 20), (40, 130, 220), (255, 255, 255), [(255, 255, 255), (255, 170, 120)]),
    ((25, 35, 90), (70, 50, 130), (240, 240, 255), (255, 215, 80), (255, 240, 150), [(255, 255, 200), (180, 200, 255)]),
]
KEYS = [0, 2, -3, 5, -1, 3]          # semitone transpositions
TEMPO = [1.0, 0.92, 1.06, 0.97, 1.03]
INSTRUMENTS = ["musicbox", "flute", "xylophone", "piano"]
NOTE_IDX = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def freq(note, shift):
    name, octv = note[:-1], int(note[-1])
    n = NOTE_IDX[name[0]] + (1 if "#" in name else -1 if name.endswith("b") else 0)
    midi = 12 * (octv + 1) + n + shift
    return 440.0 * 2 ** ((midi - 69) / 12)


def tone(f, dur, inst):
    n = int(SR * dur)
    t = np.arange(n) / SR
    if inst == "musicbox":
        w = np.sin(2*np.pi*f*t) + 0.4*np.sin(2*np.pi*2*f*t) + 0.15*np.sin(2*np.pi*4.02*f*t)
        env = np.exp(-t * 3.2)
    elif inst == "xylophone":
        w = np.sin(2*np.pi*f*t) + 0.3*np.sin(2*np.pi*3.9*f*t)
        env = np.exp(-t * 7)
    elif inst == "flute":
        vib = 1 + 0.004*np.sin(2*np.pi*5.5*t)
        w = np.sin(2*np.pi*f*t*vib) + 0.2*np.sin(2*np.pi*2*f*t) + 0.05*np.sin(2*np.pi*3*f*t)
        env = np.minimum(1, t/0.05) * np.clip((dur - t) / 0.08, 0, 1)
    else:  # piano-ish
        w = np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*2*f*t) + 0.25*np.sin(2*np.pi*3*f*t)
        env = np.exp(-t * 2.2)
    att = np.minimum(1, t / 0.006)
    rel = np.clip((dur - t) / 0.03, 0, 1)
    return w * env * att * rel


def build_timeline(rhyme, tempo):
    beat = 60.0 / (rhyme["bpm"] * tempo)
    intro, outro = 4 * beat + 1.0, 3.5
    lines = [parse_line(l) for l in rhyme["lines"]]
    events, t = [], intro          # (start, dur, verse, line, syl, note)
    for verse in range(2):
        for li, line in enumerate(lines):
            for si, (syl, note, beats) in enumerate(line):
                events.append((t, beats * beat, verse, li, si, note))
                t += beats * beat
        t += 2 * beat               # breath between verses
    return lines, events, beat, intro, t + outro


def render_audio(events, beat, intro, total, inst, shift, path):
    buf = np.zeros(int(SR * (total + 1)))
    def add(sig, start, gain):
        i = int(start * SR); buf[i:i+len(sig)] += gain * sig[:len(buf)-i]
    for k in range(4):              # count-in clicks
        add(tone(freq("C6", 0), 0.08, "xylophone"), 1.0 + k*beat, 0.25)
    for (s, d, *_ , note) in events:
        add(tone(freq(note, shift), d * 0.95 + 0.25, inst), s, 0.5)
        add(tone(freq(note, shift - 12), d * 0.9, "flute"), s, 0.12)   # soft octave below
    end = events[-1][0] + events[-1][1]
    k, t = 0, intro
    while t < end:                  # gentle shaker on each beat
        n = int(SR * 0.05)
        add(np.random.default_rng(k).standard_normal(n) * np.exp(-np.arange(n)/SR*90), t, 0.05 if k % 2 else 0.09)
        t += beat; k += 1
    buf /= max(1e-9, np.abs(buf).max()) / 0.85
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())


def gradient(top, bot):
    a = np.linspace(0, 1, H)[:, None, None]
    g = (np.array(top) * (1 - a) + np.array(bot) * a).astype(np.uint8)
    return Image.fromarray(np.repeat(g, W, axis=1), "RGB")


def star(d, cx, cy, r, fill):
    pts = [(cx + (r if i % 2 == 0 else r*0.45) * math.cos(math.pi/2 + i*math.pi/5),
            cy - (r if i % 2 == 0 else r*0.45) * math.sin(math.pi/2 + i*math.pi/5)) for i in range(10)]
    d.polygon(pts, fill=fill)


def line_layout(line, maxw, base):
    words, size = [], base
    while True:
        font = ImageFont.truetype(FONT, size)
        space = font.getlength(" ")
        pieces, x = [], 0
        for syl, *_ in line:
            txt = syl[:-1] if syl.endswith("-") else syl
            wdt = font.getlength(txt)
            pieces.append((txt, x, wdt))
            x += wdt + (0 if syl.endswith("-") else space)
        total = x - space
        if total <= maxw or size < 30:
            return font, pieces, total
        size -= 4


def main():
    ri, variant, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    thumb = sys.argv[4] if len(sys.argv) > 4 else None
    rhyme = RHYMES[ri % len(RHYMES)]
    top, bot, txt_c, hi_c, ball_c, shape_cs = THEMES[variant % len(THEMES)]
    shift = KEYS[variant % len(KEYS)]
    tempo = TEMPO[variant % len(TEMPO)]
    inst = INSTRUMENTS[variant % len(INSTRUMENTS)]
    lines, events, beat, intro, total = build_timeline(rhyme, tempo)

    rnd = random.Random(ri * 1000 + variant)
    shapes = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(10, 34), rnd.uniform(0.2, 1.0),
               rnd.uniform(0, 6.28), rnd.choice(["star", "dot"]), rnd.choice(shape_cs)) for _ in range(26)]
    bg = gradient(top, bot)
    layouts = [line_layout(l, W - 160, 74) for l in lines]
    small = [line_layout(l, W - 260, 40) for l in lines]
    title_font = ImageFont.truetype(FONT, 78 if len(rhyme["title"]) < 24 else 60)
    head_font = ImageFont.truetype(FONT, 30)

    def frame(t):
        im = bg.copy(); d = ImageDraw.Draw(im, "RGBA")
        for (x, y, r, sp, ph, kind, c) in shapes:
            yy = (y - t * 18 * sp) % (H + 80) - 40
            xx = x + 20 * math.sin(t * sp + ph)
            col = c + (110,)
            star(d, xx, yy, r, col) if kind == "star" else d.ellipse([xx-r/2, yy-r/2, xx+r/2, yy+r/2], fill=col)
        if t < intro - 0.2 or t > events[-1][0] + events[-1][1] + 0.6:
            ending = t >= intro
            msg = "Great singing!" if ending else rhyme["title"]
            sub = "Sing it again tomorrow!" if ending else "Sing along!"
            pop = min(1, (t if not ending else t - events[-1][0] - events[-1][1] - 0.6) / 0.4)
            f = title_font
            tw = f.getlength(msg)
            d.text(((W - tw) / 2, H/2 - 80 - 30*(1-pop)), msg, font=f, fill=txt_c)
            sw = head_font.getlength(sub)
            d.text(((W - sw) / 2, H/2 + 30), sub, font=head_font, fill=hi_c)
            if not ending and t > 1.0:
                n = min(4, int((t - 1.0) / beat) + 1)
                for k in range(4):
                    cx = W/2 - 90 + k*60
                    d.ellipse([cx-12, H/2+110-12, cx+12, H/2+110+12], fill=(ball_c if k < n else txt_c + (60,)))
            return im
        cur = max(i for i, e in enumerate(events) if e[0] <= t + 0.02) if t >= intro else 0
        s, dur, verse, li, si, _ = events[cur]
        font, pieces, totw = layouts[li]
        x0, y0 = (W - totw) / 2, H/2 - 40
        hw = head_font.getlength(rhyme["title"])
        d.text(((W - hw)/2, 40), rhyme["title"], font=head_font, fill=txt_c + (200,))
        for k, (txt, x, w) in enumerate(pieces):
            d.text((x0 + x, y0), txt, font=font, fill=hi_c if k <= si else txt_c)
        # bouncing ball: hop from current syllable to the next one
        nxt = events[cur + 1] if cur + 1 < len(events) else None
        p = min(1, (t - s) / dur)
        ax = x0 + pieces[si][1] + pieces[si][2] / 2
        if nxt and nxt[3] == li and nxt[2] == verse:
            bx = x0 + pieces[nxt[4]][1] + pieces[nxt[4]][2] / 2
        else:
            bx = ax
        bxp = ax + (bx - ax) * p
        by = y0 - 30 - math.sin(math.pi * p) * min(90, 40 + dur * 60)
        d.ellipse([bxp-16, by-16, bxp+16, by+16], fill=ball_c, outline=txt_c, width=3)
        nl = li + 1 if li + 1 < len(lines) else (0 if verse == 0 else None)
        if nl is not None:
            sf, sp_, sw = small[nl]
            for (txt, x, w) in sp_:
                d.text(((W - sw)/2 + x, H/2 + 90), txt, font=sf, fill=txt_c + (120,))
        return im

    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        render_audio(events, beat, intro, total, inst, shift, wav)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
               "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(int(total * FPS)):
            proc.stdin.write(frame(i / FPS).tobytes())
        proc.stdin.close()
        if proc.wait():
            sys.exit("ffmpeg failed")
    if thumb:
        im = frame(0.3 + intro / 2)
        im.save(thumb)
    print(f"{rhyme['title']} | theme {variant % len(THEMES)} | {inst} | {total:.1f}s -> {out}")


if __name__ == "__main__":
    main()
