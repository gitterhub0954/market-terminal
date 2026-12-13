"""Offline fixtures by default. --built tests the build and blocks all external calls."""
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
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

SIZES = [(390, 844), (820, 1180), (1180, 820), (1440, 900)]
NAV = {
    'Overview': ['Overview'],
    'Calendar': ['Calendar'],
    'Global Macro': ['Macro', 'Liquidity', 'Credit', 'Markets'],
    'Equities': ['Internals', 'Indices', 'Volatility', 'Fundamentals', 'Rotation'],
    'Crypto': ['Crypto'],
    'Strategy': ['Strategy'], 'Theses': ['Theses'],
    'Research': ['Research', 'Data Quality'],
}
LIVE = '--built' in sys.argv
ROOT = '_site_direct' if LIVE else '.'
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
    # UI fixture only. The --built run consumes real rank_history output.
    pairs, scores = [], []
    for i, row in enumerate(weekly):
        a = 48 + 28*sin(i/4) + 10*sin(i*1.6)
        b = 53 + 30*sin(i/6+1) + 12*sin(i*1.1)
        pairs.append(dict(date=row['date'], managers=a, small=b, funds=52+40*sin(i/5), value=a-b))
        v = 50 + 45*sin(i/9)
        parts = [.8*(a-50), .8*(50-b), .2*(100-2*v)]
        scores.append(dict(date=row['date'], managers=a, small=b, vix=v, parts=parts, value=sum(parts)))
    def positions(scale, offset=0):
        return [dict(date=r['date'],value=offset + scale * (i % 5)) for i,r in enumerate(weekly)]
    from build import permissions
    from analytics import pair
    fear=[pair(date.fromisoformat(r['date']),[30+i%60,75-i%40],[4,2]) for i,r in enumerate(weekly)]
    data=dict(**permissions(),series=dict(fear=fear,adjusted=weekly[::13],adjustedGrowth=weekly[::13],us10=daily, real=daily,
                            curve=daily, fed=daily, btc=daily,
                            pce=daily[::30], be5=daily,
                            ratevol=daily, cotGap=pairs, positioning=scores, cotManagers=weekly,
                            cotSmall=weekly, vixFunds=weekly, tech=weekly, btcManagers=weekly,
                            posAbove40=positions(25), posAbove10=positions(-25,100),
                            posNet=positions(2,-4), posExtremes=positions(-1,2),
                            rateBasket=daily, us5=daily),
                errors=[],updated=ago(0))
    import sources
    data['series']['ratio'] = [dict(date=r['date'],value=2) for r in daily]
    data['series']['realized'] = [dict(date=r['date'],value=r['value']/2) for r in daily]
    data['attempts']={job:dict(ids=ids,attempt=ago(0),success=ago(0),error=None) for job,ids in sources.JOBS.items()}
    data['series'].update(us2=daily,us30=daily,real5=daily)
    data['series'].update(claims=weekly,continued=weekly,claims4=weekly,continued4=weekly,tga=daily,tga4=daily,rrp=daily,fdStress=fear[::13],**{k:weekly[::13] for k in sources.JOBS['qbp']+['fdFail','fdGrowth']})
    from economy import lag
    quarter = lag(date.today(), (date.today().month - 1) % 3)
    quarters = weekly[::13]
    data['series']['profits'] = [
        dict(date=str(lag(quarter, 3*(len(quarters)-i))), value=r['value'])
        for i,r in enumerate(quarters)]
    import build
    months = [dict(date=str(lag(date.today(),i)), value=40 + sin(i/6), issue=str(lag(date.today(),i))[:7])
              for i in reversed(range(1,74))]
    for job, (_, ids) in sources.TABLES.items():
        data['series'].update({k: months for k in ids})
    data['series']['pceAll']=[dict(date=m["date"],value=100) for m in months]
    data['series'].update({k:daily for k in sources.JOBS['sofr']})
    for key in sources.MACRO:
        data['series'][key]=build.calculate(key,data['series'])
    data['series']={k:v for k,v in data['series'].items() if sources.permitted(k)}
    data['origins']={k:sources.ORIGINS[k] for k in data['series']}
    # Synthetic fixtures only. The production build never imports browser tests.
    data['calendar']={
        'ecbDates':dict(state='ok',events=[['ecb',ago(-7)+'T12:15Z']]),
        'beaDates':dict(state='ok',events=[['gdp',ago(-3)+'T12:30Z']]),
        'nyDates':dict(state='partial',events=[['claims',ago(-1)+'T12:30Z'],['jobs',ago(-5)+'T12:30Z']]),
        'euDates':dict(state='ok',events=[['hicp',ago(-2)]])
    }
    return data


def fake_fundamentals():
    from fundamentals import BASKETS
    market=[dict(date=f'{y}-01-05',trailing=30+y%9,forward=20+y%6) for y in range(2012,2026)]
    sectors=[dict(name=k,forward=22+i,trailing=26+i,margin=10-i,growth=7+i,percentile=i*10,
                 peg=None if not i else 2,industries=[],sample=8) for i,k in enumerate(BASKETS)]
    survey=[dict(date=f'{y}-{m:02}-15',survey=f'{y} Q{q}',target=y,current=400+y%3+q,following=450+q,
                 growth=3,change3=q-2,change12=q-3,up=q,down=6-q,count=6,breadth=(q-3)*100/3,
                 quarters=[400+i for i in range(6)]) for y in range(2020,2026) for q,m in enumerate([2,5,8,11],1)]
    editions=[dict(date=f'2024-{i:02}-01',validFrom='2025-01-01',validTo='2025-12-31',value=400+i)
              for i in (1,4,7,10)]
    return dict(market=market,sectors=sectors,survey=survey,editions=editions,
                erp=[dict(date=r['date'][:8]+'01',erp=3.5) for r in survey])


def mock_shiller():
    return 'Date,SP500,Earnings,Consumer Price Index,Long Interest Rate,PE10\n'+'\n'.join(
        f'{y}-{m:02}-01,{500+y%10+m},{12+m/4},{200+y%5},4.3,25' for y in range(1990,2026) for m in range(1,13))


