from PIL import Image, ImageDraw, ImageFont
F = lambda s, w=800: ImageFont.truetype(f'b{w}.ttf', s)
C = [(21, 'NANA', 'Tiny. Soft voice. Never lets go of her cookie tin.'), (22, 'NANA AT NIGHT', 'Same cardigan. Different phone calls.'), (23, 'MAX', 'The grandson. Tells the story. Sees nothing wrong, ever.'), (24, 'DAD', 'Six foot four. Irons his shirt before answering her calls.'), (25, 'OFFICER DOYLE', 'Chasing her for 20 years. Cries at every meeting.'), (26, 'THE BINGO CLUB', 'Her gang. Officially, they only play bingo.'), (27, 'DEX', 'Wants to be the new boss. Still asks his mom first.'), (28, 'THE BULLET', 'Met her once. Now lives in another city.')]
w, h, g = 720, 960, 40; cap = 190; W = 2 * w + 3 * g; H = 210 + 4 * (h + cap + g); im = Image.new('RGB', (W, H), (27, 16, 19)); d = ImageDraw.Draw(im)
d.text((g, 44), 'NORMAL GRANDMA', font=F(120), fill=(255, 205, 74)); d.text((W - g, 92), 'the cast', font=F(60, 700), fill=(243, 227, 195), anchor='ra')
for i, (n, a, b) in enumerate(C):
    x = g + (i % 2) * (w + g); y = 210 + (i // 2) * (h + cap + g); f = Image.open(f'out/frame-{n}.png').crop((0, 330, 1080, 1770)).resize((w, h), Image.LANCZOS); im.paste(f, (x, y)); d.text((x, y + h + 8), a, font=F(58), fill=(255, 205, 74)); line, yy = '', y + h + 82
    for q in b.split() + ['']:
        if not q or F(38, 700).getlength(line + ' ' + q) > w: d.text((x, yy), line.strip(), font=F(38, 700), fill=(243, 227, 195)); yy += 45; line = q
        else: line += ' ' + q
im.save('Normal-Grandma-cast.png'); im.resize((W // 2, H // 2), Image.LANCZOS).save('t4.jpg')
