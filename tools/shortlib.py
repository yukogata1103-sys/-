"""ショート動画（1080x1920, 22.8秒）を作るライブラリ。
黒×黄スタイル・問いかけフック・数字カウントアップ・進捗バー・注意点チップ・効果音つき。
company(pfx, name, out, hk, rv, tw, br, wh, cau, ct) で1本作る。
  hk=(q1,q2)  rv=(val,fmt,sub,heading[,unit])  tw=(k,head,num,sub)
  br=(title,a,b) a/b=(value,label,caption,color)  wh=(k,head,sub)  cau=(line1,line2)  ct=(q,opts,src)
"""
import os, subprocess, tempfile, wave, struct, math, random
import numpy as np

OUT = "/home/claude/out"
WORK = "/home/claude/work"
FPS = 30
Y = "#ffd400"; G = "#5a5b63"
CHIP = "⚠ 最後に注意点あり"
DUR = [2.2, 3.3, 3.2, 3.1, 3.2, 3.8, 4.0]  # 合計22.8秒

CSS = """*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;background:#111214;color:#fff;font-family:'Noto Sans CJK JP','Noto Sans JP',sans-serif;position:relative;overflow:hidden}
.top{position:absolute;top:360px;left:72px;right:72px}
.prog{position:absolute;top:230px;left:72px;right:72px;height:8px;background:#333;border-radius:4px}
.prog i{display:block;height:8px;background:#ffd400;border-radius:4px}
.nm{position:absolute;top:262px;left:72px;font-size:30px;color:#aaa;font-weight:700}
.chip{position:absolute;top:255px;right:72px;background:#e53935;color:#fff;font-size:30px;font-weight:900;padding:6px 22px;border-radius:30px}
.brand{position:absolute;bottom:440px;left:72px;font-size:30px;color:#ffd400;font-weight:700}
.h{font-size:92px;font-weight:900;line-height:1.3}
.hh{font-size:104px;font-weight:900;line-height:1.25}
.m{font-size:54px;font-weight:700;line-height:1.5}
.s{font-size:44px;color:#bbb;font-weight:700;line-height:1.5}
.y{color:#ffd400}.r{color:#ff4d4d}
.big{font-size:190px;font-weight:900;color:#ffd400;line-height:1.1;white-space:nowrap;letter-spacing:-4px}
.big small{font-size:90px}
.bars{display:flex;gap:44px;align-items:flex-end;height:560px;margin-top:40px}
.bar{width:300px;text-align:center}
.bar .v{font-weight:900;font-size:62px;white-space:nowrap;margin-bottom:10px}
.bar .b{border-radius:10px 10px 0 0}
.bar .l{font-size:40px;font-weight:700;margin-top:14px;color:#ddd;line-height:1.3}
.warn{font-size:92px;font-weight:900;color:#ff4d4d}
.tag{display:inline-block;background:#ffd400;color:#111;font-weight:900;font-size:54px;padding:4px 20px;margin:14px 0}
.src{font-size:28px;color:#888;line-height:1.5;margin-top:40px}"""


def _page(body, step, total, chip, name):
    pr = int(100 * step / total)
    return (f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"
            f"<div class='prog'><i style='width:{pr}%'></i></div>"
            + (f"<div class='nm'>{name}</div>" if name else "")
            + (f"<div class='chip'>{chip}</div>" if chip else "")
            + f"<div class='top'>{body}</div><div class='brand'>ゆぅちゃむの小型株ノート</div></body></html>")


def _shot(fn, html):
    os.makedirs(WORK, exist_ok=True)
    h = os.path.join(WORK, fn + ".html")
    open(h, "w").write(html)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", "--window-size=1080,1920",
                    f"--screenshot={os.path.join(WORK, fn + '.png')}", f"file://{h}"],
                   check=True, capture_output=True)
    return os.path.join(WORK, fn + ".png")


def _tone(sr, n, f0, f1, vol, decay):
    t = np.arange(n) / sr
    f = np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / sr
    return vol * np.sin(ph) * np.exp(-t * decay)


def _audio(path, total, cuts):
    sr = 44100
    n = int(sr * total)
    t = np.arange(n) / sr
    pad = 0.035 * (np.sin(2 * np.pi * 110 * t) + 0.6 * np.sin(2 * np.pi * 164.8 * t) + 0.5 * np.sin(2 * np.pi * 220 * t))
    pad *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t))
    a = pad.copy()
    for i, c in enumerate(cuts):
        s = int(c * sr)
        if i == 0:
            continue
        w = _tone(sr, int(0.25 * sr), 300, 1200, 0.10, 12) * np.random.uniform(0.9, 1.0)  # whoosh
        p = _tone(sr, int(0.12 * sr), 880, 660, 0.22, 30)  # pop
        a[s:s + len(w)] += w[:max(0, n - s)]
        a[s:s + len(p)] += p[:max(0, n - s)]
    d = _tone(sr, int(0.6 * sr), 1320, 1320, 0.18, 6)  # ding at reveal
    s = int(cuts[1] * sr + 0.9 * sr)
    a[s:s + len(d)] += d[:max(0, n - s)]
    fade = np.ones(n); fl = int(0.5 * sr); fade[-fl:] = np.linspace(1, 0, fl)
    a = np.clip(a * fade, -1, 1)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((a * 32767).astype(np.int16).tobytes())


