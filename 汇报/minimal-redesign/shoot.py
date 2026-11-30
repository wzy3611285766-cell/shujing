from playwright.sync_api import sync_playwright
import pathlib

base = pathlib.Path(r'c:/Users/Lenovo/WorkBuddy/数境/汇报/minimal-redesign')
url = (base / 'mockups.html').as_uri()
ids = ['p-home', 'p-map', 'p-quiz', 'p-fb', 'p-wb', 'p-menu']

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r'C:/Program Files/Google/Chrome/Application/chrome.exe', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 3000, 'height': 1000}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.goto(url)
    pg.wait_for_timeout(700)
    for i in ids:
        el = pg.locator('#' + i)
        el.screenshot(path=str(base / (i + '.png')), omit_background=True)
        print('shot', i)
    b.close()
