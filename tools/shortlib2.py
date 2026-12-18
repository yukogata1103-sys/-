"""ショート動画 v2（1080x1920・約32秒）。2026/12/17〜の新しい型。
・最初の1秒で「数字」と「問い」をズームインで見せる（無音・空白の時間なし）
・会社カード／カウントアップ／グラフ（棒が伸びる）／流れ図（矢印）／注意点を順番に表示／コメント誘導
使い方：
  from shortlib2 import *
  S = [hook(...), card(...), reveal(...), bars(...), flow(...), caution(...), cta(...)]
  video("pfx", "会社名（コード）", S, "short_xxx.mp4")   # 戻り値＝各シーンの開始秒
シーン：
  hook(big, top, bottom, teaser)            big=巨大な数字/言葉, top/bottom=上下の小文字, teaser=1.5秒後に出る問い
  card(name, code, tags, icon, note)        tags=["名証メイン","電気機器","3月決算"], icon=factory/shop/chip/building/game/people/ship/food/truck
  reveal(val, fmt, unit, head, sub)         数字のカウントアップ
  bars(title, items, note)                  items=[(ラベル, 値, 表示文字, 色)] 色=Y/G/R。負の値OK
  flow(title, boxes, note)                  boxes=[(小見出し, 本文, 色)] 上から下へ矢印でつなぐ（2〜4個）
  caution(items)                            items=[本文,...]（2〜3個）
  cta(q, opts, src)
"""
import os, subprocess
import numpy as np
from shortlib import _audio, OUT, WORK, Y, G

R = "#ff4d4d"
FPS = 30
CHIP = "⚠ 最後に注意点あり"

ICONS = {
 "factory": "<path d='M10 90V45l25 15V45l25 15V45l25 15V20h10v70z' fill='#ffd400'/><rect x='22' y='70' width='10' height='10' fill='#111'/><rect x='45' y='70' width='10' height='10' fill='#111'/><rect x='68' y='70' width='10' height='10' fill='#111'/>",
 "shop": "<path d='M12 40l8-22h60l8 22z' fill='#ffd400'/><rect x='16' y='40' width='68' height='48' fill='#ffd400'/><rect x='40' y='58' width='20' height='30' fill='#111'/>",
 "chip": "<rect x='25' y='25' width='50' height='50' rx='6' fill='#ffd400'/><rect x='38' y='38' width='24' height='24' fill='#111'/>" + "".join(f"<rect x='{x}' y='12' width='5' height='13' fill='#ffd400'/><rect x='{x}' y='75' width='5' height='13' fill='#ffd400'/><rect x='12' y='{x}' width='13' height='5' fill='#ffd400'/><rect x='75' y='{x}' width='13' height='5' fill='#ffd400'/>" for x in (33, 47, 61)),
 "building": "<rect x='25' y='12' width='50' height='78' fill='#ffd400'/>" + "".join(f"<rect x='{x}' y='{y}' width='10' height='10' fill='#111'/>" for x in (33, 57) for y in (22, 40, 58)) + "<rect x='43' y='72' width='14' height='18' fill='#111'/>",
 "game": "<rect x='10' y='32' width='80' height='42' rx='20' fill='#ffd400'/><rect x='24' y='48' width='18' height='6' fill='#111'/><rect x='30' y='42' width='6' height='18' fill='#111'/><circle cx='66' cy='46' r='5' fill='#111'/><circle cx='76' cy='56' r='5' fill='#111'/>",
 "people": "<circle cx='35' cy='32' r='14' fill='#ffd400'/><circle cx='68' cy='32' r='14' fill='#ffd400'/><path d='M10 88c0-25 50-25 50 0zM43 88c0-25 50-25 50 0z' fill='#ffd400'/>",
 "ship": "<path d='M10 60h80l-12 25H22z' fill='#ffd400'/><rect x='30' y='35' width='35' height='22' fill='#ffd400'/><rect x='45' y='18' width='6' height='17' fill='#ffd400'/>",
 "food": "<path d='M15 50h70a35 35 0 0 1-70 0z' fill='#ffd400'/><path d='M35 40c0-10 8-10 8-20M52 40c0-10 8-10 8-20' stroke='#ffd400' stroke-width='5' fill='none'/>",
 "truck": "<rect x='8' y='30' width='55' height='40' fill='#ffd400'/><path d='M63 42h18l12 14v14H63z' fill='#ffd400'/><circle cx='25' cy='76' r='9' fill='#ffd400' stroke='#111' stroke-width='4'/><circle cx='75' cy='76' r='9' fill='#ffd400' stroke='#111' stroke-width='4'/>",
}