def check_fundamentals(page, engine, w, shot):
    root=page.locator('#fundamentals')
    root.locator('#valuation-monitor svg').wait_for(timeout=20000)
    assert root.locator('.fund-monitor svg').count()==4
    assert root.locator('tbody tr').count()==11
    assert page.evaluate('''() => {
      const bad=[0,-1,null,NaN];
      return bad.every(v=>multiple(100,v)===null&&earningsYield(v)===null)
        && multiple(150,10)===15 && earningsYield(25)===4 && spread(4,3.2).toFixed(1)==="0.8"
        && marketHistory([{date:"2025-01-05",forward:20}],
            [{date:"2024-12-01",rate:3},{date:"2025-01-01",rate:5}])[0].forwardSpread===2
        && growth(75,0)===null && spread(2,null)===null && fundAge({date:"2000-01-01"},90)
        && valuationStats(4,[2,4,4,6],4).percentile===50 && !valuationStats(4,[2,6]).median
        && sameTarget([{target:2024,following:40},{target:2025,current:45}],2025)[0].forecast===40
        && asOf([{date:"2020-01-01",validFrom:"2020-05-01",validTo:"2020-12-31"}],"2020-04-30").length===0;
    }''')
    assert page.evaluate(r'''() => {
      const lines="Date,SP500,Earnings,Consumer Price Index,Long Interest Rate,PE10\n"+
        "2023-01-01,200,10,110,4,23\n2023-02-01,400,,111,3,22\n2023-03-01,500,40,112,3,24";
      const r=shillerHistory(lines,"2023-03-17");
      return r.length===2 && r[0].pe===20 && r[0].yieldTTM===5 && r[0].ttmSpread===1
        && r[1].pe===null && r[1].yieldTTM===null && r[1].ttmSpread===null;
    }''')
    if LIVE:
        assert page.evaluate('''() => fundamentalSnapshot.survey.length>=60 &&
            fundamentalSnapshot.erp.length>=100 && fundamentalSnapshot.editions.length>80 &&
            fundamentalSnapshot.sectors.length===11 && fundamentalSnapshot.market.length>=7 &&
            shillerRows.length>500 && !!fundamentalSnapshot.profit && !shillerError''')
    page.evaluate('window.scrollTo(0,0)')
    shot('fundamentals')
    if LIVE:
        root.screenshot(path=OUTPUT/f'build-{engine}-{w}-fundamentals-full.png')
        if engine=='chromium' and w==390:
            # Compact release-date check, keeping individual panel responses private.
            audit=page.evaluate("""() => ({
              dates:fundamentalSnapshot.survey.slice(-22).map(r=>[r.date,r.target,r.change3,r.change12]),
              profits:profitPath(fundamentalSnapshot.editions,fundamentalSnapshot.survey.at(-1))
            })""")
            print('::notice::SPF revision and vintage check '+json.dumps(audit),flush=True)
    monitor=root.locator('#valuation-monitor')
    initial=monitor.locator('.fund-stamp').text_content()
    monitor.locator('input').press('Home')
    assert monitor.locator('.fund-stamp').text_content()!=initial
    svg=monitor.locator('svg')
    if w<1300:
        svg.tap(position={'x':145,'y':60})
    else:
        svg.click(position={'x':145,'y':60})
    assert int(monitor.locator('input').input_value())>0
    monitor.locator('[data-period="5"]').click()
    for part,indices in [('valuation',[1,2]),('earnings',[1,2]),('revision',[1,2,3]),('premium',[1,2])]:
        section=root.locator(f'#{part}-monitor')
        for index in indices:
            section.locator('select').select_option(str(index))
            assert section.locator('svg').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            if part=='earnings' and index==2:
                assert section.locator('polyline[stroke-dasharray]').count()
                assert section.locator('polyline:not([stroke-dasharray])').count()
            if LIVE and index==2:
                section.screenshot(path=OUTPUT/f'build-{engine}-{w}-{part}.png')
    for key in ['name','trailing','forward','growth','margin','percentile','peg']:
        target=root.locator(f'[data-sort="{key}"]')
        target.evaluate('b=>b.scrollIntoView({block:"center",inline:"center"})')
        target.click()
        header=target.locator('..')
        assert header.get_attribute('aria-sort')==('ascending' if key=='name' else 'descending')
        if key=='trailing':
            target.click()
            assert header.get_attribute('aria-sort')=='ascending'
            assert page.evaluate("""() => {
                const v=[...document.querySelectorAll('.sector-map tbody tr')].map(r=>
                    parseFloat(r.cells[3].textContent.replace(',','.'))).filter(Number.isFinite);
                return v.length>1 && v.every((x,i)=>i===0||x>=v[i-1])
            }""")
    assert root.locator('tbody td[aria-label]').count()>0 or LIVE
    if not LIVE:
        assert page.evaluate('''() => {
            const rows=shillerRows.slice();
            return rows.every((r,i)=>i>=120 || r.pe_percentile===undefined);
        }''')
        page.route('**/fixture/shiller.csv',lambda r:r.fulfill(status=503))
        page.evaluate('resetValuation();mountFundamentals()')
        root.locator('#fund-retry').wait_for()
        assert not monitor.locator('svg').count()
        assert root.locator('.sector-map tbody tr').count()==11
        page.unroute('**/fixture/shiller.csv')
        root.locator('#fund-retry').click()
        monitor.locator('svg').wait_for()


def check_composite(page, engine, w, h):
    root = page.locator('#positioning')
    assert page.locator('#content > :first-child').get_attribute('id') == 'cot-proxy'
    assert page.locator('#cot-proxy + #positioning').count() == 1
    assert root.locator('.score-plot rect').count() == 5
    assert root.locator('.driver').count() == 3
    assert root.locator('h3').inner_text() == 'Was treibt den Score?'
    assert page.evaluate('''() => [-100,-60.001,-60,-20.001,-20,0,20,20.001,60,60.001,100]
        .map(n=>positioningZones.indexOf(positioningZone(n)))''') == [0,0,1,1,2,2,2,3,3,4,4]
    assert page.evaluate('''() => series.positioning.every(r=>
        validComposite(r) && Math.abs(r.value-(.8*(r.managers-r.small)+.2*(100-2*r.vix)))<1e-9 &&
        roundedParts(r).reduce((sum,x)=>sum+Math.round(x*10),0)===Math.round(Number(points(r.value).replace(',','.'))*10))''')
    assert page.evaluate('''() => {
        const a=series.positioning;
        return document.querySelector('.current-score').textContent===points(a.at(-1).value)
          && document.querySelector('.score-now b').textContent===points(a.at(-1).value-a.at(-2).value)
    }''')
    if LIVE:
        root.screenshot(path=OUTPUT/f'build-{engine}-{w}-composite.png')
    slider = root.locator('input')
    lengths = []
    for year in (1,3,5):
        root.locator(f'[data-years="{year}"]').click()
        lengths.append(int(slider.get_attribute('max')))
    assert 0 < lengths[0] < lengths[1] < lengths[2]
    current = root.locator('.current-score').text_content()
    latest = root.locator('time').text_content()
    svg = root.locator('.score-plot svg')
    target = {'x': int(svg.bounding_box()['width']*.45), 'y':50}
    if w < 1300:
        svg.tap(position=target)
    else:
        svg.click(position=target)
    picked = root.locator('time').text_content()
    assert picked != latest and root.locator('.current-score').text_content() == current
    assert .23 < int(slider.input_value())/lengths[-1] < .6
    assert page.evaluate('''() => {
        const root=document.querySelector('#positioning');
        const row=series.positioning.find(r=>r.date===root.querySelector('time').textContent);
        const parts=roundedParts(row);
        return root.querySelector('output b').textContent===points(row.value)
            && root.querySelector('.reading').textContent===explainPositioning(row)
            && root.querySelector('.spread-note').textContent.includes(points(row.managers-row.small))
            && [...root.querySelectorAll('.driver')].every((el,i)=>
               el.querySelector('strong').textContent===points(parts[i]) &&
               el.querySelector('small').textContent===rankLabel('rank',[row.managers,row.small,row.vix][i]));
    }''')
    if w < 1300:
        for x,y in [(h,w),(w,h)]:
            page.set_viewport_size(dict(width=x,height=y))
            page.wait_for_function('''()=> {
                const svg=document.querySelector('.score-plot svg');
                return Math.abs(svg.getBoundingClientRect().width-svg.viewBox.baseVal.width)<1
            }''')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert root.locator('time').text_content() == picked
    slider.press('End')
    assert root.locator('time').text_content() == latest
    if not LIVE:
        page.evaluate('window.beforeTest=series; series={...series,vixFunds:series.vixFunds.slice(0,-1)};mountComposite()')
        assert 'unvollständig' in root.locator('.warn').inner_text()
        assert not root.locator('.current-score').count()
        page.evaluate('series={...beforeTest,positioning:beforeTest.positioning.slice(0,-3)};mountComposite()')
        assert 'veraltet' in root.locator('.warn').inner_text()
        assert not root.locator('.current-score').count()
        page.evaluate('''series={...beforeTest,positioning:beforeTest.positioning.filter((r,i,a)=>i!==a.length-2)};
            mountComposite()''')
        assert root.locator('.score-now b').text_content() == '—'
        assert root.locator('.score-plot path').get_attribute('d').count('M') == 2
        page.evaluate('''series={...beforeTest,positioning:beforeTest.positioning.map(r=>({...r,vix:null}))};
            mountComposite()''')
        assert not root.locator('svg').count()
        page.evaluate('series=beforeTest;delete window.beforeTest;mountComposite()')


