"""Upload a video to YouTube with the Data API v3 (resumable upload).

Needs env vars YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
"""
import json, os, sys, time
import requests

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"


def access_token():
    r = requests.post(TOKEN_URL, data={
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }, timeout=30)
    if r.status_code != 200:
        sys.exit(f"Token refresh failed ({r.status_code}): {r.text}")
    return r.json()["access_token"]


def upload(path, title, description, tags, privacy="public", thumbnail=None):
    tok = access_token()
    meta = {
        "snippet": {"title": title[:100], "description": description[:5000],
                    "tags": tags, "categoryId": "10", "defaultLanguage": "en",
                    "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": True,
                   "embeddable": True},
    }
    size = os.path.getsize(path)
    r = requests.post(UPLOAD_URL, params={"uploadType": "resumable", "part": "snippet,status"},
                      headers={"Authorization": f"Bearer {tok}",
                               "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4",
                               "X-Upload-Content-Length": str(size)},
                      data=json.dumps(meta), timeout=60)
    if r.status_code != 200:
        sys.exit(f"Upload init failed ({r.status_code}): {r.text}")
    loc = r.headers["Location"]
    for attempt in range(5):
        with open(path, "rb") as f:
            r = requests.put(loc, data=f, headers={"Authorization": f"Bearer {tok}",
                                                    "Content-Type": "video/mp4"}, timeout=600)
        if r.status_code in (200, 201):
            break
        if r.status_code < 500:
            sys.exit(f"Upload failed ({r.status_code}): {r.text}")
        time.sleep(2 ** attempt * 5)
    else:
        sys.exit("Upload failed after retries")
    vid = r.json()["id"]
    print(f"Uploaded: https://youtu.be/{vid} ({r.json()['status']['privacyStatus']})")
    if thumbnail:  # needs a verified channel; skip quietly if refused
        with open(thumbnail, "rb") as f:
            t = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
                              params={"videoId": vid}, data=f,
                              headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/png"},
                              timeout=60)
        if t.status_code != 200:
            print(f"Thumbnail not set ({t.status_code}); channel may need phone verification.")
    return vid
