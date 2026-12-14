"""YouTube upload with the official Data API (free). Needs secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Note: until your Google Cloud project passes YouTube's free API audit, uploads made through the API are locked as private."""
import os


def configured():
    return all(os.environ.get(k) for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN'))


def check():
    """For dry runs: prove the three secrets work by getting a fresh access token (uploads nothing)."""
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    creds = Credentials(None, refresh_token=os.environ['YT_REFRESH_TOKEN'].strip(), token_uri='https://oauth2.googleapis.com/token',
                        client_id=os.environ['YT_CLIENT_ID'].strip(), client_secret=os.environ['YT_CLIENT_SECRET'].strip(),
                        scopes=['https://www.googleapis.com/auth/youtube.upload'])
    creds.refresh(Request())
    return 'ok, connection works' if creds.token else 'no token'


def upload(video, title, description, tags, privacy='public', category='27', ai=True, log=print):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds = Credentials(None, refresh_token=os.environ['YT_REFRESH_TOKEN'].strip(), token_uri='https://oauth2.googleapis.com/token',
                        client_id=os.environ['YT_CLIENT_ID'].strip(), client_secret=os.environ['YT_CLIENT_SECRET'].strip(),
                        scopes=['https://www.googleapis.com/auth/youtube.upload'])
    yt = build('youtube', 'v3', credentials=creds, cache_discovery=False)
    body = {'snippet': {'title': title[:100], 'description': description[:4900], 'tags': tags[:15], 'categoryId': category},
            'status': {'privacyStatus': privacy, 'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': bool(ai)}}
    req = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(video, mimetype='video/mp4', resumable=True, chunksize=8 * 1024 * 1024))
    resp = None
    while resp is None:
        st, resp = req.next_chunk()
        if st: log(f'  youtube upload {int(st.progress() * 100)}%')
    log(f'  youtube: https://youtube.com/shorts/{resp["id"]}')
    return resp['id']


def set_thumbnail(video_id, path):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds = Credentials(None, refresh_token=os.environ['YT_REFRESH_TOKEN'].strip(), token_uri='https://oauth2.googleapis.com/token',
                        client_id=os.environ['YT_CLIENT_ID'].strip(), client_secret=os.environ['YT_CLIENT_SECRET'].strip(),
                        scopes=['https://www.googleapis.com/auth/youtube.upload'])
    yt = build('youtube', 'v3', credentials=creds, cache_discovery=False)
    yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(path, mimetype='image/jpeg')).execute()
