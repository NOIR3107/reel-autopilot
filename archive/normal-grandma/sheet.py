from PIL import Image, ImageDraw, ImageFont
F = lambda s, w=800: ImageFont.truetype(f'b{w}.ttf', s)
S = [('0:00', 'THE CHASE', 'Drift. Six police cars. One calm grandma'), ('0:05', 'THE BULLET', 'It stops in mid-air. She just looks at it'), ('0:09', 'IT RUNS', 'Straight at the camera, crying'), ('0:13', 'FIVE PROOFS', 'Max: my grandma is completely normal'), ('0:19', 'PROOF 1: FAMILY', 'Dad irons his shirt before he picks up'), ('0:27', 'PROOF 2: HOBBY', 'Whole town in her sweaters. In a heatwave'), ('0:35', 'PROOF 3: FRIENDS', 'The Bingo Club cancels Tuesday'), ('0:45', 'PROOF 4: LAW', 'She marks his ticket. D minus'), ('0:55', 'PROOF 5: TIN', 'Surrounded. Everyone holds their breath'), ('1:04', 'THE TWIST', 'No gold. No gun. Just his drawings'), ('1:13', 'SCHOOL, 3:00', 'She was only late to pick him up'), ('1:22', 'IT RINGS', 'Under the drawings: a red phone')]
w, h, g, cap = 480, 853, 30, 150; W = 3 * w + 4 * g; H = 190 + 4 * (h + cap + g); im = Image.new('RGB', (W, H), (27, 16, 19)); d = ImageDraw.Draw(im)
d.text((g, 40), 'NORMAL GRANDMA', font=F(92), fill=(255, 205, 74)); d.text((g, 132), 'Episode 1: The Tin  ·  storyboard  ·  about 90 seconds', font=F(40, 700), fill=(243, 227, 195))
for i, (t, a, b) in enumerate(S):
    x = g + (i % 3) * (w + g); y = 200 + (i // 3) * (h + cap + g); im.paste(Image.open(f'out/frame-{i + 1:02d}.png').resize((w, h), Image.LANCZOS), (x, y)); d.text((x, y + h + 8), f'{i + 1}  {a}', font=F(38), fill=(255, 205, 74)); d.text((x + w, y + h + 12), t, font=F(34, 700), fill=(140, 200, 200), anchor='ra')
    words, line, yy = b.split(), '', y + h + 58
    for q in words + ['']:
        if not q or F(31, 700).getlength(line + ' ' + q) > w: d.text((x, yy), line.strip(), font=F(31, 700), fill=(243, 227, 195)); yy += 36; line = q
        else: line += ' ' + q
im.save('Normal-Grandma-Ep1-storyboard.png')

im.resize((W // 2, H // 2), Image.LANCZOS).save('t3.jpg')
