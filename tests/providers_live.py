"""Optional live diagnostics, no API key or capture of third-party payloads."""
import http.server
from functools import partial
import threading
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), partial(http.server.SimpleHTTPRequestHandler, directory="_site_direct"))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='domcontentloaded')
    page.wait_for_function("!document.querySelector('#refresh').disabled")
    page.click('nav [data-tab="Crypto"]')
    page.wait_for_function("!fngPromise", timeout=35000)
    for name, expression in [('CFTC paired ranks', 'series.cotGap'), ('Alternative.me', 'fngRows')]:
        count = page.evaluate(f'{expression}?.length || 0')
        level = 'notice' if count else 'warning'
        print(f'::{level}::{name} - {count} observations in Chromium')
    page.click('nav [data-section="Global Macro"]')
    page.click('#subnav [data-tab="Markets"]')
    try:
        page.wait_for_selector('#provider iframe', timeout=15000)
        print('::notice::TradingView iframe mounted. No quote validation.')
    except Exception:
        print('::warning::TradingView iframe unavailable')
    # Only check widget mounting. Do not copy or parse provider quotes.
    for tab, selector in [('Volatility', '[data-widget=risk] iframe'),
                          ('Rotation', '#rotation-chart iframe'),
                          ('Credit', '#provider iframe')]:
        section = 'Global Macro' if tab=='Credit' else 'Equities'
        page.click(f'nav [data-section="{section}"]')
        page.click(f'#subnav [data-tab="{tab}"]')
        try:
            page.wait_for_selector(selector, timeout=15000)
            print(f'::notice::{tab} iframe mounted, quotes unverified')
        except Exception:
            print(f'::warning::{tab} iframe not available')
    browser.close()
server.shutdown()