def check_proxy(page):
    root = page.locator('#cot-proxy')
    assert root.locator('svg').count() == 2
    assert root.locator('.zone-high,.zone-low').count() == 2
    assert root.locator('path[data-trace=funds]').count() == 0
    assert not root.locator('#cot-funds').is_checked()
    assert page.evaluate("""() => {
        const a=series.cotGap;
        return a.length >= 250 && a.every(r=>isRank(r.managers)&&isRank(r.small)
            && (r.funds===null||isRank(r.funds)) && r.value===r.managers-r.small)
    }""")
    assert page.evaluate("""() => ['managers','small','value'].every(k=>
        document.querySelector('.proxy-legend .proxy-'+k+' strong').textContent ===
          rankLabel(k,series.cotGap.at(-1)[k]))""")
    assert page.evaluate('''() => {
        const [prev, now] = series.cotGap.slice(-2);
        return document.querySelector('.week-change').textContent.trim() ===
          'Δ Vorwoche ' + (Date.parse(now.date)-Date.parse(prev.date)>10*DAY ? '—' :
          rankLabel('value',now.value-prev.value))
    }''')
    slider = root.locator('input[type=range]')
    lengths = []
    for yr in [1,3,5]:
        root.locator(f'[data-cot-years="{yr}"]').click()
        lengths.append(int(slider.get_attribute('max')))
        assert root.locator('.ranges .active').inner_text() == f'{yr}J'
    assert 0 < lengths[0] < lengths[1] < lengths[2]
    assert root.locator('[data-plot=ranks] text').all_text_contents() == ['0','20','40','60','80','100']
    before = root.locator('[data-trace=value]').get_attribute('d')
    root.locator('#cot-funds').check()
    assert root.locator('[data-trace=funds]').is_visible()
    assert root.locator('[data-trace=value]').get_attribute('d') == before
    slider.press('Home')
    first = root.locator('output time').inner_text()
    for plot, fraction in [('ranks', .28), ('difference', .72)]:
        svg = root.locator(f'[data-plot={plot}]')
        point = {'x':int(svg.bounding_box()['width']*fraction),'y':45}
        if page.viewport_size['width'] < 1300:
            svg.tap(position=point)
        else:
            svg.click(position=point)
        assert abs(int(slider.input_value())/lengths[-1]-fraction)<.15
        assert root.locator('output time').inner_text() != first
        assert page.evaluate("""() => {
          const lines=document.querySelectorAll('.proxy-cursor');
          const row=series.cotGap.find(x=>x.date===document.querySelector('#cot-proxy time').textContent)
          return lines[0].getAttribute('x1')===lines[1].getAttribute('x1') &&
            ['managers','small','funds','value'].every(k=>
              document.querySelector('#cot-proxy output .proxy-'+k).textContent.endsWith(rankLabel(k,row[k])))
        }""")
    root.screenshot(path=OUTPUT/f'{"build" if LIVE else "simulation"}-{page.context.browser.browser_type.name}-{page.viewport_size["width"]}-funds.png')
    root.locator('#cot-funds').uncheck()
    assert not root.locator('[data-trace=funds]').count()
    root.locator('summary').click()
    root.locator('[data-id=cotManagers]').click()
    assert 'Netto' in page.inner_text('dialog details') or 'Long minus Short' in page.inner_text('dialog details')
    page.click('dialog form button')
    root.locator('summary').click()
    if not LIVE:
        # A broken pair must leave a gap in both plots. Missing funds are optional.
        page.evaluate('''() => {
            window.savedPairs = series.cotGap;
            series.cotGap = series.cotGap.map((r,i) =>
                ({...r, funds:null, managers:i===270 ? -1 : r.managers}));
            mountProxy()
        }''')
        assert root.locator('#cot-funds').is_disabled()
        for key in ['managers','small','value']:
            assert root.locator(f'[data-trace={key}]').get_attribute('d').count('M') == 2
        page.evaluate('series.cotGap = window.savedPairs; delete window.savedPairs; mountProxy()')


def check_calendar(page, shot, fits):
    grid=page.locator('#releases')
    shot('calendar')
    fits()
    if LIVE:
        return
    assert grid.locator('article').count()==5
    assert 'Uhrzeit offen' in grid.inner_text() and 'teilweise' in grid.inner_text()
    page.select_option('#release-category','Arbeitsmarkt')
    assert grid.locator('article').count()==2
    page.select_option('#release-asset','Krypto')
    assert grid.locator('article').count()==1 and 'Employment Situation' in grid.inner_text()
    page.select_option('#release-category','Inflation')
    assert 'Keine Termine für diese Filter' in grid.inner_text()
    page.select_option('#release-category','')
    assert grid.locator('article').count()==3
    fits()
    assert page.evaluate("""() => {
        const d=structuredClone(snapshot), now=Date.parse('2026-03-10T12:30Z');
        d.updated=new Date(now).toISOString();
        for(const feed of Object.values(d.calendar)) feed.events=[];
        d.calendar.nyDates.events=['2026-03-10T12:30Z','2026-03-11T12:30Z','2026-03-31T12:30Z',
          '2026-04-09T12:30Z','2026-02-31T12:30Z','bad'].map(t=>['jobs',t]);
        d.calendar.euDates.events=[['flash','2026-03-10']];
        const events=calendarData(d,now).events;
        if(events.map(e=>e.time).join()!=='13:30,14:30')return false;
        if(calendarData(d,now+49*3600000).events.length)return false;
        d.sources.nyDates.permissions.publish=false;
        return calendarData(d,now).events.length===0;
    }""")



