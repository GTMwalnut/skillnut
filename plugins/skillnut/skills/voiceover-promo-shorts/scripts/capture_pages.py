"""Screenshot real web pages for the Short, and measure the boxes of elements to highlight.

Usage:
    python capture_pages.py job.json

job.json:
{
  "out": "video/public/shots",
  "viewport": {"width": 900, "height": 1600},   # CSS px; 900 wide reads well in a 980 px panel
  "scale": 3,                                   # device pixel ratio; 3 keeps text sharp when zoomed
  "dark": true,                                 # prefers-color-scheme: dark (GitHub and many docs follow it)
  "pages": [
    {"name": "repo_top", "url": "https://github.com/acme-labs/playbooks"},
    {"name": "skill_page", "url": "https://github.com/acme-labs/playbooks/blob/main/x/SKILL.md",
     "find": ["^cold-email-audit$", "^\\d+ lines \\("]},
    {"name": "tree", "url": "https://github.com/acme-labs/playbooks/tree/main/x", "fullPage": true}
  ]
}

Writes <out>/<name>.png per page and <out>/boxes.json:
  {"skill_page": {"^\\d+ lines \\(": {"x":..., "y":..., "w":..., "h":..., "text": "829 lines (640 loc) ..."}}}
Boxes are in page CSS pixels (y includes scroll), which is exactly what the template's
highlights and pan windows use with cssW = viewport width.

"find" patterns are regexes matched against the trimmed text of leaf elements (no child
elements); the first visible match wins. GitHub sometimes serves a "bad day" error page under
load; every page is retried until it loads clean.
"""
import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ERROR_MARKERS = ["bad day", "Whoa there", "Too Many Requests", "Something went wrong"]

FIND_JS = """(patterns) => {
  const leaves = [...document.querySelectorAll('body *')].filter(e => e.children.length === 0);
  const out = {};
  for (const p of patterns) {
    const re = new RegExp(p);
    const el = leaves.find(e => {
      const r = e.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && re.test((e.textContent || '').trim());
    });
    if (el) {
      const r = el.getBoundingClientRect();
      out[p] = {x: r.left, y: r.top + scrollY, w: r.width, h: r.height, text: el.textContent.trim().slice(0, 120)};
    } else {
      out[p] = null;
    }
  }
  return out;
}"""


async def main(job_path):
    job = json.loads(Path(job_path).read_text(encoding="utf-8"))
    out = Path(job["out"])
    out.mkdir(parents=True, exist_ok=True)
    vp = job.get("viewport", {"width": 900, "height": 1600})
    boxes = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport=vp, device_scale_factor=job.get("scale", 3),
                                        color_scheme="dark" if job.get("dark", True) else "light", locale="en-US")
        page = await ctx.new_page()
        for pg in job["pages"]:
            clean = False
            for attempt in range(5):
                await page.goto(pg["url"], wait_until="networkidle")
                await page.wait_for_timeout(pg.get("wait", 1800))
                html = await page.content()
                if not any(m in html for m in ERROR_MARKERS):
                    clean = True
                    break
                await page.wait_for_timeout(5000 * (attempt + 1))
            if not clean:
                print(f"!! {pg['name']}: still an error page after retries, screenshot NOT saved")
                continue
            if pg.get("find"):
                boxes[pg["name"]] = await page.evaluate(FIND_JS, pg["find"])
            await page.screenshot(path=str(out / f"{pg['name']}.png"), full_page=pg.get("fullPage", False))
            found = boxes.get(pg["name"], {})
            missing = [k for k, v in found.items() if v is None]
            print(f"ok {pg['name']}" + (f" | boxes {len(found) - len(missing)}/{len(found)}" if found else "")
                  + (f" | NOT FOUND: {missing}" if missing else ""))
        await browser.close()
    prev = {}
    bp = out / "boxes.json"
    if bp.exists():
        prev = json.loads(bp.read_text(encoding="utf-8"))
    prev.update(boxes)
    bp.write_text(json.dumps(prev, indent=1), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
