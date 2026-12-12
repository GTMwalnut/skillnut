"""Submit live URLs to Bing with the Bing Webmaster Tools URL Submission API.

Usage:
    python scripts/bing_submit.py https://www.example.com/post/<slug> [more URLs]

Reads the API key from the environment variable BING_WEBMASTER_API_KEY.
The key is never printed: output shows only the URL count and Bing's reply status.
If the variable is not set, the script says so and exits 2 (the run skips Bing and notes it).
"""
import json
import os
import sys
import urllib.error
import urllib.request

import json as _json, os as _os
def _load_cfg():
    p = _os.environ.get('BLOG_CONFIG') or 'blog-config.json'
    if not _os.path.exists(p):
        print('blog-config.json not found. Run from the ./blog folder, or set BLOG_CONFIG to its path.')
        raise SystemExit(2)
    return _json.load(open(p, encoding='utf-8'))
CFG = _load_cfg()
SITE = CFG['site_url'].rstrip('/')
SITE_URL = SITE
ENDPOINT = "https://ssl.bing.com/webmaster/api.svc/json/SubmitUrlbatch?apikey="


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    urls = [u.strip() for u in sys.argv[1:] if u.strip()]
    if not urls:
        print("Give at least one URL.")
        return 1
    bad = [u for u in urls if not u.startswith(SITE_URL + "/")]
    if bad:
        print(f"Only {SITE_URL} URLs can be submitted. Rejected: {', '.join(bad)}")
        return 1
    key = os.environ.get("BING_WEBMASTER_API_KEY", "").strip()
    if not key:
        print("BING_WEBMASTER_API_KEY is not set. Skipping Bing.")
        return 2

    body = json.dumps({"siteUrl": SITE_URL, "urlList": urls}).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT + key,
        data=body,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"Bing accepted {len(urls)} URL(s). HTTP {resp.status}.")
            return 0
    except urllib.error.HTTPError as e:
        # Bing's error body names the problem (quota, unverified site); it does not echo the key.
        detail = e.read().decode("utf-8", "replace")[:300].replace(key, "***")
        print(f"Bing refused the submission. HTTP {e.code}. {detail}")
        return 1
    except urllib.error.URLError as e:
        print(f"Could not reach Bing: {e.reason}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
