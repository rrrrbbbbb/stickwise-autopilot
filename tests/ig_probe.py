"""Safe Instagram upload test: uploads a 5-second test clip two ways and waits until Instagram has processed it,
but NEVER publishes. Prints which way works with the current token."""
import os, sys, time, subprocess, requests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import instagram
V = 'v25.0'
clip = '/tmp/probe.mp4'
SEC = os.environ.get('PROBE_SECONDS', '5')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=1080x1920:rate=30', '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000',
                '-t', SEC, '-vf', 'noise=alls=40:allf=t', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '4M', '-maxrate', '6M', '-bufsize', '12M', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-movflags', '+faststart', clip], check=True)
print('clip MB:', round(os.path.getsize(clip) / 1e6, 1))
g, ig, tok = instagram._account(V)
print('host:', g, '| account id:', ig, '| token starts:', tok[:4])

def wait(cid):
    for _ in range(30):
        s = requests.get(f'{g}/{cid}', params={'fields': 'status_code,status', 'access_token': tok}, timeout=60).json()
        if s.get('status_code') in ('FINISHED', 'ERROR', 'EXPIRED') or 'error' in s: return s
        time.sleep(10)
    return {'status_code': 'TIMEOUT'}

# A: resumable upload (what the autopilot does now)
r = requests.post(f'{g}/{ig}/media', data={'media_type': 'REELS', 'upload_type': 'resumable', 'access_token': tok}, timeout=60)
print('A create:', r.status_code, r.text[:300])
if r.ok:
    cid = r.json()['id']; uri = r.json().get('uri'); print('A uri from Instagram:', uri)
    for host in ([uri] if uri else []) + [f'https://rupload.facebook.com/ig-api-upload/{V}/{cid}']:
        with open(clip, 'rb') as fh:
            u = requests.post(host, headers={'Authorization': f'OAuth {tok}', 'offset': '0', 'file_size': str(os.path.getsize(clip))}, data=fh, timeout=300)
        print('A upload to', host.split('/')[2], '->', u.status_code, u.text[:250])
        if u.ok: print('A status:', wait(cid)); break

# B: Instagram fetches the clip from a public link (raw GitHub file on the media branch)
url = os.environ.get('PROBE_URL')
if url:
    r = requests.post(f'{g}/{ig}/media', data={'media_type': 'REELS', 'video_url': url, 'access_token': tok}, timeout=60)
    print('B create:', r.status_code, r.text[:300])
    if r.ok: print('B status:', wait(r.json()['id']))
print('done (nothing was published)')