def company(p, N, out, hk, rv, tw, br, wh, cau, ct):
    total = 7
    frames = []  # (png, duration)
    # 1 hook
    b = f"<div class='h'>{hk[0]}</div><div class='h y' style='margin-top:30px'>{hk[1]}</div>"
    frames.append([(_shot(f"{p}_h1", _page(b, 0, total, CHIP, "")), DUR[0])])
    # 2 reveal with count-up
    val, fmt, sub, head = rv[0], rv[1], rv[2], rv[3]
    unit = rv[4] if len(rv) > 4 else "億円"
    seq = []
    steps = 8
    for k in range(steps + 1):
        v = val * (k / steps) ** 0.6 if k < steps else val
        txt = fmt.format(v)
        b = (f"<div class='s'>{head}</div><div class='big'>{txt}<small>{unit}</small></div>"
             + (f"<div class='m' style='margin-top:20px'>{sub}</div>" if k == steps else ""))
        seq.append((_shot(f"{p}_r{k}", _page(b, 1, total, CHIP, N)), 0.06 if k < steps else DUR[1] - 0.06 * steps))
    frames.append(seq)
    # 3 key number
    b = f"<div class='s'>{tw[0]}</div><div class='h'>{tw[1]}</div><div class='big'>{tw[2]}</div><div class='m' style='margin-top:20px'>{tw[3]}</div>"
    frames.append([(_shot(f"{p}_t1", _page(b, 2, total, CHIP, N)), DUR[2])])
    # 4 bars
    title, a, c = br
    mx = max(a[0], c[0])
    def bar(x):
        h = int(400 * x[0] / mx)
        return f"<div class='bar'><div class='v' style='color:{x[3] if x[3]==Y else '#aaa'}'>{x[1]}</div><div class='b' style='height:{h}px;background:{x[3]}'></div><div class='l'>{x[2]}</div></div>"
    b = f"<div class='h' style='font-size:68px'>{title}</div><div class='bars'>{bar(c)}{bar(a)}</div>"
    frames.append([(_shot(f"{p}_bf", _page(b, 3, total, CHIP, N)), DUR[3])])
    # 5 what
    b = f"<div class='s'>{wh[0]}</div><div class='h'>{wh[1]}</div><div class='m' style='margin-top:30px'>{wh[2]}</div>"
    frames.append([(_shot(f"{p}_w1", _page(b, 4, total, CHIP, N)), DUR[4])])
    # 6 caution
    b = f"<div class='warn'>⚠ 注意点</div><div class='m' style='margin-top:30px'>{cau[0]}</div><div class='m' style='margin-top:30px'>{cau[1]}</div>"
    frames.append([(_shot(f"{p}_c1", _page(b, 5, total, "", N)), DUR[5])])
    # 7 CTA
    b = (f"<div class='hh'>{ct[0]}</div><div class='m' style='margin-top:30px'>コメントで</div>"
         f"<div class='tag'>{ct[1]}</div><div class='m'>で教えてください</div>"
         f"<div class='m y' style='margin-top:30px'>詳しい分析はnoteで<br>（プロフィールから）</div>"
         f"<div class='src'>{ct[2]}<br>※会社の開示資料だけで作っています。売買の推奨ではありません。</div>")
    frames.append([(_shot(f"{p}_z1", _page(b, 7, total, "", N)), DUR[6])])
    # concat list
    lst = os.path.join(WORK, f"{p}_list.txt")
    with open(lst, "w") as f:
        last = None
        for sc in frames:
            for png, d in sc:
                f.write(f"file '{png}'\nduration {d:.3f}\n"); last = png
        f.write(f"file '{last}'\n")
    cuts = [0]
    for d in DUR[:-1]:
        cuts.append(cuts[-1] + d)
    wav = os.path.join(WORK, f"{p}.wav")
    _audio(wav, sum(DUR), cuts)
    os.makedirs(OUT, exist_ok=True)
    outp = os.path.join(OUT, out)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-vf", f"fps={FPS},scale=1080:1920,format=yuv420p", "-c:v", "libx264", "-crf", "20",
                    "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-t", f"{sum(DUR):.2f}", outp],
                   check=True)
    return outp


def contact(prefixes, path):
    from PIL import Image
    keys = ['h1', 'r8', 't1', 'bf', 'w1', 'c1', 'z1']
    s = Image.new('RGB', (270 * 7, 480 * len(prefixes)), 'white')
    for r, p in enumerate(prefixes):
        for k, f in enumerate(keys):
            s.paste(Image.open(os.path.join(WORK, f"{p}_{f}.png")).resize((270, 480)), (k * 270, r * 480))
    s.save(path)
