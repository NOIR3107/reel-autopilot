from PIL import Image, ImageDraw, ImageFont
F = lambda s, w=800: ImageFont.truetype(f'b{w}.ttf', s)
S = [('0:00', 'HOOK', 'Hammer hits the fridge. Close, then pull back'), ('0:03', 'TWIST', 'She walks off with two clay pots'), ('0:07', 'RIVAL', 'Low angle, push in. He laughs at her'), ('0:11', 'STAKES', 'Whip-pan to the board. Loser wears the cardigan'), ('0:16', 'PRESSURE', 'Red line climbs. Camera rises with it'), ('0:19', 'DISASTER', 'Snap to black, bulbs die, drip, drip'), ('0:23', 'THE TRICK', 'Top-down. Water pours into the sand'), ('0:29', 'YOU KNOW THIS', 'Wet kid + fan = freezing'), ('0:34', 'THE SCIENCE', 'Pot sliced open. Heat leaves with the water'), ('0:41', 'PROOF', 'Old-photo look. It really happened'), ('0:47', 'PAYOFF', 'Hers is fresh. His are mush'), ('0:52', 'LOOP', 'Hammer up, cuts straight back to frame 1')]
w, h, g, cap = 480, 853, 30, 150; W = 3 * w + 4 * g; H = 190 + 4 * (h + cap + g); im = Image.new('RGB', (W, H), (27, 16, 19)); d = ImageDraw.Draw(im)
d.text((g, 40), 'NANA SMASHED HER FRIDGE', font=F(92), fill=(255, 205, 74)); d.text((g, 132), 'Storyboard  ·  12 frames  ·  about 57 seconds', font=F(40, 700), fill=(243, 227, 195))
for i, (t, a, b) in enumerate(S):
    x = g + (i % 3) * (w + g); y = 200 + (i // 3) * (h + cap + g); im.paste(Image.open(f'out/frame-{i + 1:02d}.png').resize((w, h), Image.LANCZOS), (x, y)); d.text((x, y + h + 8), f'{i + 1}  {a}', font=F(40), fill=(255, 205, 74)); d.text((x + w, y + h + 12), t, font=F(34, 700), fill=(140, 200, 200), anchor='ra')
    words, line, yy = b.split(), '', y + h + 58
    for q in words + ['']:
        if not q or F(31, 700).getlength(line + ' ' + q) > w: d.text((x, yy), line.strip(), font=F(31, 700), fill=(243, 227, 195)); yy += 36; line = q
        else: line += ' ' + q
im.save('Nana-storyboard.png')
