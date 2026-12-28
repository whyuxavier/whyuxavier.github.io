"""Скріни живих проєктів для карток портфоліо: shots/НАЗВА.webp (1280×800).
Запуск у теці репозиторію:  python3 tools/shots.py [назва …]
Новий проєкт: додай рядок у PAGES, запусти, а в categories.json впиши "image": "shots/НАЗВА.webp".
Потрібно: pip install playwright pillow && playwright install chromium"""
import io, os, re, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parent.parent
GH = 'https://whyuxavier.github.io/'


def click(pg, text):
    pg.get_by_text(text).filter(visible=True).first.click(timeout=8000)

def python_ide(pg):
    click(pg, 'Новий файл'); click(pg, 'Створити'); pg.wait_for_timeout(800)
    pg.keyboard.press('Control+A'); pg.keyboard.insert_text('''# Таблиця множення
name = "Олена"
number = 7

print(f"Привіт, {name}!")

for i in range(1, 11):
    result = number * i
    if result % 2 == 0:
        print(number, "x", i, "=", result, "парне")
    else:
        print(number, "x", i, "=", result)
''')
    pg.wait_for_timeout(500); click(pg, 'Запустити'); pg.wait_for_timeout(15000)

def html_ide(pg):
    click(pg, 'Конструктор'); pg.wait_for_timeout(600); click(pg, 'Шаблон'); pg.get_by_role('button', name='Почати', exact=True).click(timeout=8000)

def lesson(text):
    return lambda pg: click(pg, text)

def qr(pg):
    pg.locator('input:visible').first.fill('https://whyuxavier.github.io/it-maysternia/')
    click(pg, 'Згенерувати')

def votes(pg):  # без ніків людей
    pg.evaluate("""()=>{const w=document.createTreeWalker(document.body,4);let n;
      while(n=w.nextNode())n.data=n.data.replace(/@[\\w.]+/g,'@avatar')}""")

def heart(pg):  # піксельне сердечко на полотні 16×16
    rows = ['................', '................', '...###....###...', '..#ooo#..#ooo#..', '.#owooo##ooooo#.', '.#wooooooooooo#.',
            '.#oooooooooooo#.', '.#oooooooooooo#.', '..#oooooooooo#..', '...#oooooooo#...', '....#oooooo#....', '.....#oooo#.....',
            '......#oo#......', '.......##.......', '................', '................']
    box = pg.locator('canvas:visible').first.bounding_box()
    q = box['width'] / 16
    for ch, color in (('o', '#ef4444'), ('#', '#000000')):
        pg.locator(f'.pal-btn[title="{color}"], .pal-btn[aria-label="{color}"]').first.click()
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c == ch: pg.mouse.click(box['x'] + (x + .5) * q, box['y'] + (y + .5) * q)

def play(pg):
    pg.keyboard.press('Space'); pg.wait_for_timeout(2500)
    for k in ('ArrowLeft', 'ArrowRight'):
        pg.keyboard.down(k); pg.keyboard.press('Space'); pg.wait_for_timeout(500); pg.keyboard.up(k); pg.keyboard.press('Space')

# назва: дія на сторінці перед знімком, якщо потрібна
PAGES = {
    'hero': None,  # ІТ-Майстерня для першого екрана
    'it-maysternia': None, 'python-maysternia': python_ide, 'html-maysternia': html_ide, 'learn-roblox': None,
    'learn-web': lesson('Семантичні блоки'), 'learn-python-7': None, 'learn-python-8': lesson('Цикл з лічильником'),
    'learn-python-9': None, 'pastka': None, 'qr-creator': qr, 'qr-scanner': None, 'pixelka': heart,
    'cat-detective': None, 'ai-invaders': play, 'pic-vote': votes,
}
SKIP = re.compile(r'goatcounter|gc\.zgo\.at|plerdy|google-analytics|snow\.js')  # без лічильників відвідувань і сезонного снігу

def main():
    names = sys.argv[1:] or list(PAGES)
    (R / 'shots').mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        for n in names:
            size = {'width': 1000, 'height': 780} if n == 'hero' else {'width': 1280, 'height': 800}
            c = b.new_context(viewport=size, device_scale_factor=1.4 if n == 'hero' else 1, locale='uk-UA', color_scheme='light', service_workers='block')
            pg = c.new_page()
            pg.route(SKIP, lambda r: r.abort())
            try:
                pg.goto(GH + ('it-maysternia' if n == 'hero' else n) + '/', wait_until='load', timeout=45000)
            except Exception as e:
                print(n, 'не завантажилось:', str(e)[:80])
            pg.wait_for_timeout(3500)
            if PAGES.get(n):
                try:
                    PAGES[n](pg)
                except Exception as e:
                    print(n, 'дія не вдалась:', str(e)[:200])
                pg.wait_for_timeout(2500)
            im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
            im.save(R / 'shots' / f'{n}.webp', quality=82, method=6)
            print(n)
            c.close()
        b.close()

main()
