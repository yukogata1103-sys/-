import subprocess, os, tempfile
OUT="/home/claude/out"
CSS="""*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:675px;background:#fff;font-family:'Noto Sans CJK JP','Noto Sans JP',sans-serif;position:relative;overflow:hidden}
.band{height:76px;background:#d71f14;color:#fff;font-weight:700;font-size:30px;line-height:76px;padding-left:44px}
.l1{position:absolute;left:44px;top:150px;font-size:52px;font-weight:900;color:#1a1a1a;white-space:nowrap}
.l2{position:absolute;left:40px;top:225px;font-size:150px;font-weight:900;color:#d71f14;letter-spacing:-4px;line-height:1.0;white-space:nowrap}
.l2 small{font-size:62px;color:#1a1a1a;letter-spacing:0}
.l3{position:absolute;left:44px;top:412px;font-size:50px;font-weight:900;color:#1a1a1a;white-space:nowrap}
.l3 b{color:#d71f14}
.src{position:absolute;left:44px;bottom:28px;font-size:17px;color:#888}
.brand{position:absolute;right:44px;bottom:26px;font-size:21px;font-weight:700;color:#555}"""
def thumb(name,band,l1,l2,l3,src):
    html=f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='band'>{band}</div><div class='l1'>{l1}</div><div class='l2'>{l2}</div><div class='l3'>{l3}</div><div class='src'>{src}</div><div class='brand'>ゆぅちゃむの小型株ノート</div></body></html>"
    os.makedirs(OUT,exist_ok=True)
    fn=os.path.join(tempfile.gettempdir(),f"th_{name}.html"); open(fn,"w").write(html)
    out=os.path.join(OUT,f"x_{name}.png")
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=1","--window-size=1200,675",f"--screenshot={out}",f"file://{fn}"],check=True,capture_output=True)
    return out
