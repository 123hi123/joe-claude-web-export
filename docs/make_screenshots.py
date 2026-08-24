#!/usr/bin/env python3
"""Generate README screenshots from index.html using the built-in demo data.

Run: python3 docs/make_screenshots.py
Outputs to docs/screenshots/.
"""
import asyncio
import json
import os
import tempfile

from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, 'index.html')
OUT = os.path.join(ROOT, 'docs', 'screenshots')

MANIFEST = {
    "data_files": [
        {"batch_index": i,
         "export_url": f"https://claude.ai/export/demo/download/{i}",
         "category": c, "part": 0, "filename": f"{c}-000.zip"}
        for i, c in enumerate(["light_metadata", "projects", "memories",
                               "design_chats", "conversations"])
    ],
    "version": "1.0", "total_files": 5,
}


async def main():
    os.makedirs(OUT, exist_ok=True)
    mp = os.path.join(tempfile.mkdtemp(), 'manifest-demo.json')
    with open(mp, 'w') as f:
        json.dump(MANIFEST, f)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1440, 'height': 900})
        await page.goto('file://' + HTML)

        await page.screenshot(path=f'{OUT}/01-upload-light.png')

        await page.set_input_files('#file-input', mp)
        await page.wait_for_selector('#modal-overlay.show')
        await page.wait_for_timeout(600)  # let the modal entrance animation finish
        await page.screenshot(path=f'{OUT}/02-manifest-guide.png')
        await page.click('#modal-btns .modal-btn:not(.primary)')
        await page.wait_for_timeout(300)

        await page.click('#demo-btn')
        await page.wait_for_selector('#main-screen', state='visible')
        # dismiss the save-to-local prompt if it appears
        try:
            await page.wait_for_selector('#modal-overlay.show', timeout=2000)
            await page.click('#modal-btns .modal-btn:not(.primary)')
        except Exception:
            pass
        await page.wait_for_timeout(300)
        await page.screenshot(path=f'{OUT}/03-list-light.png')

        await page.click('#sb-scroll .s-card >> nth=0')
        await page.wait_for_timeout(500)
        await page.screenshot(path=f'{OUT}/04-detail-light.png')

        await page.click('#dark-btn')
        await page.wait_for_timeout(400)
        await page.screenshot(path=f'{OUT}/05-detail-dark.png')

        await browser.close()
    print('screenshots written to', OUT)


if __name__ == '__main__':
    asyncio.run(main())
