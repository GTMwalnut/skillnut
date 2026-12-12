"""Clean a blog post JSON before the gate.

Usage: python scripts/clean_text.py post.json

Fixes in place (every text field):
  - removes invisible characters (zero-width spaces and joiners, BOM, soft hyphens, word joiners,
    bidi marks, variation selectors) and turns non-breaking and narrow spaces into normal spaces
  - straightens curly quotes and apostrophes, turns the ellipsis character into "..."
Reports (does not change, because a rewrite is needed):
  - long dashes, double hyphens used as dashes, arrows, italics tags, emoji
Exit code 0 if nothing is left to fix by hand, 1 otherwise.
"""
import json, re, sys


def _chars(*codes):
    # Build a regex character class from code points; a (start, end) pair is a range.
    out = ''
    for c in codes:
        out += chr(c[0]) + '-' + chr(c[1]) if isinstance(c, tuple) else chr(c)
    return '[' + out + ']'


INVISIBLE = re.compile(_chars(0x200b, 0x200c, 0x200d, 0x2060, 0xfeff, 0x00ad, 0x200e, 0x200f, (0x202a, 0x202e), (0x2066, 0x2069), (0xfe00, 0xfe0f), 0x180e))
SPACES = re.compile(_chars(0x00a0, 0x2007, 0x202f, 0x2009, 0x200a, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2008, 0x205f, 0x3000))
QUOTES = {chr(0x2018): "'", chr(0x2019): "'", chr(0x201a): "'", chr(0x201b): "'", chr(0x2032): "'",
          chr(0x201c): '"', chr(0x201d): '"', chr(0x201e): '"', chr(0x201f): '"', chr(0x2033): '"', chr(0x2026): '...'}
DASH = re.compile(_chars(0x2014, 0x2013, 0x2012, 0x2015, 0x2212))
ARROW = re.compile('(' + '|'.join(chr(c) for c in (0x2192, 0x2190, 0x2794, 0x27a1, 0x21d2, 0x279c)) + '|-&gt;|->|=>|&rarr;)')
ITALIC = re.compile(r'<\s*(em|i)(\s[^>]*)?>', re.I)
DOUBLE_HYPHEN = re.compile(r'\s--\s|\w--\w')
EMOJI = re.compile(_chars((0x1F300, 0x1FAFF), (0x2600, 0x27bf)))
WEBFLOW_ZWJ_PARA = re.compile(r'<p>\s*' + chr(0x200d) + r'\s*</p>')  # Webflow's empty spacer paragraph


def clean(s):
    s = WEBFLOW_ZWJ_PARA.sub('', s)
    s = INVISIBLE.sub('', s)
    s = SPACES.sub(' ', s)
    for k, v in QUOTES.items():
        s = s.replace(k, v)
    return s


def report(field, s):
    issues = []
    text = re.sub(r'<[^>]+>', ' ', s) if '<' in s else s
    for name, rx, src in (('long dash', DASH, text), ('double hyphen', DOUBLE_HYPHEN, text), ('arrow', ARROW, s), ('italics tag', ITALIC, s), ('emoji', EMOJI, text)):
        for m in rx.finditer(src):
            start = max(0, m.start() - 40)
            issues.append('%s: %s in "...%s..."' % (field, name, src[start:m.end() + 40].replace('\n', ' ')))
    return issues


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    path = sys.argv[1]
    data = json.load(open(path, encoding='utf-8'))
    changed, issues = 0, []
    def walk(obj, prefix=''):
        nonlocal changed
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, str):
                    c = clean(v)
                    if c != v:
                        obj[k] = c
                        changed += 1
                    issues.extend(report(prefix + k, obj[k]))
                else:
                    walk(v, prefix + k + '.')
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, prefix + str(i) + '.')
    walk(data)
    json.dump(data, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('Cleaned %d field(s) in place.' % changed)
    if issues:
        print('Fix these by rewriting the sentence:')
        for i in issues:
            print(' - ' + i)
        sys.exit(1)
    print('Nothing left to fix by hand.')


if __name__ == '__main__':
    main()
