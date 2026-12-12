"""Run from repository root. No network except an optional, pre-built snapshot."""
import json
import os
import shutil
import sys
import threading
from datetime import date, timedelta
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from math import sin
from pathlib import Path
from playwright.sync_api import sync_playwright

SIZES = [(390, 844), (820, 1180), (1180, 820), (1440, 900)]
TABS = ['Overview', 'Markets', 'Macro', 'Credit', 'Liquidity', 'Internals', 'Rotation', 'Crypto', 'Research']
LIVE = '--built' in sys.argv
ROOT = '_site' if LIVE else '.'
OUTPUT = Path('test-results')
OUTPUT.mkdir(exist_ok=True)


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def ago(i):
    return str(date.today() - timedelta(days=i))


def feed():
    daily = [dict(date=ago(i), value=4.1 + sin(i/21)*.16+sin(i/7)*.07+sin(i*1.7)*.03)
             for i in reversed(range(750))]
    weekly = [dict(date=ago(7*i), value=5.9 + sin(i/20)*.4+sin(i/3)*.06) for i in reversed(range(280))]
    def positions(scale, offset=0):
        return [dict(date=r['date'],value=offset + scale * (i % 5)) for i,r in enumerate(weekly)]
    return dict(series=dict(us10=daily, real=daily, liq=weekly, nfcicredit=weekly,
                            curve=daily, fed=daily, brent=daily, btc=daily, nfci=weekly,
                            pce=daily[::30], claims=weekly, usd=daily, be5=daily,
                            profits=weekly[::13], ratevol=daily, cotGap=weekly, cotManagers=weekly,
                            cotSmall=weekly, vixFunds=weekly, tech=weekly, btcManagers=weekly,
                            posAbove40=positions(25), posAbove10=positions(-25,100),
                            posNet=positions(2,-4), posExtremes=positions(-1,2),
                            cpRisk=daily, rateBasket=daily, cpaa=daily, cpa2=daily, us5=daily),
                errors=[], updated=ago(0))


def cot():
    return [dict(report_date_as_yyyy_mm_dd=ago(i*7), open_interest_all=1000,
                 asset_mgr_positions_long=500+i, asset_mgr_positions_short=220,
                 nonrept_positions_long_all=180, nonrept_positions_short_all=300+i,
                 lev_money_positions_long=100, lev_money_positions_short=80+i)
            for i in range(530)]


def check_model(page):
    # Check display units independently of the values in the mocked feed.
    expected = {
        ("Tag", "%"): "DFF DGS2 DGS5 DCPN30 RIFSPPNA2P2D30NB DGS10 DGS30 DFII10 T5YIE T10YIE",
        ("Tag", "PP"): "T10Y2Y",
        ("Tag", "USD"): "DEXUSEU",
        ("Tag", "USD/bbl"): "DCOILBRENTEU",
        ("Tag", "Mrd. USD"): "RRPONTSYD",
        ("Tag", "Index"): "DTWEXBGS",
        ("Woche", "Index"): "NFCI NFCICREDIT",
        ("Woche", "Anträge"): "ICSA",
        ("Woche", "Bio. USD"): "WALCL",
        ("Woche", "Mrd. USD"): "WTREGEN",
        ("Monat", "%"): "PCEPILFE UNRATE",
        ("Monat", "PP"): "SAHMREALTIME",
        ("Quartal", "%"): "CP",
    }
    displayed = page.evaluate("""spec.filter(s=>s[7] && s[0]!=='ratevol')
        .map(s=>[s[7],frequency(s[0]),s[3]])""")
    assert sorted(displayed) == sorted([sid, freq, unit] for (freq, unit), ids in expected.items()
                                       for sid in ids.split())
    assert page.evaluate("find('ratevol')[3] === 'BP' && find('ratevol')[7] === 'DGS10'")
    assert page.evaluate('''() => {
        const a=[{date:"2025-01-07",value:1},{date:"2025-01-28",value:2}];
        const host=document.createElement("div");
        host.innerHTML=plot(a,false,"tech");
        return changeAt(a,"tech",0)===null && !host.querySelector("polyline")
    }''')
    assert page.evaluate('regimeDims.map(d=>d[2])') == [25, 20, 20, 15, 10, 10]
    assert page.evaluate('percentile(Array(32).fill({date:"2025-01-01",value:1})).p') == 50
    assert page.evaluate('percentile(Array(30).fill({date:"2025-01-01",value:1}))') is None
    assert page.evaluate('''() => {
        const d="2024-01-01";
        return normalize({series:{real:[{date:d,value:0},{date:d,value:5},{date:"2023-02-29",value:7},
          {date:"2099-01-01",value:3},{date:d,value:null},{date:d,value:Infinity}]}}).real
    }''') == [dict(date='2024-01-01', value=5)]
    assert page.evaluate('parseFng({data:[{value:null,timestamp:1},{value:110,timestamp:1}]}).length') == 0
    assert page.evaluate('parseCot([{open_interest_all:0}]).length') == 0
    assert page.evaluate('changes([{date:"2024-01-01",value:4},{date:"2024-04-01",value:7}],91)[0].value') == 3
    assert page.evaluate('deltaText(0.5,"%")').endswith(' PP')
    if not LIVE:
        model = page.evaluate('regimeModel()')
        assert model['coverage'] == 60
        assert abs(model['partial'] - sum(model['out'][k]['value']*w for k, w in
                   [('credit',25),('liquidity',20),('rates',15)])/60) < 1e-8
        assert page.evaluate('''() => {const save=series;series={real:save.real.slice(0,-20)};
           const m=regimeModel();series=save;return [m.coverage,m.partial]}''') == [0, None]
    else:
        assert page.evaluate('spec.every(s=>values(s).length>=30)')
        assert page.evaluate("!stale('real',series.real.at(-1)) && !stale('liq',series.liq.at(-1))")


