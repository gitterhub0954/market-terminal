"""Optional live diagnostics, no API key or capture of third-party payloads."""
import http.server
import threading
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='domcontentloaded')
    page.wait_for_function("!document.querySelector('#refresh').disabled")
    page.wait_for_function("!cotPromise && !fngPromise", timeout=35000)
    for name, expression in [('CFTC', 'cotRows'), ('Alternative.me', 'fngRows')]:
        count = page.evaluate(f'{expression}?.length || 0')
        level = 'notice' if count else 'warning'
        print(f'::{level}::{name} - {count} observations in Chromium')
    page.click('nav [data-tab="Markets"]')
    try:
        page.wait_for_selector('#provider iframe', timeout=15000)
        print('::notice::TradingView iframe mounted. No quote validation.')
    except Exception:
        print('::warning::TradingView iframe unavailable')
    browser.close()
server.shutdown()
