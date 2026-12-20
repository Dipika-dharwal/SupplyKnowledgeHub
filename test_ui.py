from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    t=b.new_page(viewport={"width":1300,"height":930})
    t.set_default_timeout(3000)
    t.on("pageerror",lambda e:print(e))
    t.goto(Path('index.html').resolve().as_uri())
    t.screenshot(path='/private/tmp/hub-test.png')
    def click(sel): t.locator(sel).first.click()
    click('[data-q*="SQ-0001"]')
    assert '2,673' in t.inner_text('#result')
    assert t.inner_text('.faith strong')=='100%'
    click('#clear')
    click('[data-q*="free shipping"]')
    for m in ['Fixed','Semantic','Hybrid']:
        click('#modes button:text("'+m+'")')
        assert '$1,000' in t.inner_text('#result') and m in t.inner_text('#result')
        assert t.inner_text('.faith strong')=='100%'
    t.fill('#q','available Shipping supplies')
    click('.action')
    assert t.inner_text('.faith strong')=='100%'
    t.locator('.amount').first.evaluate("el=>el.textContent='$88888'")
    assert t.evaluate("checkAnswer(document.querySelector('.answer')).checks.includes(false)")
    t.fill('#q','SQ-9999')
    click('.action')
    assert t.inner_text('.faith strong')=='N/A'
    for btn in t.locator('#categories button').all():
        count=btn.locator('.count').inner_text()
        btn.click()
        assert t.inner_text('#result').startswith(count+' inventory'),btn.inner_text()
    click('#tabs button:text("Policies")')
    click('[data-topic="Returns"]')
    click('[data-section="R2"]')
    assert 'five business days' in t.inner_text('#result')
    assert t.inner_text('.faith strong')=='100%'
    click('#clear')
    t.set_viewport_size({'width':375,'height':810})
    assert t.evaluate("document.documentElement.scrollWidth")<=375
    click('[data-q*="SQ-0001"]')
    assert t.evaluate("document.documentElement.scrollWidth")<=375
    click('#docs')
    with t.expect_download() as d: click('#modal [data-file]')
    assert d.value.suggested_filename.endswith('.pdf')
    b.close()
    print('UI passed')