CSS = """*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;background:#111214;color:#fff;font-family:'Noto Sans CJK JP',sans-serif;position:relative;overflow:hidden}
.top{position:absolute;top:340px;left:72px;right:72px}
.prog{position:absolute;top:230px;left:72px;right:72px;height:8px;background:#333;border-radius:4px}
.prog i{display:block;height:8px;background:#ffd400;border-radius:4px}
.nm{position:absolute;top:262px;left:72px;font-size:30px;color:#aaa;font-weight:700}
.chip{position:absolute;top:255px;right:72px;background:#e53935;color:#fff;font-size:30px;font-weight:900;padding:6px 22px;border-radius:30px}
.brand{position:absolute;bottom:440px;left:72px;font-size:30px;color:#ffd400;font-weight:700}
.h{font-size:84px;font-weight:900;line-height:1.3}
.t{font-size:66px;font-weight:900;line-height:1.3}
.m{font-size:52px;font-weight:700;line-height:1.5}
.s{font-size:42px;color:#bbb;font-weight:700;line-height:1.5}
.y{color:#ffd400}.r{color:#ff4d4d}
.big{font-size:190px;font-weight:900;color:#ffd400;line-height:1.1;white-space:nowrap;letter-spacing:-4px}
.big small{font-size:90px}
.box{border:5px solid #555;border-radius:24px;padding:22px 34px;background:#1c1d21}
.box .k{font-size:38px;color:#bbb;font-weight:700}
.box .v{font-size:62px;font-weight:900;line-height:1.3}
.arrow{text-align:center;font-size:70px;line-height:1;color:#ffd400;margin:6px 0}
.li{display:flex;gap:26px;align-items:flex-start;margin-top:40px}
.li b{flex:none;width:76px;height:76px;border-radius:38px;background:#ff4d4d;color:#fff;font-size:48px;font-weight:900;text-align:center;line-height:76px}
.li div{font-size:50px;font-weight:700;line-height:1.45}
.tagp{display:inline-block;border:4px solid #ffd400;color:#ffd400;font-weight:900;font-size:44px;padding:4px 22px;border-radius:40px;margin:10px 12px 0 0}
.tag{display:inline-block;background:#ffd400;color:#111;font-weight:900;font-size:54px;padding:4px 20px;margin:14px 0}
.src{font-size:28px;color:#888;line-height:1.5;margin-top:36px}
.flash{position:absolute;inset:0;background:#e53935;opacity:0}"""


def _page(body, pr, chip, name, extra=""):
    return (f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{extra}"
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
                    f"--screenshot={os.path.join(WORK, fn + '.png')}", f"file://{h}"], check=True, capture_output=True)
    return os.path.join(WORK, fn + ".png")


# ---- シーン定義（実際の描画は video() の中で行う） ----
def hook(big, top, bottom, teaser): return ("hook", big, top, bottom, teaser)
def card(name, code, tags, icon, note, label="今日の会社"): return ("card", name, code, tags, icon, note, label)
def reveal(val, fmt, unit, head, sub): return ("reveal", val, fmt, unit, head, sub)
def bars(title, items, note): return ("bars", title, items, note)
def flow(title, boxes, note): return ("flow", title, boxes, note)
def caution(items): return ("caution", items)
def cta(q, opts, src): return ("cta", q, opts, src)

DUR = {"hook": 3.0, "card": 3.4, "reveal": 3.6, "bars": 4.6, "flow": 4.8, "caution": 5.2, "cta": 4.4}


