"""Only check the outer box of official embeds, no capture or quote access."""
import build, runpy
b=runpy.run_path("tests/browser.py")
build.write_site(dict(build.permissions(),updated=build.now(),series={},errors=[],attempts={},origins={}))
server=b['ThreadingHTTPServer'](('127.0.0.1',0),b['partial'](b['Handler'],directory='_site_direct'))
b['threading'].Thread(target=server.serve_forever,daemon=True).start()
with b['sync_playwright']() as pw:
    browser=pw.webkit.launch()
    page=browser.new_page(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True)
    page.set_default_timeout(10000)
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    page.wait_for_function("!document.querySelector('#refresh').disabled")
    for tab,selectors in [('Indices',['#provider','.tvwrap']),('Rotation',['#rotation-chart'])]:
        page.evaluate("([s,t])=>{snapshot=s;tab=t;render()}",[build.permissions(),tab])
        for key in selectors:
            root=page.locator(key)
            frame=root.locator('iframe').first
            try:
                frame.wait_for()
            except Exception:
                print("::warning::",key,"frame did not mount")
                continue
            def size():
                box=frame.bounding_box()
                return [round(box['width']),round(box['height'])]
            page.wait_for_timeout(800)
            measurements=[]
            for w,h in [(390,844),(375,667),(820,1180),(1180,820),(1440,900)]:
                page.set_viewport_size(dict(width=w,height=h))
                page.wait_for_timeout(300)
                measurements.append(size())
            page.set_viewport_size(dict(width=390,height=844))
            toggle=root.locator('.tv-bar button')
            toggle.tap()
            page.set_viewport_size(dict(width=844,height=390))
            page.wait_for_timeout(350)
            print("::notice::",key,"normal",measurements,"expanded landscape",size(),flush=True)
            toggle.tap()
            page.set_viewport_size(dict(width=390,height=844))
    browser.close()
server.shutdown()
