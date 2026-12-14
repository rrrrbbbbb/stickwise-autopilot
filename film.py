"""Films the 3D engine frame by frame (deterministic clock), one encoded file per beat, then joins them.
Runs headless Chromium with the SwiftShader software renderer, so it works on GitHub's free runners (no GPU)."""
import functools, http.server, os, subprocess, threading, time
from playwright.sync_api import sync_playwright

FPS = 30
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']


def _serve(root):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=root)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def render(root, episode_rel, out_mp4, size='1080x1920', log=print, crf=21):
    """root: repository folder (served over http). episode_rel: resolved episode JSON path relative to root."""
    W, H = [int(v) for v in size.split('x')]
    work = os.path.splitext(out_mp4)[0] + '_scenes'; os.makedirs(work, exist_ok=True)
    srv = _serve(root); port = srv.server_address[1]
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=ARGS)
            pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
            errors = []; pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto(f'http://127.0.0.1:{port}/engine/index.html?film=1&ep=/{episode_rel}')
            for _ in range(240):
                if pg.evaluate('typeof window.filmFrame') == 'function': break
                if errors: raise RuntimeError(f'engine error: {errors[0]}')
                time.sleep(1)
            else:
                raise RuntimeError('engine did not start')
            pg.evaluate('document.fonts.ready')
            beats = pg.evaluate('window.filmBeats')
            import json; json.dump(beats, open(f'{work}/beats.json', 'w'))
            files = []
            for i, bt in enumerate(beats):
                out = f'{work}/scene_{i + 1:02d}.mp4'; files.append(out)
                if os.path.exists(out): continue
                n = round(bt['dur'] * FPS); tmp = out.replace('.mp4', '.part.mp4'); t0 = time.time()
                ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                                       '-c:v', 'libx264', '-crf', str(crf), '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
                pg.evaluate(f"filmFrame({bt['start'] + 0.0001})")
                for k in range(n):
                    pg.evaluate(f"filmFrame({bt['start'] + k / FPS})")
                    ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
                ff.stdin.close()
                if ff.wait() != 0: raise RuntimeError(f'ffmpeg failed on beat {i + 1}')
                os.rename(tmp, out)
                log(f'   beat {i + 1}/{len(beats)} {bt["mode"]:<12} {n} frames in {time.time() - t0:.0f}s')
                if errors: raise RuntimeError(f'engine error: {errors[0]}')
            b.close()
    finally:
        srv.shutdown()
    lst = f'{work}/list.txt'
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in files))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out_mp4], check=True)
    import json
    return out_mp4, json.load(open(f'{work}/beats.json'))


def stills(root, episode_rel, times, out_dir, size='1080x1920'):
    """Quick check frames (used by tests and dry runs)."""
    W, H = [int(v) for v in size.split('x')]; os.makedirs(out_dir, exist_ok=True)
    srv = _serve(root); port = srv.server_address[1]; paths = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=ARGS); pg = b.new_page(viewport={'width': W, 'height': H})
            errors = []; pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto(f'http://127.0.0.1:{port}/engine/index.html?film=1&ep=/{episode_rel}')
            for _ in range(240):
                if pg.evaluate('typeof window.filmFrame') == 'function': break
                if errors: raise RuntimeError(f'engine error: {errors[0]}')
                time.sleep(1)
            pg.evaluate('document.fonts.ready')
            for t in times:
                pg.evaluate(f'filmFrame({t - 0.5})'); pg.evaluate(f'filmFrame({t})')
                path = f'{out_dir}/still_{t:06.2f}.jpg'; pg.screenshot(path=path, type='jpeg', quality=88); paths.append(path)
            b.close()
            if errors: raise RuntimeError(f'engine error: {errors[0]}')
    finally:
        srv.shutdown()
    return paths
