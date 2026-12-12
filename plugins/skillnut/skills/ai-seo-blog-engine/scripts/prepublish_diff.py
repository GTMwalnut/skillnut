import re, time, hashlib, urllib.request, difflib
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
LIVE=SITE; STG=CFG['staging_url'].rstrip('/')
def get(u): return urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'v=%d'%time.time(),headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('utf-8','ignore')
# Webflow renames its stylesheets on every rebuild. Compare what they contain, not their names:
# spacing is ignored, and so are Webflow's own base rules (.w- classes such as .w-lightbox).
CSS={}
def css_key(url):
    if url not in CSS:
        try:
            s=re.sub(r'\s+','',get(url)); rules=s.split('}')
            keep=[r for r in rules if not ('{' in r and all(re.match(r'^(html)?\.w-',x) for x in r.split('{')[0].split(',')))]
            CSS[url]='css:'+hashlib.md5('}'.join(keep).encode()).hexdigest()[:12]
        except Exception as e:
            CSS[url]='CSS UNCHECKED '+url
    return CSS[url]
def css_sub(s):
    s=re.sub(r'href="(https://[^"]+\.css)"',lambda m:'href="'+css_key(m.group(1))+'"',s)
    return re.sub(r'(<link href="css:[^"]*"[^>]*?) integrity="[^"]*"',r'\1',s)
def norm(s):
    s=re.sub(r'<!-- Last Published:[^>]*-->','',s); s=re.sub(r'<meta content="noindex[^>]*>|<meta name="robots"[^>]*>','',s)
    s=re.sub(r'data-wf-domain="[^"]*"','',s); s=re.sub(r'(nonce|data-wf-status)="[^"]*"','',s)
    s=re.sub(r'<script src="[^"]*js/webflow\.[^"]*"[^>]*></script>','',s)
    s=css_sub(s)
    return [l.strip() for l in re.sub(r'>\s*<','>\n<',s).split('\n') if l.strip()]
sm=get(LIVE+'/sitemap.xml'); paths=sorted(set(u[len(LIVE):] if u.startswith(LIVE) else u or '/' for u in re.findall(r'<loc>([^<]+)</loc>',sm)))
def cmp(p):
    try:
        a,b=norm(get(LIVE+p)),norm(get(STG+p))
        d=[l for l in difflib.unified_diff(a,b,lineterm='',n=0) if l[:1] in '+-' and not l.startswith(('+++','---'))]
        return p,d
    except Exception as e: return p,['ERR '+str(e)[:80]]
with ThreadPoolExecutor(6) as ex: res=list(ex.map(cmp,paths))
real=[(p,d) for p,d in res if d]
print(len(paths),'pages;',len(real),'with real differences')
unchecked=sorted(u for u,k in CSS.items() if k.startswith('CSS UNCHECKED'))
if unchecked: print('CSS UNCHECKED:',len(unchecked),'stylesheets could not be fetched, so a renamed stylesheet counts as a difference')
for p,d in real:
    print('##',p,len(d))
    for l in d[:3]: print('   ',re.sub(r'<[^>]+>',' ',l)[:150])
