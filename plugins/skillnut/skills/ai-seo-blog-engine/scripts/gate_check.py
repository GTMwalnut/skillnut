"""Pre-publish gate for one blog post (ai-seo-blog-engine).

Settings come from blog-config.json in the current folder (see references/setup.md).

Usage:
  python scripts/gate_check.py post.json --videos videos.md --posts existing-posts.md [--own] [--no-link-check]

post.json holds the Webflow fields (name, slug, post-body, post-summary, thumbnail-image, meta-title,
meta-description, faq-heading, faq-q1..faq-q6, faq-a1-2..faq-a6-2, author, blog-category) plus
"keyword", "service_url" and "format" (the tracker row's Kind, for example "Best list", "How to").

--own: the post's own item already exists in Webflow (a revision, the publish flow or a refresh).
Its slug may then be in existing-posts.md, and its own title is not counted as a duplicate.

Prints PASS / FAIL / WARN / CHECK for each of the 19 gate checks. Exit code 1 if any FAIL.
CHECK means the writer must confirm it (the script cannot judge it).
"""
import argparse, json, re, sys, urllib.request
import json as _json, os as _os
def _load_cfg():
    p = _os.environ.get('BLOG_CONFIG') or 'blog-config.json'
    if not _os.path.exists(p):
        print('blog-config.json not found. Run from the ./blog folder, or set BLOG_CONFIG to its path.')
        raise SystemExit(2)
    return _json.load(open(p, encoding='utf-8'))
CFG = _load_cfg()
SITE = CFG['site_url'].rstrip('/')
HOST = re.sub(r'^https?://', '', SITE)
ROOT = re.sub(r'^www\\.', '', HOST)
POST_PREFIX = SITE + CFG.get('post_path', '/post/')
COMPANY = CFG.get('company_name', 'our company')

BANNED_TOOLS = [w.lower() for w in CFG.get('banned_terms', [])]
# Our own prices as regexes (hard rule: never in a post).
OUR_PRICES = CFG.get('own_price_patterns', [])
VIDEO_VOICE = re.compile(r"\b(the presenter|(the|our|this) video'?s? (says|said|notes|describes|names|gives|recommends|suggests|puts|argues|explains|shows|covers|mentions|is blunt|view|opinion|advice)|(in|from|per|according to) (the|our|this) video\b(?! page)|(the|this) video below)", re.I)
ANON_CLIENTS = [w.lower() for w in CFG.get('never_name', [])]
PEOPLE_REACHED = re.compile(r'(people|contacts|prospects|leads)\s+(reached|contacted)|reached\s+[\d,]+\s+(people|contacts|prospects)', re.I)
ALLOWED_TAGS = {'h2', 'h3', 'p', 'ul', 'ol', 'li', 'strong', 'a', 'blockquote', 'div', 'table', 'thead', 'tbody',
                'tr', 'th', 'td', 'iframe', 'figure', 'img', 'figcaption', 'br', 'span'}


def _chars(*codes):
    # Build a regex character class from code points; a (start, end) pair is a range.
    out = ''
    for c in codes:
        out += chr(c[0]) + '-' + chr(c[1]) if isinstance(c, tuple) else chr(c)
    return '[' + out + ']'


DASH = re.compile(_chars(0x2014, 0x2013, 0x2012, 0x2015))
DOUBLE_HYPHEN = re.compile(r'\s--\s|\w--\w')
SPACED_HYPHEN = re.compile(r'\w - \w')
ARROW = re.compile('(' + '|'.join(chr(c) for c in (0x2192, 0x2190, 0x2794, 0x27a1, 0x21d2, 0x279c)) + '|-&gt;|->|=>|&rarr;)')
ITALIC = re.compile(r'<\s*(em|i)(\s[^>]*)?>', re.I)
BARE_URL = re.compile(r'(https?://|www\.)[^\s<]+', re.I)

results = []


def add(n, status, msg):
    results.append((n, status, msg))


def text_of(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html or '')).strip()


def has_kw(text, kw):
    t, k = text.lower(), kw.lower()
    if k in t:
        return 'exact'
    words = [w for w in re.findall(r'[a-z0-9.]+', k) if len(w) > 2]
    if words and all(w in t for w in words):
        return 'words'
    return ''


