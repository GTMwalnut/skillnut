"""Check a published blog post on the test site or live.

Usage:
  python scripts/postpublish_check.py URL [--videos ID1,ID2] [--image IMAGE_URL] [--sweep]

Checks that the page returns 200, has a non-empty title and meta description, contains every
video ID and the hero image, and has structured data (ld+json). --sweep also fetches every URL
in the live sitemap and reports any that do not return 200.
Exit code 1 if any FAIL.
"""
import argparse, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import json as _json, os as _os
def _load_cfg():
    p = _os.environ.get('BLOG_CONFIG') or 'blog-config.json'
    if not _os.path.exists(p):
        print('blog-config.json not found. Run from the ./blog folder, or set BLOG_CONFIG to its path.')
        raise SystemExit(2)
    return _json.load(open(p, encoding='utf-8'))
CFG = _load_cfg()
SITE = CFG['site_url'].rstrip('/')

SITEMAP = SITE + '/sitemap.xml'
STAGING_HOST = re.sub(r'^https?://', '', CFG.get('staging_url', '')).split('/')[0] or 'webflow.io'
UA = {'User-Agent': 'Mozilla/5.0 (blog post check)'}
results = []


def add(status, msg):
    results.append((status, msg))


def fetch(url, timeout=40):
    sep = '&' if '?' in url else '?'
    req = urllib.request.Request(url + sep + 'v=%d' % time.time(), headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.getcode(), r.read().decode('utf-8', 'ignore')


def status_of(url):
    try:
        code, _ = fetch(url, 30)
        return url, code
    except urllib.error.HTTPError as e:
        return url, e.code
    except Exception as e:
        return url, type(e).__name__


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument('url')
    ap.add_argument('--videos', default='')
    ap.add_argument('--image', default='')
    ap.add_argument('--sweep', action='store_true')
    a = ap.parse_args()

    html = ''
    try:
        code, html = fetch(a.url)
        add('PASS' if code == 200 else 'FAIL', 'Page returned %s.' % code)
    except urllib.error.HTTPError as e:
        add('FAIL', 'Page returned %s.' % e.code)
    except Exception as e:
        add('FAIL', 'Page could not be fetched (%s).' % type(e).__name__)

    if html:
        m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
        title = (m.group(1).strip() if m else '')
        add('PASS' if title else 'FAIL', 'Title: "%s"' % title if title else 'The page has an empty title.')
        m = re.search(r'<meta[^>]+name=["\']description["\'][^>]*>', html, re.I)
        desc = ''
        if m:
            c = re.search(r'content=["\']([^"\']*)["\']', m.group(0), re.I)
            desc = c.group(1).strip() if c else ''
        add('PASS' if desc else 'FAIL', 'Meta description: %d characters.' % len(desc) if desc else 'The page has no meta description.')
        robots = re.search(r'<meta[^>]+name=["\']robots["\'][^>]*content=["\']([^"\']*)', html, re.I)
        if robots and 'noindex' in robots.group(1).lower() and STAGING_HOST not in a.url:
            add('FAIL', 'The live page says noindex.')
        canon = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', html, re.I)
        if canon and STAGING_HOST not in a.url and canon.group(1).rstrip('/') != a.url.rstrip('/'):
            add('WARN', 'Canonical points elsewhere: %s' % canon.group(1))
        for vid in [v.strip() for v in a.videos.split(',') if v.strip()]:
            add('PASS' if vid in html else 'FAIL', 'Video %s %s.' % (vid, 'found' if vid in html else 'missing from the page'))
        if a.image:
            name = a.image.rsplit('/', 1)[-1].split('?')[0]
            found = a.image in html or (name and name in html)
            add('PASS' if found else 'FAIL', 'Hero image %s.' % ('found' if found else 'missing from the page'))
        ld = len(re.findall(r'application/ld\+json', html, re.I))
        add('PASS' if ld else 'WARN', '%d structured data block(s).' % ld if ld else 'No structured data (ld+json) on the page. Tell the owner if the template should have it.')

    if a.sweep:
        try:
            _, sm = fetch(SITEMAP)
            urls = sorted(set(re.findall(r'<loc>([^<]+)</loc>', sm)))
            with ThreadPoolExecutor(8) as ex:
                res = list(ex.map(status_of, urls))
            bad = [(u, c) for u, c in res if c != 200]
            if bad:
                add('FAIL', '%d of %d sitemap URLs do not return 200: %s' % (len(bad), len(urls), '; '.join('%s (%s)' % b for b in bad[:10])))
            else:
                add('PASS', 'All %d sitemap URLs return 200.' % len(urls))
            if a.url.startswith(SITE + '/'):
                inmap = a.url.rstrip('/') in [u.rstrip('/') for u in urls]
                add('PASS' if inmap else 'WARN', 'The post is %s the sitemap%s.' % ('in' if inmap else 'not yet in', '' if inmap else ' (check again in a few minutes)'))
        except Exception as e:
            add('FAIL', 'Sitemap sweep failed (%s).' % type(e).__name__)

    for s, m in results:
        print('%-5s %s' % (s, m))
    fails = sum(1 for r in results if r[0] == 'FAIL')
    print('\n%d FAIL, %d WARN, %d PASS' % (fails, sum(1 for r in results if r[0] == 'WARN'), sum(1 for r in results if r[0] == 'PASS')))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
