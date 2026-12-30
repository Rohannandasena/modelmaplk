"""Posts queued items to the Model Map LK Facebook Page.

Each file in ops/facebook/queue/*.json looks like:
  {"message": "caption text", "image": "https://modelmap.lk/img/fb/x-si.jpg", "link": "https://modelmap.lk/stories/x/"}
"image" is optional (then the link is posted as a link preview).

Runs in GitHub Actions (.github/workflows/facebook.yml) with two repository secrets:
  FB_PAGE_ID     the Page's ID
  FB_PAGE_TOKEN  a long-lived Page access token with pages_manage_posts
Posted items move to ops/facebook/posted/ with the Facebook post id added.
"""
import json, os, sys, time, glob, shutil, urllib.request, urllib.parse, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, 'ops', 'facebook', 'queue')
DONE = os.path.join(ROOT, 'ops', 'facebook', 'posted')
GRAPH = 'https://graph.facebook.com/v21.0'

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}

def live(url, tries=12, wait=15):
    """Waits for the site deploy to put the image or page online. Never blocks the post:
    Cloudflare sometimes refuses automated checks while Facebook can still fetch the page."""
    last = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                if r.status < 400:
                    return True
                last = r.status
        except urllib.error.HTTPError as e:
            last = e.code
            if e.code in (401, 403, 429, 503):
                print(f'{url}: check refused ({e.code}), posting anyway'); return True
        except Exception as e:
            last = type(e).__name__
        time.sleep(wait)
    print(f'{url}: not confirmed online ({last}), posting anyway')
    return True

def call(path, data=None):
    """GET when data is None, else POST. Exits with Facebook's own error text on failure."""
    req = urllib.request.Request(GRAPH + path, data=urllib.parse.urlencode(data).encode() if data is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'Facebook said no ({path.split("?")[0]}): {e.code} {e.read().decode()[:500]}')

def page_access(token, want_id=None):
    """Works with either kind of key.
    - System user / user key: lists the Pages it manages and uses Model Map LK's own Page key.
    - Page key: /me is the Page itself."""
    try:
        pages = call('/me/accounts?' + urllib.parse.urlencode({'fields': 'id,name,access_token', 'access_token': token})).get('data', [])
    except SystemExit:
        pages = []
    if pages:
        pick = next((p for p in pages if want_id and p['id'] == want_id), None) \
            or next((p for p in pages if 'model map' in p.get('name', '').lower()), None) or pages[0]
        print(f"Posting as Page: {pick.get('name')} ({pick['id']})")
        return pick['id'], pick['access_token']
    me = call('/me?' + urllib.parse.urlencode({'fields': 'id,name', 'access_token': token}))
    print(f"Posting with a Page key: {me.get('name')} ({me['id']})")
    return me['id'], token

def post(path, data):
    return call(path, data)

def main():
    page, token = os.environ.get('FB_PAGE_ID'), os.environ.get('FB_PAGE_TOKEN')
    items = sorted(glob.glob(os.path.join(Q, '*.json')))
    if not items:
        print('Nothing queued.'); return
    if not token:
        print('FB_PAGE_TOKEN secret is not set yet; leaving the queue as it is.'); return
    page, token = page_access(token, page)
    os.makedirs(DONE, exist_ok=True)
    for f in items:
        it = json.load(open(f, encoding='utf-8'))
        msg = it['message']
        for u in [it.get('image'), it.get('link')]:
            if u:
                live(u)
        if it.get('image'):
            res = post(f'/{page}/photos', {'url': it['image'], 'caption': msg, 'access_token': token})
        else:
            res = post(f'/{page}/feed', {'message': msg, 'link': it.get('link', ''), 'access_token': token})
        it['facebook_id'] = res.get('post_id') or res.get('id')
        it['posted_at'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        json.dump(it, open(os.path.join(DONE, os.path.basename(f)), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        os.remove(f)
        print('Posted', os.path.basename(f), it['facebook_id'])

if __name__ == '__main__':
    main()