def check_theses(page, shot, fits):
    root=page.locator('#theses')
    root.get_by_text('Noch keine Thesen').wait_for()
    root.locator('[data-create]').click()
    author=root.locator('[name=analyst]')
    root.locator('[data-fenofolio]').click()
    assert author.input_value()=='Fenofolio'
    for field in ('source','date','thesis','forecast','horizon'):
        assert root.locator(f'[name={field}]').input_value()==''
    fits()
    shot('thesis-form')
    root.locator('[name=horizon]').select_option('other')
    assert root.locator('[name=period]').is_visible()
    assert root.locator('[name=period]').evaluate('el=>el.required')
    root.locator('[name=period]').fill('Freier Zeitraum')
    assert page.evaluate('''() => !thesisEvidence({asset:"equities",direction:"up",horizon:"other"}).includes("data-id=")''')
    # Never attribute fixture text to a real analyst.
    author.fill('Testperson')
    for key,value in dict(source='javascript:alert(1)',date=ago(2),
                          thesis='<i>Testthese</i>',forecast='Test A').items():
        root.locator(f'[name={key}]').fill(value)
    for key,value in dict(asset='bitcoin',direction='up',horizon='6m').items():
        root.locator(f'[name={key}]').select_option(value)
    assert root.locator('[name=period]').input_value()==''
    save=root.locator('[type=submit]')
    save.click()
    card=root.locator('.thesis-card')
    card.wait_for()
    assert '<i>Testthese</i>' in card.inner_text() and not card.locator('i, a').count()
    assert card.locator('[data-id=btc]').count()==1
    assert not card.locator('[data-id=posAbove40]').count()
    before=card.locator('[data-side]:has([data-id=btc])').get_attribute('data-side')
    assert before in ('support','counter')
    card.locator('[data-revise]').click()
    root.locator('[name=date]').fill(ago(1))
    root.locator('[name=source]').fill('https://example.invalid/test')
    root.locator('[name=forecast]').fill('Test B')
    root.locator('[name=direction]').select_option('down')
    root.locator('[name=status]').select_option(label='In Prüfung')
    root.locator('[name=note]').fill('Test der neuen Einschätzung')
    save.click()
    card.wait_for()
    assert card.locator('[data-side]:has([data-id=btc])').get_attribute('data-side')!=before
    fits()
    shot('theses')
    page.reload()
    page.wait_for_selector('#status:text("Reihen")')
    page.click('[data-tab=Theses]')
    card.wait_for()
    assert 'Test B' in card.inner_text() and 'In Prüfung' in card.inner_text()
    assert card.locator('a').get_attribute('rel')=='noopener noreferrer'
    assert page.evaluate('''async () => {
        const [item]=await thesisStore();
        if(item.versions.length!==2 || item.versions.some(v=>Object.keys(v).some(k=>
          !thesisFields.includes(k) && k!=="saved")))return false;
        try {
            await thesisStore({id:item.id,count:1,revision:item.versions[0]});
            return false;
        } catch {return (await thesisStore())[0].versions.length===2}
    }''')
    card.locator('.thesis-history summary').click()
    assert 'Test A' in card.inner_text() and 'Offen' in card.inner_text()
    assert page.evaluate("""() => {
        const v={asset:'equities',direction:'open',horizon:'6m'};
        const html=thesisEvidence(v);
        if(html.includes('data-side="support"') || html.includes('data-id="btc"') ||
           !html.includes('data-id="posAbove40"'))return false;
        const saved=series;
        try {
            series={};
            const missing=thesisEvidence({...v,direction:'down'});
            return missing.includes('Fehlend') && !missing.includes('data-id=');
        } finally {series=saved}
    }""")
    fits()
    page.once('dialog',lambda dialog:dialog.accept())
    card.locator('[data-remove]').click()
    root.get_by_text('Noch keine Thesen').wait_for()


def check_tv(page, shot, fits):
    # Simulate both iframe mount patterns, without any vendor code or quotes.
    pattern='https://s3.tradingview.com/external-embedding/*.js'
    def embed(route):
        route.fulfill(content_type='application/javascript',body="""{
          const js=document.currentScript, host=js.parentNode;
          const holder=host.querySelector('.tradingview-widget-container__widget');
          const frame=document.createElement('iframe');
          frame.srcdoc='<body style="color:white;background:#10151d">TEST · Widget</body>';
          frame.style.height='300px';
          if(js.src.includes('market-overview')) holder.replaceWith(frame);
          else holder.append(frame);
        }""")
    page.route(pattern,embed)
    w=page.viewport_size['width']
    for section,tab,selector in [('Equities','Indices','#provider'),('Equities','Indices','.tvwrap'),
                                 ('Global Macro','Credit','#rotation-chart')]:
        page.click(f'[data-section="{section}"]')
        page.click(f'#subnav [data-tab="{tab}"]')
        root=page.locator(selector)
        frame=root.locator('iframe')
        frame.wait_for()
        box=frame.bounding_box()
        assert box['width']>=min(w-38,1190),box
        assert (480 if w==390 else 550 if w<=1180 else 500)<=box['height']<=650,box
        toggle=root.locator('.tv-bar button')
        frame.evaluate("el=>el.dataset.keep='yes'")
        toggle.tap() if w<1300 else toggle.click()
        assert toggle.inner_text()=='Schließen'
        assert root.locator('.tradingview-widget-copyright').is_visible()
        assert page.locator('#nav').evaluate('el=>el.inert')
        def check_size(width,height):
            chart=frame.bounding_box()
            assert chart['width']>=width-2 and chart['height']>=height-91,chart
            assert chart['y']+chart['height']<=height-30,chart
            assert frame.get_attribute('data-keep')=='yes'
            fits()
        check_size(w,page.viewport_size['height'])
        if w==390:
            if selector=='#provider': shot('tv-portrait')
            page.set_viewport_size(dict(width=844,height=390))
            check_size(844,390)
            if selector=='#provider': shot('tv-landscape')
            toggle.tap()
            assert 300<=frame.bounding_box()['height']<=390
            page.set_viewport_size(dict(width=375,height=667))
            assert frame.bounding_box()['height']>=480
            page.set_viewport_size(dict(width=390,height=844))
        else:
            page.keyboard.press('Escape')
        assert toggle.get_attribute('aria-expanded')=='false'
        assert not page.locator('#nav').evaluate('el=>el.inert')
        assert frame.get_attribute('data-keep')=='yes'
        assert frame.bounding_box()['height']==box['height']
        fits()
    page.unroute(pattern,embed)



