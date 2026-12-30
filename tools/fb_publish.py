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

def live(url, tries=40, wait=15):
    """Waits until the site deploy has put the image or page online."""
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=20) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(wait)
    return False

def post(path, data):
    body = urllib.parse.urlencode(data).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(GRAPH + path, data=body), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'Facebook said no: {e.code} {e.read().decode()[:400]}')

def main():
    page, token = os.environ.get('FB_PAGE_ID'), os.environ.get('FB_PAGE_TOKEN')
    items = sorted(glob.glob(os.path.join(Q, '*.json')))
    if not items:
        print('Nothing queued.'); return
    if not page or not token:
        print('FB_PAGE_ID / FB_PAGE_TOKEN secrets are not set yet; leaving the queue as it is.'); return
    os.makedirs(DONE, exist_ok=True)
    for f in items:
        it = json.load(open(f, encoding='utf-8'))
        msg = it['message']
        for u in [it.get('image'), it.get('link')]:
            if u and not live(u):
                sys.exit(f'{u} is not online yet; try again after the site deploys.')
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
