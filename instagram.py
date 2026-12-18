"""Instagram Reels via the official Graph API (Instagram API with Facebook Login), uploading the local file with the
a link on the repo's media branch (direct upload as fallback). Needs secrets IG_USER_ID (the Instagram professional account id) and
IG_ACCESS_TOKEN (a long-lived token with instagram_basic + instagram_content_publish)."""
import os, re, time, subprocess
import requests


def configured():
    return bool(os.environ.get('IG_ACCESS_TOKEN', '').strip())


def _account(version):
    """Works with both kinds of token. Instagram Login tokens use graph.instagram.com and need no Facebook Page;
    Facebook Login tokens use graph.facebook.com and the Page's linked Instagram account. IG_USER_ID is optional."""
    tok = os.environ['IG_ACCESS_TOKEN'].strip().strip('"').strip("'").split()[-1]
    ig = os.environ.get('IG_USER_ID', '').strip()
    g = f'https://graph.instagram.com/{version}'
    me = requests.get(f'{g}/me', params={'fields': 'user_id,username', 'access_token': tok}, timeout=60).json()
    if 'error' not in me:
        return g, ig or str(me.get('user_id') or me.get('id')), tok
    ig_err = me['error'].get('message', '')
    g = f'https://graph.facebook.com/{version}'
    if not ig:
        pages = requests.get(f'{g}/me/accounts', params={'fields': 'name,instagram_business_account{id,username}', 'access_token': tok}, timeout=60).json()
        if 'error' in pages: raise RuntimeError(f"instagram token problem. Instagram says: {ig_err} | Facebook says: {pages['error'].get('message')} | token starts with {tok[:4]}, length {len(tok)}")
        found = [p['instagram_business_account'] for p in pages.get('data', []) if p.get('instagram_business_account')]
        want = os.environ.get('IG_USERNAME', '').strip().lstrip('@').lower()
        pick = next((a for a in found if want and a.get('username', '').lower() == want), found[0] if found else None)
        if not pick: raise RuntimeError(f'Instagram rejected the token ({ig_err}); as a Facebook token it has no linked Instagram account. Token starts with {tok[:4]}, length {len(tok)}')
        ig = pick['id']
    return g, ig, tok


def check(version='v25.0'):
    """For dry runs: say which Instagram account the token posts to, without posting."""
    g, ig, tok = _account(version)
    url = f'{g}/me' if 'graph.instagram.com' in g else f'{g}/{ig}'
    me = requests.get(url, params={'fields': 'username', 'access_token': tok}, timeout=60).json()
    return me.get('username') or me


def host_video(video, log=print):
    """Instagram's direct upload refuses full-size videos (ProcessingFailedError), but it happily fetches them from a link.
    The finished video is put on the repo's 'media' branch (one commit, overwritten every time, so the repo never grows)
    and Instagram downloads it from raw.githubusercontent.com."""
    repo = os.environ.get('GITHUB_REPOSITORY')
    if not repo: return None
    name = re.sub(r'[^A-Za-z0-9._-]', '-', os.path.basename(video))
    git = lambda *a, **k: subprocess.run(['git', *a], check=True, capture_output=True, text=True, **k).stdout.strip()
    blob = git('hash-object', '-w', video)
    tree = git('mktree', input=f'100644 blob {blob}\t{name}\n')
    commit = git('-c', 'user.name=stickwise-autopilot', '-c', 'user.email=autopilot@users.noreply.github.com', 'commit-tree', tree, '-m', f'media: {name}')
    git('push', '-f', 'origin', f'{commit}:refs/heads/media')
    url = f'https://raw.githubusercontent.com/{repo}/media/{name}'
    for _ in range(12):  # wait until the file is reachable
        try:
            if requests.head(url, timeout=30).status_code == 200: break
        except requests.RequestException: pass
        time.sleep(5)
    log(f'  instagram: video hosted for Instagram at {url}')
    return url


def upload(video, caption, version='v25.0', ai=True, log=print, kind='REELS'):
    """Preferred: Instagram fetches the video from a link (works for any size). Fallback: direct upload."""
    try:
        url = host_video(video, log)
    except Exception as e:
        log(f'  instagram: could not host the video ({str(e)[:120]}), using direct upload'); url = None
    last = None
    for attempt in range(3):
        try:
            return _upload_once(video, caption, version, ai, log, url, kind)
        except RuntimeError as e:
            last = e
            if not any(k in str(e) for k in ('ProcessingFailedError', 'upload failed', 'processing failed', 'timed out')): raise
            log(f'  instagram: attempt {attempt + 1} failed ({str(e)[:80]}), retrying in 30 s'); time.sleep(30)
    raise last


def _upload_once(video, caption, version='v25.0', ai=True, log=print, url=None, kind='REELS'):
    g, ig, tok = _account(version)
    data = {'media_type': kind, 'access_token': tok}
    if kind == 'REELS': data.update({'caption': caption[:2150], 'share_to_feed': 'true'})
    data.update({'video_url': url} if url else {'upload_type': 'resumable'})
    if ai: data['is_ai_generated'] = 'true'
    r = requests.post(f'{g}/{ig}/media', data=data, timeout=60)
    if r.status_code != 200 and ai:  # older API versions may not know is_ai_generated
        data.pop('is_ai_generated'); r = requests.post(f'{g}/{ig}/media', data=data, timeout=60)
    if r.status_code != 200: raise RuntimeError(f'instagram create failed: HTTP {r.status_code} {r.text[:400]}')
    cid = r.json()['id']
    if not url:
        uri = r.json().get('uri') or f'https://rupload.facebook.com/ig-api-upload/{version}/{cid}'
        size = os.path.getsize(video)
        with open(video, 'rb') as fh:
            u = requests.post(uri, headers={'Authorization': f'OAuth {tok}', 'offset': '0', 'file_size': str(size)}, data=fh, timeout=600)
        if u.status_code != 200: raise RuntimeError(f'instagram upload failed: HTTP {u.status_code} {u.text[:400]}')
    log('  instagram: video sent, Instagram is processing it...')
    for _ in range(60):
        s = requests.get(f'{g}/{cid}', params={'fields': 'status_code,status', 'access_token': tok}, timeout=60).json()
        code = s.get('status_code')
        if code == 'FINISHED': break
        if code in ('ERROR', 'EXPIRED'): raise RuntimeError(f'instagram processing failed: {s}')
        time.sleep(10)
    else:
        raise RuntimeError('instagram processing timed out')
    p = requests.post(f'{g}/{ig}/media_publish', data={'creation_id': cid, 'access_token': tok}, timeout=120)
    if p.status_code != 200: raise RuntimeError(f'instagram publish failed: HTTP {p.status_code} {p.text[:400]}')
    mid = p.json()['id']
    log(f'  instagram: published {kind.lower()} {mid}')
    return mid