def check_strategy(page, shot, fits):
    root = page.locator('#strategy')
    assert root.locator('.active').get_attribute('data-horizon') == '6m'
    assert root.locator('[data-horizon]').all_text_contents() == [
        '1 Woche', '1 Monat', '6 Monate', '12 Monate']
    shot('strategy')
    for horizon in ('1w', '1m', '12m', '6m'):
        control = root.locator(f'[data-horizon="{horizon}"]')
        if page.viewport_size['width'] < 1300:
            control.tap()
        else:
            control.click()
        assert control.get_attribute('aria-pressed') == 'true'
        fits()
        for asset in ('equities', 'bitcoin'):
            card = root.locator(f'[data-strategy={asset}]')
            text = card.inner_text()
            assert all(s in text for s in ('Evidenz', 'Keine belastbare Empfehlung',
                                            'BEDINGUNGEN FÜR EINE NEUBEWERTUNG', control.inner_text()))
            assert card.locator('[data-side=support],[data-side=counter]').count() == 2
            assert card.locator('.scenarios b').all_text_contents() == ['Bull','Base','Bear']
            assert '%' not in card.locator('.scenarios').inner_text()
            assert card.locator('.strategy-line').count() <= (3 if horizon == '6m' else 2)
            if not LIVE:
                assert not card.locator('.warn').count()
                assert card.locator('.strategy-line').count() == (3 if horizon == '6m' else 2)
            forbidden = ('btc','btcManagers','realized') if asset=='equities' else (
                'cotGap','posAbove10','posAbove40','profits')
            for key in forbidden:
                assert not card.locator(f'[data-id={key}]').count()
    if LIVE:
        return
    root.locator('[data-id=realized]').click()
    assert 'Coin Metrics' in page.inner_text('dialog details')
    page.click('dialog form button')
    assert page.evaluate("""() => {
        const original = series;
        try {
            if (strategyDate("2024-03-31","1m") !== Date.parse("2024-02-29") ||
                strategyDate("2024-02-29","12m") !== Date.parse("2023-02-28") ||
                strategyDate("2025-08-31","6m") !== Date.parse("2025-02-28")) return false;
            const cot = strategyFactor("posAbove40","6m");
            if (cot.value !== original.posAbove40.at(-1).value - original.posAbove40.at(-27).value ||
                cot.unit !== "PP" || strategyFactor("cotGap","1w").unit !== "Rangpkt.") return false;
            const last = original.btc.at(-1).date;
            const old = new Date(strategyDate(last,"6m")).toISOString().slice(0,10);
            const pair = (a,b) => [{date:old,value:a},{date:last,value:b}];
            const dated = offset => new Date(Date.parse(old)+offset*DAY).toISOString().slice(0,10);
            for (const [offset,expected] of [[-3,"counter"],[-4,"missing"],[1,"missing"]]) {
              series = {...original,real:[{date:dated(offset),value:1},{date:last,value:1.5}]};
              if (strategyFactor("real","6m").side !== expected) return false;
            }
            series = {...original,btc:pair(100,110),real:pair(1,1.5)};
            const price = strategyFactor("btc","6m"), rate = strategyFactor("real","6m");
            if (price.value !== 10 || price.unit !== "%" || price.side !== "support" ||
                rate.value !== .5 || rate.unit !== "PP" || rate.side !== "counter" ||
                !strategyCard("bitcoin","6m").includes("widersprechen")) return false;
            const equity = strategyCard("equities","6m");
            series = {...series,btc:pair(110,100),btcManagers:[]};
            if (equity !== strategyCard("equities","6m") ||
                strategyFactor("btc","6m").side !== "counter") return false;
            series = {...series,real:pair(2,1),btc:pair(100,100)};
            if (strategyFactor("real","6m").side !== "support" ||
                strategyFactor("btc","6m").side !== "flat") return false;
            series = {...original,btc:original.btc.filter(r=>r.date!==old)};
            if (strategyFactor("btc","6m").side !== "missing" ||
                strategyFactor("realized","6m").side !== "missing" ||
                !strategyCard("bitcoin","6m").includes("Abwarten")) return false;
            series = {...original,ratio:original.ratio.slice(0,-1),profits:[],btcManagers:[]};
            if (strategyFactor("realized","6m").side !== "missing" ||
                strategyFactor("btcManagers","1w").side !== "missing" ||
                !strategyCard("equities","6m").includes("Lückenhaft")) return false;
            series = {...original,btc:original.btc.slice(0,-9),cotGap:original.cotGap.slice(0,-1)};
            if (strategyFactor("cotGap","1w").side !== "missing" ||
                strategyFactor("btc","1w").side !== "missing") return false;
            series = {};
            return Object.keys(strategyHorizons).every(h =>
              ["equities","bitcoin"].every(k => strategyCard(k,h).includes("Unzureichend") &&
              !strategyCard(k,h).includes("strategy-line")));
        } finally {series = original;}
    }""")



def check_briefs(page):
    equity = page.locator('[data-asset=Equities]')
    crypto = page.locator('[data-asset=Crypto]')
    assert 'Bitcoin' not in equity.inner_text() and 'CME' not in equity.inner_text()
    assert 'S&P' not in crypto.inner_text() and 'Rangspread' not in crypto.inner_text()
    assert not page.locator('#content iframe, #content .regime').count()
    for root in (equity, crypto):
        assert "FAKTEN" in root.inner_text() and "EINORDNUNG" in root.inner_text()
    if LIVE:
        return
    assert page.evaluate("""() => {
        const save = series;
        try {
            const price = weeklyFact("btc"), spread = weeklyFact("cotGap");
            if (price.delta !== 100 * (save.btc.at(-1).value / save.btc.at(-8).value - 1) ||
                spread.delta !== save.cotGap.at(-1).value - save.cotGap.at(-2).value ||
                !comparison("real",weeklyFact("real")).includes("PP")) return false;
            const previous = {managers:55,small:52};
            if (!explainSpread({previous,delta:9,managers:56,small:44}).includes("niedrigere Rang der nicht meldepflichtigen") ||
                !explainSpread({previous,delta:9,managers:64,small:52}).includes("höhere Rang der Asset Manager")) return false;
            const reversal = {previous:{date:"2026-01-02",value:120},date:"2026-01-03",value:110,delta:10};
            if (!explainBitcoin(reversal).includes("gegen die Wochenrichtung")) return false;
            const stocks = assetBrief(true), crypto = assetBrief(false);
            series = {...save, btc:[], btcManagers:[]};
            if (stocks !== assetBrief(true) || weeklyFact("btc")) return false;
            series = {...save, cotGap:[], cotManagers:[]};
            if (crypto !== assetBrief(false) || weeklyFact("cotGap")) return false;
            series = {...save, btc:save.btc.filter((r,i,a)=>i !== a.length-8),
                cotGap:save.cotGap.filter((r,i,a)=>i !== a.length-2)};
            if (weeklyFact("btc").delta !== null || weeklyFact("cotGap").delta !== null)
                return false;
            series = {...save, btc:save.btc.slice(0,-10), cotSmall:save.cotSmall.slice(0,-1)};
            if (weeklyFact("btc") || weeklyFact("cotGap")) return false;
            const altered = {...save, btcManagers:[{date:'2099-01-01',value:1}]};
            return currentPositioning(save.positioning.at(-1),altered) &&
                completePair("fear", save.fear.at(-1),altered);
        } finally {series = save;}
    }""")
    page.click('[data-id=real]')
    page.click('dialog form button')
    crypto.locator('[data-id=btc]').click()
    page.click('dialog form button')
    assert page.get_attribute('.context-history .focus','data-series') == 'real'