def _render(sc, i, n, p, N):
    kind = sc[0]
    pr = int(100 * i / max(1, n - 1))
    chip = CHIP if kind not in ("caution", "cta") else ""
    nm = N if kind != "hook" else ""
    D = DUR[kind]
    fr = []
    tag = f"{p}_{i:02d}"
    if kind == "hook":
        _, big, top, bottom, teaser = sc
        def body(scale, tz):
            return (f"<div style='margin-top:120px;transform:scale({scale});transform-origin:0 50%'>"
                    f"<div class='h'>{top}</div><div class='big' style='font-size:{230 if len(big)<=5 else 190}px'>{big}</div>"
                    f"<div class='h'>{bottom}</div></div>"
                    + (f"<div class='h r' style='margin-top:70px'>{teaser}</div>" if tz else ""))
        for k, s in enumerate([1.45, 1.25, 1.12, 1.04, 1.0]):
            ex = "<div class='flash' style='opacity:%.2f'></div>" % ([0.55, 0.3, 0.12, 0, 0][k])
            fr.append((_shot(f"{tag}_{k}", _page(body(s, False), 0, CHIP, "", ex)), 0.05))
        fr.append((_shot(f"{tag}_5", _page(body(1.0, False), 0, CHIP, "")), 1.05))
        fr.append((_shot(f"{tag}_6", _page(body(1.0, True), 0, CHIP, "")), D - 0.25 - 1.05))
    elif kind == "card":
        _, name, code, tags, icon, note, label = sc
        b = (f"<div class='s'>{label}</div><svg width='260' height='260' viewBox='0 0 100 100' style='margin:30px 0'>{ICONS.get(icon, ICONS['building'])}</svg>"
             f"<div class='h'>{name}</div><div class='t y'>{code}</div><div style='margin-top:24px'>"
             + "".join(f"<span class='tagp'>{t}</span>" for t in tags) + f"</div><div class='m' style='margin-top:40px'>{note}</div>")
        fr.append((_shot(f"{tag}_0", _page(b, pr, chip, nm)), D))
    elif kind == "reveal":
        _, val, fmt, unit, head, sub = sc
        st = 8
        for k in range(st + 1):
            v = val * (k / st) ** 0.6 if k < st else val
            b = (f"<div class='s' style='margin-top:120px'>{head}</div><div class='big'>{fmt.format(v)}<small>{unit}</small></div>"
                 + (f"<div class='m' style='margin-top:20px'>{sub}</div>" if k == st else ""))
            fr.append((_shot(f"{tag}_{k}", _page(b, pr, chip, nm)), 0.06 if k < st else D - 0.06 * st))
    elif kind == "bars":
        _, title, items, note = sc
        vals = [it[1] for it in items]
        mx = max(max(vals), 0.0001); mn = min(min(vals), 0)
        H = 620
        span = mx - mn
        zero = H * mx / span  # 0の線の位置（上から）
        w = min(230, int(860 / len(items)) - 30)
        def chart(f):
            out = f"<div style='position:relative;height:{H + 150}px;margin-top:50px'>"
            out += f"<div style='position:absolute;left:0;right:0;top:{zero + 70}px;height:4px;background:#666'></div>"
            gap = (936 - w * len(items)) / (len(items) + 1)
            for j, (lab, v, txt, col) in enumerate(items):
                h = abs(v) / span * H * f
                x = gap + j * (w + gap)
                top = zero + 70 - h if v >= 0 else zero + 74
                out += f"<div style='position:absolute;left:{x}px;top:{top}px;width:{w}px;height:{max(h,4)}px;background:{col};border-radius:8px'></div>"
                if f >= 1:
                    ty = top - 80 if v >= 0 else top + h + 8
                    out += f"<div style='position:absolute;left:{x - 30}px;width:{w + 60}px;top:{ty}px;text-align:center;font-size:56px;font-weight:900;color:{col if col != G else '#ccc'}'>{txt}</div>"
                out += f"<div style='position:absolute;left:{x - 30}px;width:{w + 60}px;top:{H + 90 if mn >= 0 else zero + 30 - 60 if v < 0 else zero + 84}px;text-align:center;font-size:36px;font-weight:700;color:#ddd;line-height:1.25'>{lab}</div>"
            return out + "</div>"
        for k, f in enumerate([0.15, 0.4, 0.65, 0.85, 1.0]):
            b = f"<div class='t'>{title}</div>{chart(f)}" + (f"<div class='m' style='margin-top:70px'>{note}</div>" if f >= 1 else "")
            fr.append((_shot(f"{tag}_{k}", _page(b, pr, chip, nm)), 0.07 if f < 1 else D - 0.28))
    elif kind == "flow":
        _, title, boxes, note = sc
        per = (D - 1.2) / len(boxes)
        for k in range(1, len(boxes) + 1):
            b = f"<div class='t'>{title}</div><div style='margin-top:36px'>"
            for j, (kk, v, col) in enumerate(boxes[:k]):
                if j: b += "<div class='arrow'>▼</div>"
                b += f"<div class='box' style='border-color:{col}'><div class='k'>{kk}</div><div class='v' style='color:{col if col != G else '#fff'}'>{v}</div></div>"
            b += "</div>" + (f"<div class='m' style='margin-top:30px'>{note}</div>" if k == len(boxes) else "")
            fr.append((_shot(f"{tag}_{k}", _page(b, pr, chip, nm)), per if k < len(boxes) else per + 1.2))
    elif kind == "caution":
        _, items = sc
        per = (D - 1.4) / len(items)
        for k in range(1, len(items) + 1):
            b = "<div class='h r'>⚠ 公平のために</div>" + "".join(f"<div class='li'><b>{j + 1}</b><div>{t}</div></div>" for j, t in enumerate(items[:k]))
            fr.append((_shot(f"{tag}_{k}", _page(b, pr, chip, nm)), per if k < len(items) else per + 1.4))
    elif kind == "cta":
        _, q, opts, src = sc
        b = (f"<div class='h'>{q}</div><div class='m' style='margin-top:30px'>コメントで</div>"
             f"<div class='tag'>{opts}</div><div class='m'>で教えてください</div>"
             f"<div class='m y' style='margin-top:30px'>詳しい分析はnoteで<br>（プロフィールから）</div>"
             f"<div class='src'>{src}<br>※会社の開示資料だけで作っています。売買の推奨ではありません。</div>")
        fr.append((_shot(f"{tag}_0", _page(b, 100, "", nm)), D))
    return fr


