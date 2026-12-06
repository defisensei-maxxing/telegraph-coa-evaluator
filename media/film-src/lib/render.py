"""Render an HTML motion page to stills or to per-scene MP4s.
stills: python3 render.py stills page.html out_dir t1 t2 ...
video : python3 render.py video  page.html out.mp4 t_start t_end [fps]
"""
import sys, asyncio, subprocess, os
from playwright.async_api import async_playwright

async def open_page(p, html):
    b = await p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                args=["--no-sandbox", "--disable-gpu", "--force-color-profile=srgb", "--hide-scrollbars"])
    pg = await b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    await pg.goto("file://" + os.path.abspath(html)); await pg.wait_for_timeout(600)
    await pg.evaluate("document.fonts.ready")
    return b, pg

async def stills(html, out, ts):
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b, pg = await open_page(p, html)
        for t in ts:
            await pg.evaluate(f"render({t})")
            await pg.screenshot(path=f"{out}/t{float(t):06.2f}.jpg", type="jpeg", quality=88)
        await b.close()

async def video(html, out, t0, t1, fps=30):
    tmp = out[:-4] + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps), tmp], stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b, pg = await open_page(p, html)
        n = round((t1 - t0) * fps)
        for i in range(n):
            await pg.evaluate(f"render({t0 + i / fps})")
            ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
        await b.close()
    ff.stdin.close(); rc = ff.wait()
    if rc == 0: os.replace(tmp, out)
    else: raise SystemExit(f"ffmpeg failed {rc}")

if __name__ == "__main__":
    mode, html, out = sys.argv[1:4]
    if mode == "stills": asyncio.run(stills(html, out, [float(x) for x in sys.argv[4:]]))
    else: asyncio.run(video(html, out, float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else 30))