def check_model(page):
    assert page.evaluate("""() => {
       const jobs=[{name:"deploy",run_id:3,run_attempt:2,conclusion:"success",steps:[
        {name:"Publish dashboard",conclusion:"success",completed_at:"2026-01-02T03:04:05Z"}]}];
       return publication(jobs,3,2).includes("03:04") && !publication(jobs,3,1) && !publication(jobs,4,2) &&
              !publication([{...jobs[0],conclusion:"failure"}],3,2) && !browserAllowed("unknown")&&
              disabled("nfci") && !series.nfcicredit && stale("fear",{date:"2000-01-01"}) &&
              missing([{date:"2020-01-01"},{date:"2020-07-01"}],"tight")===1;
    }""")
    assert page.evaluate("""() => {
        const bad=structuredClone(snapshot);
        bad.history={};
        if(verifiedSnapshot(bad))return false;
        delete bad.history;
        bad.sources.fred.status="Approved";
        if(verifiedSnapshot(bad))return false;
        bad.sources.fred.status="Prohibited";
        bad.series.real[0].validFrom="2020-01-01";
        if(verifiedSnapshot(bad))return false;
        delete bad.series.real[0].validFrom;
        bad.editions={adjusted:[]};
        if(verifiedSnapshot(bad))return false;
        delete bad.editions;
        bad.origins.real="fred";
        if(verifiedSnapshot(bad))return false;
        bad.origins.real="real";
        bad.attempts.real.cached=true;
        if(verifiedSnapshot(bad))return false;
        delete bad.attempts.real.cached;
        bad.series.liq=bad.series.real;
        bad.origins.liq="derived";
        if(verifiedSnapshot(bad))return false;
        const copy=series; series={...copy,liq:copy.cotManagers,nfcicredit:copy.cotManagers};
        const model=regimeModel();
        series=copy;
        return !model.out.liquidity&&!model.out.credit&&model.coverage<=15;
    }""")
    # Check display units independently of the values in the mocked feed.
    expected = {
        ("Tag", "%"): "TC_5YEAR BC_2YEAR BC_5YEAR DCPN30 RIFSPPNA2P2D30NB BC_10YEAR BC_30YEAR TC_10YEAR",

        ("Tag", "USD"): "DEXUSEU",
        ("Tag", "USD/bbl"): "DCOILBRENTEU",

        ("Tag", "Index"): "DTWEXBGS",
        ("Woche", "Index"): "NFCI NFCICREDIT",
        ("Woche", "Anträge"): "InitialClaims/SA",
        ("Woche", "Mrd. USD"): "H.4.1",
        ("Tag", "Mrd. USD"): "DTS-I",
        ("Monat", "%"): "DPCCRG LNS14000000",
        ("Monat", "PP"): "SAHMREALTIME",
        ("Quartal", "%"): "A055RC DRTSCILM DRBLACBS",
        ("Quartal","Mrd. USD"): "A551RC",
    }
    displayed = page.evaluate("""spec.filter(s=>s[7] && s[0]!=='ratevol')
        .map(s=>[s[7],frequency(s[0]),s[3]])""")
    assert sorted(displayed) == sorted([sid, freq, unit] for (freq, unit), ids in expected.items()
                                       for sid in ids.split())
    assert page.evaluate("find('ratevol')[3] === 'BP' && find('ratevol')[7] === 'BC_10YEAR'")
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
    assert page.evaluate('changes([{date:"2024-01-01",value:4},{date:"2024-04-01",value:7}],91)[0].value') == 3
    assert page.evaluate('deltaText(0.5,"%")').endswith(' PP')
    if not LIVE:
        assert page.evaluate('regimeModel().coverage') == 15
        model=page.evaluate('''() => {return evaluateRegime({real:series.real,liq:series.cotManagers,nfcicredit:series.cotManagers})}''')
        assert model['coverage'] == 60
        assert abs(model['partial'] - sum(model['out'][k]['value']*w for k, w in
                   [('credit',25),('liquidity',20),('rates',15)])/60) < 1e-8
        assert page.evaluate('''() => {const save=series;series={real:save.real.slice(0,-20)};
           const m=regimeModel();series=save;return [m.coverage,m.partial]}''') == [0, None]
    else:
        assert page.evaluate('Object.keys(series).every(k=>!disabled(k)&&series[k].length>=2)&&!series.nfcicredit')
        assert page.evaluate("regimeModel().coverage<=15")