def test(browser, engine, w, h, url):
    page = browser.new_page(viewport=dict(width=w,height=h), has_touch=w<1300)
    page.set_default_timeout(6000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    mode = ['ok']
    def route(r):
        u = r.request.url
        if u.endswith('/data.json') and (not LIVE or mode[0] != 'ok'):
            if mode[0] == 'broken':
                return r.fulfill(body='invalid', content_type='application/json')
            if mode[0] == 'missing':
                return r.fulfill(status=503)
            return r.fulfill(json=feed())
        if u.startswith(url):
            return r.continue_()
        if 'alternative.me' in u:
            return r.fulfill(json={'data':[dict(timestamp=1700000000+i*86400,value=str(i%100))
                                          for i in range(400)]} if mode[0]=='ok' else {})
        if 'cftc.gov' in u:
            return r.fulfill(json=cot() if mode[0]=='ok' else [])
        return r.abort()
    page.route('**/*', route)
    page.goto(url)
    page.wait_for_selector('#status:text("Reihen")')
    check_model(page)
    def shot(name):
        prefix = 'build' if LIVE else 'simulation'
        if not LIVE:
            page.evaluate("document.querySelector('#status').textContent='TESTDATEN · Simulation · Keine Marktdaten'")
        page.screenshot(path=OUTPUT/f'{prefix}-{engine}-{w}-{name}.png')
    def fits():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (w, tab)
    for tab in TABS:
        page.click(f'nav [data-tab="{tab}"]')
        assert page.inner_text('nav .active') == tab
        fits()
        if tab in ('Internals','Credit'):
            shot(tab.lower())
        for key in {'Internals':['cotGap','posAbove40'], 'Rotation':['tech'],
                    'Credit':['cpRisk','rateBasket'], 'Crypto':['btcManagers']}.get(tab, []):
            page.click(f'[data-id="{key}"]')
            page.click('dialog [data-range="5Y"]')
            assert page.is_visible('dialog .chart')
            assert page.is_visible('dialog .pct')
            assert ('FRED' if tab=='Credit' else 'CFTC') in page.inner_text('dialog details')
            assert page.evaluate('document.querySelector("dialog").scrollWidth<=document.querySelector("dialog").clientWidth+1')
            page.click('dialog form button')
        if tab == 'Overview':
            shot('overview')
            page.click('[data-id=us10]')
            for label in ('1M','3M','1Y','5Y','Max'):
                page.click(f'dialog [data-range="{label}"]')
                assert page.inner_text('dialog .active') == label
            old = page.inner_text('dialog output')
            page.locator('dialog input').press('Home')
            assert page.inner_text('dialog output') != old
            page.locator('dialog svg').click(position={'x':120,'y':55})
            assert int(page.input_value('dialog input')) > 0
            assert page.evaluate('document.querySelector("dialog").scrollWidth<=document.querySelector("dialog").clientWidth+1')
            page.evaluate('document.querySelector("dialog").scrollTop=0')
            shot('detail')
            page.click('dialog form button')
        if tab in ('Markets','Credit','Internals'):
            for i in range(page.locator('[data-provider]').count()):
                page.click(f'[data-provider="{i}"]')
                page.wait_for_selector('#provider .warn')
                fits()
        if tab == 'Internals':
            page.click('[data-id=profits]')
            description = page.inner_text('dialog details')
            assert 'ohne Anpassungen für Vorratsbewertung (IVA) und Kapitalverzehr (CCAdj)' in description
            assert 'Vorjahresquartal' in description
            assert page.locator('dialog details a').get_attribute('href').endswith('/series/CP')
            assert '%' in page.inner_text('dialog output')
            assert 'PP' in page.inner_text('dialog .deltas')
            page.click('dialog form button')
            page.wait_for_selector('#cot-chart svg')
            for yr in [1,3,5]:
                page.click(f'[data-cot-years="{yr}"]')
            page.click('[data-cot-mode="raw"]')
            assert 'Netto-Position' in page.inner_text('#cot-chart')
            page.click('[data-cot-mode="rank"]')
            assert page.evaluate('cotRows.at(-1).a') == 28
            assert 'P0' in page.inner_text('#cot-chart')
        if tab == 'Rotation':
            assert page.locator('[data-rotation]').count() >= 7
            for i in range(page.locator('[data-rotation]').count()):
                page.click(f'[data-rotation="{i}"]')
                assert page.inner_text('#rotation-chart h2') == page.inner_text('[data-rotation].active')
                fits()
        if tab == 'Crypto':
            for days in [30,90,365,1826]:
                page.click(f'[data-fng-days="{days}"]')
                assert page.is_visible('#fng-chart svg')
            if LIVE:
                page.evaluate('window.scrollTo(0,0)')
                shot('bitcoin')
        if tab == 'Research':
            assert 'Gesamtscore: —' in page.inner_text('#content')
            assert 'Forecast Tracker' in page.inner_text('#content')
    mode[0]='broken'
    page.click('#refresh')
    page.wait_for_selector('#status:text("zuvor")')
    mode[0]='missing'
    page.reload()
    page.wait_for_selector('#status:text("Keine Demo-Daten")')
    page.wait_for_selector('[data-fng-retry]')
    page.wait_for_selector('[data-cot-retry]')
    mode[0]='ok'
    page.click('[data-cot-retry]')
    page.click('[data-fng-retry]')
    page.wait_for_selector('#cot-chart svg')
    page.wait_for_selector('#fng-chart svg')
    page.goto(url+'local.html')
    requests = []
    page.on('request',lambda r:requests.append(r.url))
    def select_csv(contents):
        page.set_input_files('#files', [
            dict(name=f'file{i}.csv',mimeType='text/csv',buffer=text.encode())
            for i,text in enumerate(contents)])
    select_csv([
        'DATE,VIXCLS,VIX3M,PUTS,CALLS,BULL,BEAR,BAMLH0A3HYC,ADV,DEC,HIGHS,LOWS,HYG,LQD,BTC_ETF_FLOW\n'
        '2025-01-03,18,21,30,20,45,20,7.5,340,180,25,30,80,100,-3.5\n'
        '2025-01-02,19,20,20,0,40,30,7.3,100,200,12,10,78,100,10',
        'observation_date,BAMLH0A2HYB\n2025-01-03,4.25\n2025-01-01,3.8'])
    page.wait_for_selector('[data-id=sumFlow]')
    fits()
    assert page.evaluate('Object.fromEntries(Object.entries(series).map(([k,a])=>[k,a.at(-1).value]))') == {
        'vix':18,'vix3m':21,'vixSlope':3,'pc':1.5,'aaii':25,'ccc':325,'ad':60,
        'highlow':-5,'hylqd':.8,'flow':-3.5,'sumFlow':6.5}
    assert page.evaluate("""() => {
        const d = parseFiles(["DATE,BAMLH0A0HYM2,BAMLC0A0CM,NAAIM,SMART,DUMB,CNN,S5FI,S5TH,RSP,SPY,MOVE\\n2025-01-03,3.55,0.75,-5,57,33,45,20,60,130,520,105"]).result
        return Math.abs(d.hy[0].value-355)<1e-8 && d.ig[0].value===75 &&
            d.naaim[0].value===-5 && d.equal[0].value===0.25 && d.above50[0].value===20 &&
            d.above200[0].value===60 && d.smart[0].value===57 && d.dumb[0].value===33 &&
            d.cnn[0].value===45 && d.move[0].value===105
    }""")
    assert page.evaluate('series.ccc.length===1 && series.pc.length===1')
    page.click('[data-id=sumFlow]')
    assert 'Mio. USD' in page.inner_text('dialog output')
    page.click('dialog form button')
    select_csv(['DATE,BTC_ETF_FLOW\n2025-01-01,1\n2025-01-02,\n2025-01-03,2'])
    page.wait_for_selector('#status:text("Unvollständig")')
    assert not page.locator('[data-id=sumFlow]').count()
    select_csv(['DATE,BTC_ETF_FLOW\n2025-01-01,1\n2025-01-01,2'])
    page.wait_for_selector('#status:text("fehlgeschlagen")')
    page.click('#clear')
    assert page.evaluate('Object.keys(series).length') == 0
    assert not requests, requests
    assert not errors, errors
    page.close()
    print(engine,w,h,'OK',flush=True)


if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=ROOT))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        for engine in os.getenv('BROWSERS','chromium').split(','):
            opts = {}
            if engine=='chromium' and not os.getenv('CI') and shutil.which('chromium'):
                opts['executable_path']=shutil.which('chromium')
            browser = getattr(pw,engine).launch(**opts)
            for size in SIZES:
                try:
                    test(browser,engine,*size,f'http://127.0.0.1:{server.server_port}/')
                except Exception as exc:
                    import traceback
                    trace = [f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename == __file__]
                    print(f'::error::{engine} {size} {type(exc).__name__} at tests/browser.py {trace}')
                    raise
            browser.close()
    server.shutdown()