def norm_title(s):
    return re.sub(r'\s+', ' ', (s or '').strip().lower())


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument('post')
    ap.add_argument('--videos', default='videos.md')
    ap.add_argument('--posts', default='existing-posts.md')
    ap.add_argument('--own', action='store_true')
    ap.add_argument('--no-link-check', action='store_true')
    a = ap.parse_args()
    p = json.load(open(a.post, encoding='utf-8'))
    kw = p.get('keyword', '').strip()
    body = p.get('post-body', '') or ''
    fmt = (p.get('format') or '').lower()
    service = (p.get('service_url') or '').rstrip('/')
    slug = p.get('slug', '')
    posts_md = open(a.posts, encoding='utf-8').read()
    rows = re.findall(r'^\| ([a-z0-9-]+) \| (live|DRAFT) \| (.*?) \| (.*?) \| (.*?) \|\s*$', posts_md, re.M)
    existing = {r[0]: r[1] for r in rows}
    videos_md = open(a.videos, encoding='utf-8').read()
    our_ids = set(re.findall(r'^\| [^|]+ \| ([A-Za-z0-9_-]{11}) \|', videos_md, re.M))
    if not rows:
        add(0, 'FAIL', 'No post rows found in %s. Write it in the format from setup step 2a.' % a.posts)
    if not fmt:
        add(0, 'WARN', 'No "format" in post.json (the tracker row\'s Kind). Length ranges assume a normal post.')

    # 1 slug
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', slug):
        add(1, 'FAIL', 'Slug "%s" is not lowercase words joined by hyphens.' % slug)
    elif slug in existing and not a.own:
        add(1, 'FAIL', 'Slug "%s" already exists in the blog (%s).' % (slug, existing[slug]))
    elif a.own:
        add(1, 'PASS' if slug in existing else 'WARN', 'Own item%s.' % ('' if slug in existing else ', but its slug is not in the snapshot: check the Webflow item'))
    else:
        expected = re.sub(r'[^a-z0-9]+', '-', kw.lower()).strip('-')
        note = '' if slug == expected else ' Note: the keyword as a slug would be "%s".' % expected
        add(1, 'CHECK', 'Slug "%s" is not in the snapshot. Confirm %s%s does not return 200.%s' % (slug, POST_PREFIX, slug, note))

    # 2 meta title
    mt = p.get('meta-title', '')
    k = has_kw(mt, kw)
    if len(mt) > 60:
        add(2, 'FAIL', 'Meta title is %d characters (max 60): "%s"' % (len(mt), mt))
    elif not k:
        add(2, 'FAIL', 'Meta title does not contain the keyword "%s".' % kw)
    elif len(mt) < 50:
        add(2, 'WARN', 'Meta title is only %d characters (aim for 50 to 60): "%s"' % (len(mt), mt))
    else:
        add(2, 'PASS' if k == 'exact' else 'WARN', 'Meta title %d characters%s.' % (len(mt), '' if k == 'exact' else ', keyword words present but not the exact phrase'))

    # 3 meta description
    md = p.get('meta-description', '')
    if len(md) > 155:
        add(3, 'FAIL', 'Meta description is %d characters (max 155).' % len(md))
    elif len(md) < 120:
        add(3, 'FAIL', 'Meta description is only %d characters (aim for 140 to 155).' % len(md))
    else:
        add(3, 'PASS' if len(md) >= 140 else 'WARN', 'Meta description %d characters.' % len(md))

    # 4 keyword placement
    paras = [text_of(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S | re.I)]
    paras = [x for x in paras if x]
    h2s = [text_of(x) for x in re.findall(r'<h2[^>]*>(.*?)</h2>', body, re.S | re.I)]
    first = has_kw(paras[0], kw) if paras else ''
    last = any(has_kw(x, kw) for x in paras[-4:]) if paras else False
    inh2 = [has_kw(h, kw) for h in h2s]
    miss = []
    if not first: miss.append('first paragraph')
    if not last: miss.append('closing paragraphs')
    if not any(inh2): miss.append('any H2')
    if miss:
        add(4, 'FAIL', 'Keyword "%s" missing from: %s.' % (kw, ', '.join(miss)))
    else:
        add(4, 'PASS' if first == 'exact' and 'exact' in inh2 else 'WARN', 'Keyword in first paragraph, closing paragraphs and %d H2(s).' % sum(1 for x in inh2 if x))
    if not has_kw(p.get('name', ''), kw):
        add(4, 'WARN', 'The title (name) does not contain the keyword.')

    # 5 answer on first screen
    add(5, 'CHECK', 'Does the opening answer the search? Opening: "%s"' % (paras[0][:300] if paras else '(no paragraph found)'))

    # 6 length
    words = len(text_of(body).split())
    lo, hi = (2000, 3500) if any(x in fmt for x in ('best', 'list', 'guide')) else (1200, 2500)
    if words < 500:
        add(6, 'FAIL', '%d words. Too thin for any search.' % words)
    elif words < lo or words > hi:
        add(6, 'WARN', '%d words; usual range for this format is %d to %d. Fine if the search is fully answered and nothing is padded.' % (words, lo, hi))
    else:
        add(6, 'PASS', '%d words.' % words)
    # headings every 200 to 300 words
    chunks = re.split(r'<h[23][^>]*>', body, flags=re.I)
    longest = max((len(text_of(c).split()) for c in chunks), default=0)
    if longest > 400:
        add(6, 'WARN', 'One stretch has %d words without an H2 or H3 (aim for one every 200 to 300 words).' % longest)

    # 7 tables with scroll wrapper
    tables = len(re.findall(r'<table', body, re.I))
    wrapped = len(re.findall(r"data-rt-embed-type=['\"]true['\"]>\s*<div[^>]*overflow-x\s*:\s*auto[^>]*>\s*<table", body, re.I))
    if tables == 0:
        add(7, 'FAIL', 'No table.')
    elif wrapped < tables:
        add(7, 'FAIL', '%d table(s), only %d inside the embed + overflow-x:auto wrapper.' % (tables, wrapped))
    else:
        add(7, 'PASS', '%d table(s), all wrapped.' % tables)

    # 8 CTAs
    cta_iter = [m for m in re.finditer(r'<blockquote[^>]*>(.*?)</blockquote>', body, re.S | re.I) if '<a ' in m.group(1).lower()]
    ctas = [m.group(1) for m in cta_iter]
    arrows = [q for q in ctas if ARROW.search(q)]
    if len(ctas) < 3:
        add(8, 'FAIL', '%d CTA block(s) with a link; need 3.' % len(ctas))
    elif arrows:
        add(8, 'FAIL', '%d CTA(s) contain an arrow.' % len(arrows))
    else:
        add(8, 'PASS', '%d CTA blocks, no arrows.' % len(ctas))
    if cta_iter and words:
        before = len(text_of(body[:cta_iter[0].start()]).split())
        share = before * 100 // words
        if share > 35:
            add(8, 'WARN', 'The first CTA comes after %d%% of the post (aim for the first third).' % share)
    if ARROW.search(text_of(body)) or ARROW.search(body.replace('-->', '')):
        add(8, 'WARN', 'An arrow appears somewhere in the body. Arrows are not allowed in CTAs.')

    # 9 internal links
    links = re.findall(r'href=["\']([^"\']+)["\']', body, re.I)
    post_links = sorted(set(re.sub(r'[?#].*$', '', l).rstrip('/') for l in links if l.startswith(POST_PREFIX)))
    self_links = [l for l in post_links if l.rsplit('/', 1)[-1] == slug]
    post_links = [l for l in post_links if l not in self_links]
    bad = [l for l in post_links if existing.get(l.rsplit('/', 1)[-1]) != 'live']
    service_ok = bool(service) and any(l.rstrip('/') == service for l in links)
    rel = [l for l in links if l.startswith('/') or (ROOT in re.sub(r'^https?://', '', l).split('/')[0] and not l.startswith(SITE) and re.sub(r'^https?://', '', l).split('/')[0] in (ROOT, HOST))]
    msgs = []
    status = 'PASS'
    if not 2 <= len(post_links) <= 4:
        status = 'FAIL'; msgs.append('%d links to other posts (need 2 to 4, Related reading included)' % len(post_links))
    if bad:
        status = 'FAIL'; msgs.append('links to posts that are not live: %s' % ', '.join(bad))
    if not service_ok:
        status = 'FAIL'; msgs.append('no link to the service page %s' % (service or '(service_url missing)'))
    if rel:
        status = 'FAIL'; msgs.append('relative or non-www internal links: %s' % ', '.join(rel[:5]))
    if self_links:
        status = 'FAIL'; msgs.append('the post links to itself')
    add(9, status, '; '.join(msgs) if msgs else '%d post links, service page linked.' % len(post_links))

    # 10 external links
    ext = sorted(set(l for l in links if l.startswith('http') and ROOT not in l and 'youtube.com/embed' not in l))
    if a.no_link_check:
        add(10, 'CHECK', '%d external link(s) not checked: %s' % (len(ext), ', '.join(ext)))
    else:
        failed, unchecked = [], []
        for u in ext:
            try:
                req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}, method='GET')
                code = urllib.request.urlopen(req, timeout=20).getcode()
                if code != 200:
                    failed.append('%s (%s)' % (u, code))
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 429):
                    unchecked.append('%s (%s, check in a browser)' % (u, e.code))
                else:
                    failed.append('%s (%s)' % (u, e.code))
            except Exception as e:
                unchecked.append('%s (%s)' % (u, type(e).__name__))
        if failed:
            add(10, 'FAIL', 'Broken: ' + '; '.join(failed))
        elif unchecked:
            add(10, 'CHECK', 'Could not confirm: ' + '; '.join(unchecked))
        else:
            add(10, 'PASS', '%d external link(s) return 200.' % len(ext))

    # 11 video IDs
    vids = set(re.findall(r'(?:youtube\.com/embed/|youtube-nocookie\.com/embed/|youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{11})', body))
    foreign = vids - our_ids
    if foreign:
        add(11, 'FAIL', 'Video IDs not in videos.md: %s' % ', '.join(sorted(foreign)))
    else:
        add(11, 'PASS', '%d video(s), all ours.' % len(vids) if vids else 'No videos (fine only if none fits).')

    # 12 FAQs
    faqs = sum(1 for i in range(1, 7) if (p.get('faq-q%d' % i) or '').strip() and text_of(p.get('faq-a%d-2' % i, '')))
    half = sum(1 for i in range(1, 7) if bool((p.get('faq-q%d' % i) or '').strip()) != bool(text_of(p.get('faq-a%d-2' % i, ''))))
    if not 4 <= faqs <= 6 or half:
        add(12, 'FAIL', '%d complete FAQ(s), %d question/answer mismatch(es). Need 4 to 6 complete.' % (faqs, half))
    else:
        add(12, 'PASS', '%d FAQs.' % faqs)
    if not (p.get('faq-heading') or '').strip():
        add(12, 'FAIL', 'FAQ heading is empty.')

    # 13 facts and sources
    add(13, 'CHECK', 'Confirm: every fact about another company or tool was checked on its official site today; every claim about our work has a named source in the review card; numbers from call recordings are flagged.')
    if any(x in fmt for x in ('best', 'list', 'top ')):
        t = text_of(body).lower()
        miss = [w for w, ok in (('the ranking criteria', 'criteria' in t), ('that %s is our company' % COMPANY, 'our company' in t or 'we run' in t or 'disclosure' in t)) if not ok]
        if miss:
            add(13, 'WARN', 'List post: could not find %s. Lists publish their criteria and say openly that the company is ours.' % ' or '.join(miss))

    # 14 banned names and counts
    alltext = ' '.join(str(v) for v in p.values() if isinstance(v, str)).lower()
    hits = [w for w in BANNED_TOOLS if w in alltext] + [w for w in ANON_CLIENTS if w in alltext]
    if any(re.search(rx, alltext) for rx in OUR_PRICES):
        hits.append('one of our own prices')
    vv = VIDEO_VOICE.search(text_of(alltext))
    if vv:
        hits.append('"%s" (write the points as our own view; the text never points to a video)' % vv.group(0))
    if PEOPLE_REACHED.search(text_of(alltext)):
        hits.append('a "people reached" style count')
    add(14, 'FAIL' if hits else 'PASS', ('Remove: ' + ', '.join(hits)) if hits else 'No banned tools, anonymous clients, reach counts, our prices or "the video says" phrasing.')

    # 15 dashes, double hyphens, italics
    probs, warns = [], []
    for k2, v in p.items():
        if isinstance(v, str):
            t = text_of(v) if '<' in v else v
            if DASH.search(t): probs.append('long dash in %s' % k2)
            if DOUBLE_HYPHEN.search(t): probs.append('double hyphen in %s' % k2)
            if ITALIC.search(v): probs.append('italics in %s' % k2)
            m = SPACED_HYPHEN.search(t)
            if m: warns.append('%s: "...%s..."' % (k2, t[max(0, m.start() - 30):m.end() + 30]))
    add(15, 'FAIL' if probs else 'PASS', '; '.join(probs) if probs else 'No long dashes, double hyphens or italics. Confirm there are no sentence fragments.')
    if warns:
        add(15, 'WARN', 'A spaced hyphen may be used as a dash (rewrite unless it is a range or a name): ' + '; '.join(warns[:5]))

    # 16 hero image
    img = p.get('thumbnail-image') or {}
    if isinstance(img, dict) and img.get('url') and img.get('alt'):
        add(16, 'PASS' if has_kw(img['alt'], kw) else 'WARN', 'Hero image set%s.' % ('' if has_kw(img['alt'], kw) else '; alt text lacks the keyword'))
    else:
        add(16, 'WARN', 'No hero image or alt text. Flag "hero image needed" in the review card.')

    # 17 related reading
    rr = [h for h in h2s if 'related reading' in h.lower()]
    add(17, 'PASS' if rr else 'FAIL', 'Related reading section found.' if rr else 'No H2 called "Related reading".')

    # 18 allowed tags, bare URLs
    tags = set(t.lower() for t in re.findall(r'<\s*([a-zA-Z][a-zA-Z0-9]*)', body))
    bad_h = sorted(t for t in tags if t in ('h1', 'h4', 'h5', 'h6'))
    other = sorted(t for t in tags - ALLOWED_TAGS if t not in bad_h and t not in ('em', 'i'))
    if bad_h:
        add(18, 'FAIL', 'Headings not allowed in the body: %s (use H2 and H3 only).' % ', '.join(bad_h))
    else:
        add(18, 'PASS', 'Only H2 and H3 headings.')
    if other:
        add(18, 'WARN', 'Tags outside the allowed list: %s.' % ', '.join(other))
    bare = BARE_URL.findall(text_of(body))
    if bare:
        add(18, 'WARN', '%d bare URL(s) in the text. Link words instead.' % len(bare))

    # 19 duplicate titles
    mine = {norm_title(p.get('name')), norm_title(mt)} - {''}
    dupes = []
    for r in rows:
        if a.own and r[0] == slug:
            continue
        for other_t in (r[2], r[4]):
            if norm_title(other_t) in mine:
                dupes.append('%s ("%s")' % (r[0], other_t.strip()))
    add(19, 'FAIL' if dupes else 'PASS', ('Same title or meta title as: ' + ', '.join(sorted(set(dupes)))) if dupes else 'Title and meta title are unique.')

    for f in ('name', 'post-summary', 'author', 'blog-category'):
        if not (p.get(f) or '').strip():
            add(0, 'FAIL', 'Field "%s" is empty.' % f)

    order = {'FAIL': 0, 'WARN': 1, 'CHECK': 2, 'PASS': 3}
    for n, s, m in sorted(results, key=lambda r: (r[0], order[r[1]])):
        print('%-5s %2s  %s' % (s, n if n else '-', m))
    fails = sum(1 for r in results if r[1] == 'FAIL')
    print('\n%d FAIL, %d WARN, %d CHECK, %d PASS' % (fails, sum(1 for r in results if r[1] == 'WARN'), sum(1 for r in results if r[1] == 'CHECK'), sum(1 for r in results if r[1] == 'PASS')))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