def test(browser, engine, w, h, url):
    page = browser.new_page(viewport=dict(width=w,height=h), has_touch=w<1300)
    page.set_default_timeout(6000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    mode = ['ok']
    def route(r):
        u = r.request.url
        if u.endswith('/direct-v1.json') and (not LIVE or mode[0] != 'ok'):
            if mode[0] == 'broken':
                return r.fulfill(body='invalid', content_type='application/json')
            if mode[0] == 'missing':
                return r.fulfill(status=503)
            data=feed()
            if mode[0]=="eta_failure":
                for k in ("claims","claims4","continued","continued4"):
                    del data["series"][k],data["origins"][k]
                data["errors"]=["eta"]
                data["attempts"]["eta"].update(error="ValueError",success=None)
            return r.fulfill(json=data)
        if u==url+'fixture/shiller.csv':
            if LIVE:
                raise AssertionError('No Shiller fetch permitted')
            return r.fulfill(body=mock_shiller(),content_type='text/csv',headers={'Access-Control-Allow-Origin':'*'})
        if u.startswith(url):
            return r.continue_()
        if 'alternative.me' in u and not LIVE:
            return r.fulfill(json={'data':[dict(timestamp=1700000000+i*86400,value=str(i%100))
                                          for i in range(400)]} if mode[0]=='ok' else {})
        return r.abort()
    page.route('**/*', route)
    page.goto(url)
    if errors: raise AssertionError(errors)
    page.wait_for_selector('#status:text("Reihen")')
    check_model(page)
    if LIVE and engine=='chromium' and w==390:
        audit = page.evaluate('''() => ({
           updated:snapshot.updated, coverage:regimeModel().coverage,
           rows:directory().filter(r=>!!snapshot.ids[r.id]),
           version:snapshot.version
        })''')

        print('::notice::Market Regime coverage '+str(audit['coverage'])+' percent', flush=True)
    def shot(name):
        prefix = 'build' if LIVE else 'simulation'
        if not LIVE:
            page.evaluate("document.querySelector('#status').textContent='TESTDATEN · Simulation · Keine Marktdaten'")
        page.screenshot(path=OUTPUT/f'{prefix}-{engine}-{w}-{name}.png')
    def fits():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (w, tab)
    assert page.locator('#nav button').all_text_contents() == list(NAV)
    assert not page.locator('#nav :disabled').count()
    for section, tab in [(s,t) for s,views in NAV.items() for t in views]:
        if tab == NAV[section][0]:
            page.click(f'nav [data-section="{section}"]')
        else:
            page.click(f'#subnav [data-tab="{tab}"]')
        assert page.inner_text('nav .active') == section
        if len(NAV[section]) > 1:
            assert page.get_attribute('#subnav .active','data-tab') == tab
        assert page.locator('#content .regime').count() == int(tab == "Research")
        assert page.locator('#fng-chart').count() == int(tab == "Crypto")
        if section == "Equities":
            assert "Bitcoin" not in page.inner_text("#content")
        if section == "Crypto":
            assert not page.locator('#cot-proxy, #positioning, #fear, #content [data-id=cotManagers]').count()
        fits()
        if tab in ('Internals','Credit'):
            shot(tab.lower())
        for key in {'Internals':['posAbove40'], 'Rotation':['tech'],
                    'Credit':['ratevol','rateBasket'], 'Crypto':['btcManagers']}.get(tab, []):
            page.click(f'[data-id="{key}"]')
            page.click('dialog [data-range="5Y"]')
            assert page.is_visible('dialog .chart')
            assert page.is_visible('dialog .pct')
            assert ('Treasury' if tab=='Credit' else 'CFTC') in page.inner_text('dialog details')
            assert page.evaluate('document.querySelector("dialog").scrollWidth<=document.querySelector("dialog").clientWidth+1')
            page.click('dialog form button')
        if tab == 'Calendar':
            check_calendar(page, shot, fits)
        if tab == 'Overview':
            if not LIVE:
                assert page.locator('#releases article').evaluate_all('els=>els.map(e=>e.dataset.release)')==['jobs','ecb','gdp']
            shot('overview')
            check_briefs(page)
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
        if tab in ('Markets','Credit','Internals','Indices','Volatility'):
            for i in range(page.locator('[data-provider]').count()):
                page.click(f'[data-provider="{i}"]')
                page.wait_for_selector('#provider .warn')
                fits()
        if tab == 'Fundamentals':
            page.click('[data-id=profits]')
            description = page.inner_text('dialog details')
            assert 'ohne Anpassungen für Vorratsbewertung (IVA) und Kapitalverzehr (CCAdj)' in description
            assert 'Vorjahresquartal' in description
            assert page.locator('dialog details a').get_attribute('href').endswith('/open-data')
            assert '%' in page.inner_text('dialog output')
            assert 'PP' in page.inner_text('dialog .deltas')
            page.click('dialog form button')
        if tab == 'Internals':
            check_composite(page,engine,w,h)
            check_proxy(page)
        if tab in ("Macro","Liquidity","Credit"):
            section, key = {"Macro":("surveys","unemp"), "Liquidity":("money","m2RealYoY"), "Credit":("funding","funding")}[tab]
            scope = page.locator("#"+section)
            if LIVE:
                scope.screenshot(path=OUTPUT/f"build-{engine}-{w}-{section}.png")
            assert scope.locator(f"[data-id={key}] .spark").count() == 1
            scope.locator(f"[data-id={key}]").click()
            page.locator("dialog [data-range='5Y']").click()
            cursor = page.locator("dialog input")
            cursor.press("Home")
            old = page.inner_text("dialog output")
            cursor.press("End")
            assert old != page.inner_text("dialog output")
            assert "Abruf" in page.inner_text("dialog details")
            page.click("dialog form button")
            scope.locator("details summary").first.click()
            fits()
            scope.locator("details summary").first.click()
            if tab == "Credit":
                assert "not responsible" in scope.inner_text()
            if tab == "Macro":
                assert page.evaluate("""() => {
                    const d = structuredClone(snapshot);
                    delete d.series.unemp[0].issue;
                    if (verifiedSnapshot(d)) return false;
                    d.sources.ceaLabor.permissions.publish = false;
                    const save=series;
                    series={...save,u3gap:save.u3gap.slice(0,-1)};
                    const hidden=!currentReading("u3gap") &&
                        card(find("u3gap")).includes("Historisch") &&
                        directory().find(r=>r.id==="u3gap").state===PART;
                    series=save;
                    return hidden && disabled("u3gap",d) && !disabled("m2",d)
                }""")
            view={"Macro":"labour","Liquidity":"liquidity","Credit":"fdStress"}[tab]
            root=page.locator("#"+view)
            if LIVE:
                root.screenshot(path=OUTPUT/f"build-{engine}-{w}-{view}.png")
            if tab=="Macro" and LIVE and page.evaluate('!!snapshot.attempts.eta.error'):
                assert not root.locator(".spark").count()
                assert "Kein aktueller Vierwochenvergleich" in root.inner_text()
                assert page.evaluate('labourIds.every(id=>directory().some(r=>r.id===id&&r.state===FAIL&&!r.n))')
            elif tab=="Credit":
                assert root.locator(".driver").count()==2
                for n in (1,3,5):
                    root.locator(f"[data-years='{n}']").click()
                svg=root.locator(".score-plot svg")
                if w<1300:
                    svg.tap(position={"x":72,"y":50})
                else:
                    svg.click(position={"x":72,"y":50})
                cursor=root.locator("time").inner_text()
                for a,b in [(h,w),(w,h)]:
                    page.set_viewport_size(dict(width=a,height=b))
                    page.wait_for_function("()=>{const s=document.querySelector('#fdStress .score-plot svg');return Math.abs(s.getBoundingClientRect().width-s.viewBox.baseVal.width)<1}")
                    fits()
                    assert root.locator("time").inner_text()==cursor
                root.locator("input").press("Home")
                assert root.locator("time").inner_text() in root.locator(".score-drivers").inner_text()
            else:
                root.locator(".metric").first.click()
                page.locator("dialog input").press("Home")
                assert page.locator("dialog .chart").count()==1
                page.click("dialog form button")
        if tab=="Credit":
            assert "HYG" in page.inner_text("#rotation-chart")
            assert "quartalsweise" in page.inner_text("#creditStress")
            assert "deaktiviert" in page.inner_text("#creditStress").lower() and not page.locator("#creditStress svg").count()
        if tab=="Internals":
            assert "Risk Appetite – Futures Positioning" in page.inner_text("#fear")
            key="fear"
            root=page.locator("#"+key)
            assert root.locator('.driver').count()==2
            if LIVE:
                root.screenshot(path=OUTPUT/f"build-{engine}-{w}-{key}.png")
            initial=root.locator('time').inner_text()
            for y in (1,3,5):
                root.locator(f'[data-years="{y}"]').click()
            svg=root.locator('.score-plot svg')
            if w < 1300:
                svg.tap(position={"x":87,"y":50})
            else:
                svg.click(position={"x":87,"y":50})
            cursor=root.locator('time').inner_text()
            assert cursor!=initial and cursor in root.locator("output").inner_text()
            before=root.locator(".score-drivers").inner_text()
            for a,b in [(h,w),(w,h)]:
                page.set_viewport_size(dict(width=a,height=b))
                page.wait_for_function("key=>{const s=document.querySelector('#'+key+' .score-plot svg');return Math.abs(s.getBoundingClientRect().width-s.viewBox.baseVal.width)<1}",arg=key)
                fits()
                assert root.locator('time').inner_text()==cursor
            root.locator("input").press("End")
            assert before!=root.locator(".score-drivers").inner_text()
        if tab=="Data Quality":
            page.wait_for_selector("#quality tbody tr")
            assert page.evaluate('directory().length===new Set(directory().map(r=>r.id)).size')
            assert page.evaluate('directory().every(r=>r.type!=="Widget"||r.state===EXTERNAL&&!r.n)')
            if LIVE:
                page.evaluate('scrollTo(0,0)')
                shot("quality")
            assert page.evaluate("""() => {
               const rows=directory()
               const labourOK=labourIds.every(id=>rows.some(r=>r.id===id&&(
                 snapshot.attempts.eta.error ? r.state===FAIL&&!r.n :
                 series.claims?.length===3 ? r.state===PART && r.n===(derived[id]?0:3) : r.n>0)))
               return labourOK && ["fdCover","fdStress","tga","tga4"].every(k=>rows.some(r=>r.id===k&&r.n>0)) &&
                     ["payrolls","unemp","m2","m2RealYoY","sofr","funding"].every(k=>rows.some(r=>r.id===k&&r.n>0)) &&
                     ["u6","liq","fedassets"].every(k=>rows.some(r=>r.id===k&&r.state===OFF)) &&
                     !completePair("fdStress",series.fdStress.at(-1),{...series,fdCover:[]}) &&
                     regimeModel().coverage<=15
            }""")
            page.fill("#quality input","BC_10YEAR")
            assert page.locator("#quality tbody tr").count()==1
            page.fill("#quality input","")
            page.select_option('#quality [data-q=state]',label="Aufgrund von Nutzungsrechten deaktiviert")
            assert "NFCI" in page.inner_text("#quality tbody")
            page.select_option('#quality [data-q=state]',value="")
            page.click('#quality [data-sort=n]')
            assert page.get_attribute('#quality [data-sort=n]','data-sort')=="n"
            assert page.evaluate("document.querySelector('.q-scroll').scrollWidth>document.querySelector('.q-scroll').clientWidth")
            page.locator('#rights summary').first.click()
            assert "§105" in page.inner_html("#rights") and "US Treasury" in page.inner_text("footer") and "FRED" in page.inner_html("#rights")
            fits()
        if tab == 'Fundamentals':
            assert "Earnings Momentum" in page.inner_text("#fundamentals")
            if LIVE:
                page.locator('#fundamentals').screenshot(path=OUTPUT/f"build-{engine}-{w}-momentum.png")
            else:
                # Legacy chart, sorting, outage and heatmap tests on isolated local fixtures only.
                page.add_script_tag(path="valuation.js")
                page.add_script_tag(path="fundamentals.js")
                page.evaluate("v=>{fundamentalSnapshot=v;mountFundamentals()}",fake_fundamentals())
                check_fundamentals(page, engine, w, shot)
        if tab == 'Rotation':
            assert page.locator('[data-rotation]').count() >= 7
            assert not page.locator('[data-rotation="6"]').count()
            for item in page.locator('[data-rotation]').all():
                item.click()
                assert page.inner_text('#rotation-chart h2') == page.inner_text('[data-rotation].active')
                fits()
        if tab == 'Crypto':
            for days in ([] if LIVE else [30,90,365,1826]):
                page.click(f'[data-fng-days="{days}"]')
                assert page.is_visible('#fng-chart svg')
            if LIVE:
                page.evaluate('window.scrollTo(0,0)')
                shot('bitcoin')
        if tab == 'Strategy':
            check_strategy(page, shot, fits)
        if tab == 'Theses' and not LIVE:
            check_theses(page, shot, fits)
        if tab == 'Research':
            assert 'Gesamtscore: —' in page.inner_text('#content')
            assert 'Forecast Tracker' in page.inner_text('#content')
    if not LIVE:
        check_tv(page, shot, fits)
    mode[0]='broken'
    page.click('#refresh')
    page.wait_for_selector('#status:text("zuvor")')
    mode[0]='missing'
    page.reload()
    page.wait_for_selector('#status:text("Keine Demo-Daten")')
    assert not page.locator('#fng-chart svg').count()
    mode[0]='ok'
    page.click('nav [data-tab="Internals"]')
    page.wait_for_selector('#positioning .warn')
    page.wait_for_selector('#cot-proxy .warn')
    assert not page.locator('#cot-proxy svg').count()
    page.click('#cot-proxy .proxy-body button')
    page.wait_for_selector('#cot-proxy svg')
    page.click('nav [data-tab="Overview"]')
    if not LIVE:
        page.click('nav [data-tab="Crypto"]')
        page.wait_for_function("!fngPromise && !!fngRows")
        page.evaluate("fngRows=null;fngError=true;drawFng()")
        page.click('[data-fng-retry]')
        page.wait_for_selector('#fng-chart svg')
    page.click('nav [data-tab="Overview"]')
    page.click('.brief-main[data-tab="Internals"]')
    assert page.is_visible('#cot-proxy svg')
    if not LIVE:
        mode[0]="eta_failure"
        page.goto(url)
        page.wait_for_selector('#status:text("Abruffehler: eta")')
        page.click('nav [data-tab="Macro"]')
        assert page.locator('#labour .metric svg.spark').count()==0
        assert 'Kein aktueller Vierwochenvergleich' in page.inner_text('#labour')
        assert page.evaluate('labourIds.every(id=>directory().some(r=>r.id===id&&r.state===FAIL&&!r.n))')
        mode[0]="ok"
    page.goto(url+'local.html')
    requests = []
    page.on('request',lambda r:requests.append(r.url))
    def select_csv(contents):
        page.set_input_files('#files', [
            dict(name=f'file{i}.csv',mimeType='text/csv',buffer=text.encode())
            for i,text in enumerate(contents)])
    assert page.evaluate("""() => ["observation_date,VIXCLS","DATE,BAMLH0A0HYM2"].every(header=>{
      try{parseFiles([header]);return false}catch{return true}
    })""")
    select_csv([
        'DATE,VIX_SPOT,VIX3M,PUTS,CALLS,BULL,BEAR,SPREAD_CCC,ADV,DEC,HIGHS,LOWS,HYG,LQD,BTC_ETF_FLOW\n'
        '2025-01-03,18,21,30,20,45,20,7.5,340,180,25,30,80,100,-3.5\n'
        '2025-01-02,19,20,20,0,40,30,7.3,100,200,12,10,78,100,10',
        'DATE,SPREAD_B\n2025-01-03,4.25\n2025-01-01,3.8'])
    page.wait_for_selector('[data-id=sumFlow]')
    fits()
    assert page.evaluate('Object.fromEntries(Object.entries(series).map(([k,a])=>[k,a.at(-1).value]))') == {
        'vix':18,'vix3m':21,'vixSlope':3,'pc':1.5,'aaii':25,'ccc':325,'ad':60,
        'highlow':-5,'hylqd':.8,'flow':-3.5,'sumFlow':6.5}
    assert page.evaluate("""() => {
        const d = parseFiles(["DATE,SPREAD_HY,SPREAD_IG,NAAIM,SMART,DUMB,CNN,S5FI,S5TH,RSP,SPY,MOVE\\n2025-01-03,3.55,0.75,-5,57,33,45,20,60,130,520,105"]).result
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
    if errors:
        message = ' '.join(errors[0].split())[:220].replace('%', '%25')
        print(f'::error::{engine} {w}x{h} page error: {message}')
    assert not errors, errors
    page.close()
    print(engine,w,h,'OK',flush=True)


if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=ROOT))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        default = 'chromium,webkit' if LIVE and os.getenv('CI') else 'chromium'
        for engine in os.getenv('BROWSERS', default).split(','):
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
                    print(f'::error::{engine} {size} {type(exc).__name__} at tests/browser.py {trace} {str(exc)[:155].splitlines()[0] if str(exc) else repr(exc)}')
                    raise
            browser.close()
    server.shutdown()
