from PIL import Image, ImageDraw
import pathlib

base = pathlib.Path(r'c:/Users/Lenovo/WorkBuddy/数境/汇报/minimal-redesign')
root = pathlib.Path(r'c:/Users/Lenovo/WorkBuddy/数境/汇报')

jobs = {
    'before_menu.png': root / 'report_shots/46_menu_top.jpg',
    'before_map.png': root / 'report_shots/81_mobile_map.jpg',
    'before_quiz.png': root / 'report_shots/41_answer.jpg',
    'before_intro.png': root / 'report_shots/31_intro.jpg',
    'before_news.png': root / 'report_shots/30_fresh_news.jpg',
    'before_drill.png': root / 'report_shots/52_drill.jpg',
}

for dst, src in jobs.items():
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    r = int(w * 0.045)
    mask = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    # 发丝描边
    bd = ImageDraw.Draw(out)
    bd.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, outline=(255, 255, 255, 40), width=max(1, w // 420))
    out.save(base / dst)
    print(dst, out.size)
