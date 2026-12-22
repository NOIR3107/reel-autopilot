"""Normal Grandma, season 1. Every shot: (id, [ (who, line, gap before) ... ], hold after). M=Max narrates."""
EP = {
1: ('The Tin', [
 ('chase',   [('M', "That's my grandma. And that's... six police cars!", .5)], .2),
 ('bullet',  [('M', "Someone just shot at her. She looked at the bullet.", .15)], .9),
 ('runs',    [('M', "And the bullet got scared... and ran away!", .1)], .3),
 ('five',    [('M', "But my grandma is completely normal. I have five proofs!", .15)], .25),
 ('dad',     [('M', "One. Family! My dad loves her calls. He even irons his shirt first.", .15), ('M', "It's a phone call.", .5)], .45),
 ('knit',    [('M', "Two. Hobbies! She knits. The whole town wears her sweaters.", .15), ('M', "It's a heatwave. Nobody takes them off.", .4)], .4),
 ('bingo',   [('M', "Three. Friends! She has a bingo club. They vote on things.", .15), ('M', "Last week, they voted out Tuesday. We don't have Tuesdays now.", .35)], .45),
 ('ticket',  [('M', "Four. She respects the law! Officer Doyle gave her a ticket.", .15), ('M', "She fixed his spelling, and gave it back.", .25), ('M', "He paid it himself. Crying.", .35)], .45),
 ('ring',    [('M', "Five. The tin. He's been chasing it for twenty years.", .15), ('M', "I keep telling him, it's just cookies!", .25), ('M', "So now she's surrounded. And she opens it.", .5)], .8),
 ('tin',     [('M', "It's... my drawings. Every single one.", .5)], .9),
 ('school',  [('N', "School ends at three. I was late.", .3), ('M', "So the police drove her. With the sirens on!", .4), ('M', "See? Normal.", .6)], .7),
 ('phone',   [('B', "Boss? We have a problem.", 1.5), ('M', "Follow for episode two!", .7)], .9)]),
2: ('The Bingo Club', [
 ('bridge',  [('M', "That's my grandma. And that's... a bridge. She just stole it!", .5)], .4),
 ('normal',  [('M', "But my grandma is completely normal. It was her bingo club's idea. I have five proofs!", .15)], .25),
 ('bank',    [('M', "One. It's just bingo! Three ladies, one table.", .15), ('M', "Every time someone shouts bingo... a bank closes.", .35)], .5),
 ('member',  [('M', "Two. New members are welcome! They ask you one question. Can you keep a secret?", .15), ('M', "One man said, what secret? He got in.", .5)], .4),
 ('mayor',   [('M', "Three. They love this town! The mayor tried to close the library. So they invited him for tea.", .15), ('M', "Now the mayor works at the library.", .45)], .5),
 ('cover',   [('M', "Four. They love the police! Officer Doyle came undercover.", .15), ('M', "They knew. They gave him a name tag.", .4), ('M', "He won a toaster. He cried.", .35)], .45),
 ('river',   [('M', "Five. The bridge. Old Mister Finch lives on this side of the river. His wife is in the hospital, on that side.", .15), ('M', "The council said a new bridge takes two years.", .3)], .35),
 ('thursday',[('N', "We said Thursday.", .5)], .8),
 ('finch',   [('M', "So they moved one. He sees her every day now.", .4)], .9),
 ('see',     [('M', "See? Normal.", .3)], .6),
 ('dex',     [('D', "Nice street, grandma. It's mine now.", 1.2), ('M', "Uh oh. Follow for episode three!", .9)], .9)]),
3: ("Dex's War", [
 ('threat',  [('M', "This guy just told my grandma to get off his street.", .5), ('M', "He's about to say sorry. He just doesn't know it yet.", .4)], .4),
 ('normal',  [('M', "Because my grandma is completely normal. I have five proofs!", .15)], .25),
 ('list',    [('M', "One. She never holds a grudge! She writes them down. So she doesn't have to hold them.", .15)], .5),
 ('cookie',  [('M', "Two. She's generous! Dex wanted money. She gave him one cookie.", .15), ('M', "Then she said, one of them is spicy. There was only one.", .4)], .6),
 ('arm',     [('M', "Three. She's old and weak! He asked her to arm wrestle.", .15), ('M', "The table gave up first.", .4)], .5),
 ('forty',   [('M', "Four. She fights fair! He brought forty guys. She brought one phone.", .15)], .5),
 ('call',    [('M', "She called their grandmas.", .4), ('M', "All forty.", .6)], .9),
 ('alone',   [('M', "Five. She forgives. Everyone got taken home. Except Dex.", .2), ('M', "Nobody came for Dex. He never had a grandma.", .5)], .7),
 ('sweater', [('N', "Well. You do now.", .6)], 1.0),
 ('see',     [('M', "So now he drives her car. See? Normal.", .3)], .6),
 ('letter',  [('M', "Then a letter came. From my school. Parent teacher meeting.", .5), ('M', "The teacher wrote it in crayon. Her hands were shaking. Follow for episode four!", .4)], .9)]),
4: ('Parent-Teacher Meeting', [
 ('arrive',  [('M', "I got a B in maths. So my grandma is coming to school.", .5), ('M', "Everybody is hiding.", .35)], .5),
 ('normal',  [('M', "But my grandma is completely normal. I have five proofs!", .15)], .25),
 ('bell',    [('M', "One. She's always on time! When she walked in, the bell rang.", .15), ('M', "It wasn't time for the bell. It was just nervous.", .35)], .5),
 ('chairs',  [('M', "Two. She has great manners! The principal stood up for her. So did the teachers. So did the chairs.", .15)], .8),
 ('sign',    [('M', "Three. She follows the rules! The sign said, visitors must sign in. So she signed.", .15), ('M', "They framed it.", .4)], .5),
 ('grade',   [('M', "Four. She's a good listener! The teacher explained my B. Grandma said nothing for four minutes.", .15), ('M', "The B turned into an A. By itself.", .5)], .8),
 ('no',      [('N', "No. Change it back.", .6)], .7),
 ('back',    [('N', "He earned a B. He can earn the A.", .3)], .6),
 ('night',   [('M', "Five. She does homework with me. Every single night.", .3), ('M', "She never got to finish school. So we're finishing it together.", .5)], 1.0),
 ('see',     [('M', "I got the A. She got one too. See? Normal.", .4)], .7),
 ('drop',    [('B', "Boss. She's coming.", 1.4), ('M', "Grandma dropped her tea. She never drops her tea. Follow for episode five!", .9)], .9)]),
5: ('The One Person Nana Fears', [
 ('table',   [('M', "My grandma is hiding under the table. I've never seen that before.", .5), ('M', "Somebody's coming. She's a hundred and two. It's her mom.", .4)], .4),
 ('normal',  [('M', "But my great grandma is completely normal. I have five proofs!", .15)], .25),
 ('door',    [('M', "One. She's tiny! She didn't even knock. The door opened by itself. So did everybody else's.", .15)], .6),
 ('word',    [('M', "Two. She has perfect hearing! My grandma once whispered a bad word.", .15), ('M', "In nineteen seventy four. She came to talk about that.", .45)], .6),
 ('fridge',  [('M', "Three. She eats healthy! She looked inside our fridge.", .15), ('M', "The fridge turned off its own light.", .4)], .5),
 ('shoes',   [('M', "Four. She loves the police! Officer Doyle came to say hello. She looked at his shoes.", .15), ('M', "He's still polishing them.", .5)], .5),
 ('thin',    [('M', "Five. She looked at my grandma, for a very long time. And then she said the scariest thing I've ever heard.", .15), ('G', "You didn't call.", .9)], 1.1),
 ('busy',    [('N', "I was busy, Mama.", .4), ('G', "I'm a hundred and two. I'm never busy.", .7)], .9),
 ('hug',     [('M', "That's the only time I ever saw my grandma cry.", .7)], 1.0),
 ('see',     [('M', "Now she calls her every day. You should call yours too. See? Normal.", .4)], .7),
 ('photo',   [('M', "Before she left, she gave us an old photo. It's grandma. And a little boy. Wait...", .4), ('M', "Why is that Officer Doyle? Follow for the last episode!", .6)], .9)]),
6: ('Nana Gets Arrested', [
 ('arrest',  [('M', "Today, my grandma got arrested.", .6), ('M', "It took Officer Doyle twenty years. And she had to help him with the handcuffs.", .4)], .5),
 ('normal',  [('M', "But my grandma is completely normal. So in court, they had five proofs.", .15)], .25),
 ('tin',     [('M', "One. The evidence! The judge opened the tin. He ate the evidence. He asked for more evidence.", .15)], .5),
 ('witness', [('M', "Two. The witnesses! The whole town came. Nobody saw anything.", .15), ('M', "One man said he's never seen anything. In his life.", .35)], .5),
 ('jury',    [('M', "Three. The jury! It was the bingo club.", .15)], .8),
 ('bullet',  [('M', "Four. The bullet! He flew in from another city. He saw her, and left again.", .15)], .5),
 ('stand',   [('M', "Five. Officer Doyle. The judge asked him, why did you chase her for twenty years?", .15)], .8),
 ('boy',     [('O', "When I was eight, I was hungry. Every day, she gave me a cookie from that tin.", .5), ('O', "I never knew how to say thank you. So I just... kept following her.", .5)], 1.0),
 ('knock',   [('N', "You silly boy. You could have knocked.", .5)], 1.2),
 ('dinner',  [('M', "So now he comes every Sunday. He still brings the handcuffs. She keeps them for the garden gate.", .3), ('M', "See? Normal.", .5)], .7),
 ('boss',    [('B', "Boss?", 1.6), ('M', "Speaking.", 1.0)], 1.6)]),
}
if __name__ == '__main__':
    import json, os
    os.makedirs('/root/reel-autopilot/voice/ng', exist_ok=True); tot = {}
    for e, (t, S) in EP.items():
        by = {}
        for si, (sid, L, h) in enumerate(S):
            for li, (w, x, g) in enumerate(L): by.setdefault(w, []).append(x)
        M = by['M']; h = (len(M) + 1) // 2
        for part, l in (('a', M[:h]), ('b', M[h:])): json.dump(l, open(f'/root/reel-autopilot/voice/ng/e{e}{part}.json', 'w'), indent=1)
        for w in by:
            if w != 'M': tot.setdefault(w, []).extend(by[w])
        print(e, t, len(M), 'Max lines', sum(len(x.split()) for x in M), 'words')
    for w, l in tot.items(): json.dump(l, open(f'/root/reel-autopilot/voice/ng/c{w}.json', 'w'), indent=1); print(w, l)
