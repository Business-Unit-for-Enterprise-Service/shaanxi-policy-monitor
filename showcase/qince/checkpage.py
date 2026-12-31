from playwright.sync_api import sync_playwright
from build import folder,root
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in [1440,390,320,768,1024,1280,1920]:
        page=browser.new_page(viewport={'width':width,'height':970 if width>900 else 850},reduced_motion='reduce')
        page.set_default_timeout(2200)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(next(folder.glob('*.html')).as_uri())
        loc=page.locator
        def click(css): loc(css).first.click()
        def count():return loc('article').count()
        assert count()==6 and '待人工复核' in loc('.eyebrow').inner_text()
        assert page.evaluate('document.body.scrollWidth<=innerWidth'),width
        if width==1440:page.screenshot(path=str(folder/'秦策首页预览.png'))
        if width in (390,768):page.screenshot(path=str(root/f'view{width}.png'))
        if width not in (1440,390,320):
            page.close()
            continue
        click('.tools [data-match]')
        click('[data-result]')
        assert '请补选' in loc('#need').inner_text()
        click('[data-sample]')
        assert '已结束' in loc('#content').inner_text()
        click('button[data-from]')
        assert '10 月 8 日' in loc('#content').inner_text()
        click('[data-back]')
        click('#content [data-calc]')
        expect=lambda text: text in loc('#estimate').inner_text()
        assert expect('40 万元') and '虚构算例' in loc('#content').inner_text()
        if width in (390,1440):page.screenshot(path=str(root/f'example{width}.png'))
        loc('#level').select_option('30')
        assert expect('30 万元')
        loc('#invoice').fill('20')
        assert expect('10 万元')
        loc('#invoice').fill('')
        assert expect('完整')
        loc('#invoice').fill('0')
        assert expect('0 万元')
        loc('#level').select_option('')
        assert expect('待确认')
        click('#close')
        click('.tools [data-match]')
        click('[data-group="0"][data-n="2"]')
        click('[data-result]')
        assert '注册地' in loc('#content').inner_text()
        assert loc('#content [data-calc]').count()==0
        click('#content [data-match]')
        click('[data-group="1"][data-n="2"]')
        click('[data-group="2"][data-n="1"]')
        click('[data-result]')
        assert '负面清单' in loc('#content').inner_text()
        page.keyboard.press('Escape')
        loc('#q').fill('数字化改造')
        click('#find button')
        assert count()==1
        click('.bookmark')
        page.reload()
        click('[data-saved]')
        assert count()==1
        click('.bookmark')
        assert count()==0
        click('.blank [data-reset]')
        click('[data-cat="税收优惠"]')
        assert count()==2
        loc('#area').select_option('陕西省')
        assert count()==0
        click('.blank [data-reset]')
        click('#list')
        assert page.evaluate('document.body.scrollWidth<=innerWidth'),width
        for i in range(6):
            loc('article h3 button').nth(i).click()
            assert loc('.links a').count()>=1 and '人工待复核' in loc('#content').inner_text()
            assert loc('#panel').evaluate('(e)=>e.scrollWidth<=e.clientWidth')
            click('#close')
        print('OK',width)
        page.close()
    browser.close()
assert not errors,errors
