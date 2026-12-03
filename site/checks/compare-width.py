#!/usr/bin/env python3
# Counts compare-slider panes squeezed below a readable width, on phone and desktop, at both slider ends.
import sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3123/"
MIN = 260
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w, h in [(375, 812), (768, 1024), (1366, 900)]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(URL, wait_until="networkidle")
        for v in ["0", "100"]:
            pg.eval_on_selector(".cmp-range input[type=range]", "(e,v)=>{const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;s.call(e,v);e.dispatchEvent(new Event('input',{bubbles:true}))}", v)
            pg.wait_for_timeout(100)
            for sel in [".cmp-before", ".cmp-after"]:
                box = pg.eval_on_selector(sel, "e=>{const r=e.getBoundingClientRect(),c=e.computedStyleMap().get('clip-path').toString();return {w:r.width,clip:c}}")
                if box["clip"] == "none" and box["w"] < MIN:
                    bad += 1
                    print(f"squeezed {sel} {box['w']:.0f}px at {w}px slider {v}")
    b.close()
print(f"narrow: {bad}")
