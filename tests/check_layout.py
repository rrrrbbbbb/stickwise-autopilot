"""Screenshot every beat of each episode (at 85% of the beat) and build one contact sheet per episode."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import film
from playwright.sync_api import sync_playwright
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
size = os.environ.get('SIZE', '540x960'); W, H = map(int, size.split('x'))
for ep in sys.argv[1:]:
    srv = film._serve(root); port = srv.server_address[1]
    with sync_playwright() as p:
        b = p.chromium.launch(args=film.ARGS); pg = b.new_page(viewport={'width': W, 'height': H})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{port}/engine/index.html?film=1&ep=/{ep}')
        for _ in range(120):
            if pg.evaluate('typeof window.filmFrame') == 'function' or errs: break
            time.sleep(1)
        if errs: print(ep, 'ERROR', errs); continue
        pg.evaluate('document.fonts.ready'); beats = pg.evaluate('window.filmBeats'); shots = []
        for i, bt in enumerate(beats):
            t = bt['start'] + bt['dur'] * 0.85
            pg.evaluate(f'filmFrame({t - 0.4})'); pg.evaluate(f'filmFrame({t})')
            f = f'/tmp/chk_{i:02d}.jpg'; pg.screenshot(path=f, type='jpeg', quality=80); shots.append(f)
        b.close()
    srv.shutdown()
    tw, th = 180, 320; cols = 8; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (tw * cols, th * rows))
    for i, f in enumerate(shots): sheet.paste(Image.open(f).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
    out = f'/tmp/sheet_{os.path.basename(ep).replace(".json", "")}.jpg'; sheet.save(out); print(out, len(shots), 'beats', 'errors:', errs)
