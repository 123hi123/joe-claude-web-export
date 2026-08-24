#!/usr/bin/env python3
"""End-to-end tests for the single-file viewer (index.html).

Requires: pip install playwright && playwright install chromium
Run: python3 tests/test_viewer.py
"""
import asyncio
import io
import json
import os
import sys
import tempfile
import zipfile

from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, 'index.html')

MANIFEST = {
    "instructions": "Download each file using the export_url.",
    "created_at": "2026-08-24T08:23:08+00:00",
    "total_files": 5,
    "data_files": [
        {"batch_index": i, "export_url": f"https://claude.ai/export/x/download/{i}",
         "category": c, "part": 0, "filename": f"{c}-000.zip"}
        for i, c in enumerate(["light_metadata", "projects", "memories",
                               "design_chats", "conversations"])
    ],
    "version": "1.0",
}

CONVS = [{
    "uuid": "test-conv-1", "name": "測試對話", "summary": "",
    "created_at": "2026-08-01T00:00:00+00:00",
    "updated_at": "2026-08-02T00:00:00+00:00",
    "account": {"uuid": "u1"},
    "chat_messages": [
        {"uuid": "m1", "sender": "human",
         "created_at": "2026-08-01T00:00:00+00:00",
         "updated_at": "2026-08-01T00:00:00+00:00", "text": "hello",
         "content": [{"type": "text", "text": "hello"}],
         "files": [], "attachments": [], "parent_message_uuid": None},
        {"uuid": "m2", "sender": "assistant",
         "created_at": "2026-08-01T00:00:01+00:00",
         "updated_at": "2026-08-01T00:00:01+00:00", "text": "",
         "content": [{"type": "text", "text": "hi there"}],
         "files": [], "attachments": [], "parent_message_uuid": None},
    ],
}]


async def main():
    tmp = tempfile.mkdtemp(prefix='cv-test-')
    manifest_path = os.path.join(tmp, 'manifest-test.json')
    convs_path = os.path.join(tmp, 'conversations.json')
    zip_path = os.path.join(tmp, 'conversations-000.zip')
    with open(manifest_path, 'w') as f:
        json.dump(MANIFEST, f)
    with open(convs_path, 'w') as f:
        json.dump(CONVS, f)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('conversations-000.json', json.dumps(CONVS))
    with open(zip_path, 'wb') as f:
        f.write(buf.getvalue())

    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()

        async def new_page():
            page = await browser.new_page()
            errs = []
            page.on('pageerror', lambda e: errs.append(str(e)))
            await page.goto('file://' + HTML)
            return page, errs

        # T1: manifest-only import shows guidance modal with 5 links
        page, errs = await new_page()
        await page.set_input_files('#file-input', manifest_path)
        await page.wait_for_selector('#modal-overlay.show', timeout=5000)
        title = (await page.text_content('#modal-title')).strip()
        links = await page.locator('#modal-sub a').count()
        main_shown = await page.is_visible('#main-screen')
        if '清单' not in title or links != 5 or main_shown or errs:
            failures.append(f'T1 manifest modal: title={title} links={links} '
                            f'main={main_shown} errs={errs}')
        await page.close()

        # T2: plain conversations.json import works
        page, errs = await new_page()
        await page.set_input_files('#file-input', convs_path)
        await page.wait_for_selector('#main-screen', state='visible',
                                     timeout=5000)
        sub = (await page.text_content('#sh-sub')).strip()
        if '1条对话' not in sub or errs:
            failures.append(f'T2 conversations.json: sub={sub} errs={errs}')
        await page.close()

        # T3: zip with part-suffixed json inside works
        page, errs = await new_page()
        await page.set_input_files('#file-input', zip_path)
        await page.wait_for_selector('#main-screen', state='visible',
                                     timeout=5000)
        sub = (await page.text_content('#sh-sub')).strip()
        if '1条对话' not in sub or errs:
            failures.append(f'T3 part zip: sub={sub} errs={errs}')
        await page.close()

        # T4: manifest + data together -> data wins, no manifest modal
        page, errs = await new_page()
        await page.set_input_files('#file-input', [manifest_path, convs_path])
        await page.wait_for_selector('#main-screen', state='visible',
                                     timeout=5000)
        title = (await page.text_content('#modal-title')).strip()
        if '清单' in title or errs:
            failures.append(f'T4 mixed import: title={title} errs={errs}')
        await page.close()

        # T5: demo data + dark mode + detail view, zero JS errors
        page, errs = await new_page()
        await page.click('#demo-btn')
        await page.wait_for_selector('#main-screen', state='visible',
                                     timeout=5000)
        await page.click('#sb-scroll .s-card >> nth=0')
        await page.wait_for_timeout(400)
        await page.click('#dark-btn')
        await page.wait_for_timeout(300)
        dark = await page.get_attribute('html', 'data-theme')
        if dark != 'dark' or errs:
            failures.append(f'T5 demo/dark/detail: theme={dark} errs={errs}')
        await page.close()

        # T6: mobile viewport is usable (drop zone visible, no overflow crash)
        page = await browser.new_page(viewport={'width': 390, 'height': 844})
        errs6 = []
        page.on('pageerror', lambda e: errs6.append(str(e)))
        await page.goto('file://' + HTML)
        drop_ok = await page.is_visible('#drop-zone')
        await page.click('#demo-btn')
        await page.wait_for_selector('#main-screen', state='visible',
                                     timeout=5000)
        if not drop_ok or errs6:
            failures.append(f'T6 mobile: drop={drop_ok} errs={errs6}')
        await page.close()

        await browser.close()

    if failures:
        print('FAILURES:')
        for f in failures:
            print(' -', f)
        sys.exit(1)
    print('ALL 6 TESTS PASSED')


if __name__ == '__main__':
    asyncio.run(main())
