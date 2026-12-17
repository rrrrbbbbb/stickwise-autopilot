"""Instagram Reels via the official Graph API (Instagram API with Facebook Login), uploading the local file with the
resumable upload on rupload.facebook.com. Needs secrets IG_USER_ID (the Instagram professional account id) and
IG_ACCESS_TOKEN (a long-lived token with instagram_basic + instagram_content_publish)."""
import os, time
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


def upload(video, caption, version='v25.0', ai=True, log=print):
    """Instagram's upload server sometimes answers ProcessingFailedError on the first try; a fresh attempt usually works."""
    last = None
    for attempt in range(3):
        try:
            return _upload_once(video, caption, version, ai, log)
        except RuntimeError as e:
            last = e
            if 'ProcessingFailedError' not in str(e) and 'upload failed' not in str(e): raise
            log(f'  instagram: attempt {attempt + 1} failed ({str(e)[:80]}), retrying in 30 s'); time.sleep(30)
    raise last


def _upload_once(video, caption, version='v25.0', ai=True, log=print):
    g, ig, tok = _account(version)
    data = {'media_type': 'REELS', 'upload_type': 'resumable', 'caption': caption[:2150], 'share_to_feed': 'true', 'access_token': tok}
    if ai: data['is_ai_generated'] = 'true'
    r = requests.post(f'{g}/{ig}/media', data=data, timeout=60)
    if r.status_code != 200 and ai:  # older API versions may not know is_ai_generated
        data.pop('is_ai_generated'); r = requests.post(f'{g}/{ig}/media', data=data, timeout=60)
    if r.status_code != 200: raise RuntimeError(f'instagram create failed: HTTP {r.status_code} {r.text[:400]}')
    cid = r.json()['id']
    uri = r.json().get('uri') or f'https://rupload.facebook.com/ig-api-upload/{version}/{cid}'
    size = os.path.getsize(video)
    with open(video, 'rb') as fh:
        u = requests.post(uri, headers={'Authorization': f'OAuth {tok}', 'offset': '0', 'file_size': str(size)}, data=fh, timeout=600)
    if u.status_code != 200: raise RuntimeError(f'instagram upload failed: HTTP {u.status_code} {u.text[:400]}')
    log('  instagram: video uploaded, processing...')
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
    log(f'  instagram: published media {mid}')
    return mid