def video(p, N, scenes, out):
    import glob
    for f in glob.glob(os.path.join(WORK, f"{p}_[0-9][0-9]_*")): os.remove(f)  # 前回の古いコマを消す
    allf, starts, t = [], [], 0.0
    for i, sc in enumerate(scenes):
        fr = _render(sc, i, len(scenes), p, N)
        starts.append(round(t, 1))
        t += sum(d for _, d in fr)
        allf += fr
    lst = os.path.join(WORK, f"{p}_list.txt")
    with open(lst, "w") as f:
        for png, d in allf:
            f.write(f"file '{png}'\nduration {d:.3f}\n")
        f.write(f"file '{allf[-1][0]}'\n")
    wav = os.path.join(WORK, f"{p}.wav")
    _audio(wav, t, starts)
    outp = os.path.join(OUT, out)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-vf", f"fps={FPS},scale=1080:1920,format=yuv420p", "-c:v", "libx264", "-crf", "20",
                    "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-t", f"{t:.2f}", outp], check=True)
    # 確認用：各シーンの最後のコマを並べた画像
    from PIL import Image
    keys = []
    for i in range(len(scenes)):
        fs = sorted(x for x in os.listdir(WORK) if x.startswith(f"{p}_{i:02d}_") and x.endswith(".png"))
        keys.append(os.path.join(WORK, fs[-1]))
    s = Image.new("RGB", (270 * len(keys), 480), "white")
    for k, f in enumerate(keys):
        s.paste(Image.open(f).resize((270, 480)), (k * 270, 0))
    s.save(f"/tmp/{p}_sheet.png")
    return starts, round(t, 1)
