"""Render the rebuilt page with locally installed Playwright and Chromium."""

import json
import os
from pathlib import Path
import sys


def render(manifest):
    job, = json.loads(manifest.read_text(encoding='utf-8'))
    width, height, scale = job['width'], job['height'], job['scale']
    html, png = Path(job['html']), Path(job['png'])
    browser_temp = manifest.parent.parent / 'browser-temp'
    browser_temp.mkdir()
    for var in ('TMPDIR', 'TEMP', 'TMP'):
        os.environ[var] = str(browser_temp.resolve())
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={'width': width, 'height': height or 900}, device_scale_factor=scale)
        page.goto(html.resolve().as_uri(), wait_until='load')
        page.evaluate('document.fonts.ready')
        size = page.evaluate('''() => ({
            width: document.documentElement.scrollWidth,
            height: Math.ceil(document.body.getBoundingClientRect().height)
        })''')
        if size['width'] > width:
            raise ValueError('page overflows the requested width')
        page.set_viewport_size({'width': width, 'height': height or size['height']})
        page.screenshot(path=png, full_page=True)
        browser.close()
    print(f'PNG written to {png}')


if __name__ == '__main__':
    render(Path(sys.argv[1]))
