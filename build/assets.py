import os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

GREEN_DARK = (5, 46, 22)
GOLD = (253, 230, 138)

def font(name, size, weight):
    f = ImageFont.truetype(f'build/fonts/{name}.ttf', size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f

def make_logo_and_icons(out):
    src = Image.open('build/logo-source.png').convert('RGBA')
    logo = src.resize((360, round(src.height * 360 / src.width)), Image.LANCZOS)
    logo.quantize(colors=128, method=Image.Quantize.FASTOCTREE).save(f'{out}/assets/img/logo.png', optimize=True)
    goat = src.crop((155, 0, 265, 108))
    for size, name in [(32, 'favicon-32.png'), (180, 'apple-touch-icon.png'), (512, 'icon-512.png')]:
        bg = Image.new('RGBA', (size, size), (255, 255, 255, 255))
        g = goat.resize((round(size * 0.86 * goat.width / goat.height), round(size * 0.86)), Image.LANCZOS)
        bg.alpha_composite(g, ((size - g.width) // 2, (size - g.height) // 2))
        bg.convert('RGB').save(f'{out}/assets/img/{name}', optimize=True)
    return src

def make_og(out, key, bg_path, kicker, title):
    W, H = 1200, 630
    if bg_path:
        bg = Image.open(bg_path).convert('RGB')
        scale = max(W / bg.width, H / bg.height)
        bg = bg.resize((round(bg.width * scale), round(bg.height * scale)), Image.LANCZOS)
        x, y = (bg.width - W) // 2, (bg.height - H) // 2
        img = bg.crop((x, y, x + W, y + H))
    else:
        img = Image.new('RGB', (W, H), GREEN_DARK)
    # left-to-right green scrim, same as the site's banners
    scrim = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(scrim)
    for i in range(W):
        t = i / W
        a = int(255 * (0.94 - 0.55 * t)) if bg_path else 255
        d.line([(i, 0), (i, H)], fill=(5, 46, 22, max(0, min(255, a))))
    img = Image.alpha_composite(img.convert('RGBA'), scrim)
    d = ImageDraw.Draw(img)
    # logo on a white card
    logo = Image.open(f'{out}/assets/img/logo.png').convert('RGBA')
    lh = 92; logo = logo.resize((round(logo.width * lh / logo.height), lh), Image.LANCZOS)
    card = Image.new('RGBA', (logo.width + 36, lh + 28), (255, 255, 255, 255))
    mask = Image.new('L', card.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 16, fill=255)
    img.paste(card, (72, 64), mask); img.alpha_composite(logo, (90, 78))
    # kicker pill
    fk = font('PlusJakartaSans', 24, b'Bold')
    ktext = kicker.upper()
    kw = d.textlength(ktext, font=fk) + 36
    pill = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((72, 262, 72 + kw, 306), 22, fill=(255, 255, 255, 34), outline=(255, 255, 255, 80), width=2)
    img = Image.alpha_composite(img, pill)
    d = ImageDraw.Draw(img)
    d.text((90, 270), ktext, font=fk, fill=GOLD)
    # title
    ft = font('PlusJakartaSans', 66, b'ExtraBold')
    words, lines, cur = title.split(), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if d.textlength(test, font=ft) > 900: lines.append(cur); cur = w
        else: cur = test
    lines.append(cur)
    if len(lines) > 3:
        ft = font('PlusJakartaSans', 54, b'ExtraBold')
    y = 330
    for ln in lines[:3]:
        d.text((72, y), ln, font=ft, fill=(255, 255, 255)); y += ft.size + 10
    fs = font('Inter', 26, b'Medium')
    d.text((72, H - 70), 'Muhsineen Farms Ltd  ·  Shafa & Kwame Danso, Bono East, Ghana', font=fs, fill=(220, 252, 231))
    img.convert('RGB').save(f'{out}/assets/og/{key}.jpg', 'JPEG', quality=80, optimize=True, progressive=True)
