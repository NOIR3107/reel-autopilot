"""Knight series episode 1: every spoken line, its acting direction, and the music prompts -> voice/knight1.json, voice/knight1-music.json"""
import json
N=" First-person storyteller, a grown man looking back on his own life; intimate, warm, big emotional range, never flat, crisp words."
D={'kr':"A nine-year-old boy, bright scrappy voice, brave and a bit breathless, American, cartoonish.",'kw':"A nine-year-old girl, clear cheeky musical voice, clever, American, cartoonish.",
'wa':"A young woman in her early twenties, a princess, soft warm clear voice, American, holding back tears.",'king':"A king in his sixties, deep grand booming theatrical voice, slow and proud.",
't1':"A burly tavern regular, rough hearty voice, amused, theatrical.",'t2':"A nervous travelling trader, thin gossipy hushed voice, theatrical.",'rf':"A big drunk man in his late twenties, hoarse slurred loud voice, bitter under the bragging, theatrical, American."}
L=[('n0','I beat ninety-nine knights in one day.','Proud and punchy, almost out of breath, hit NINETY-NINE hard.'),
('n1','All so I could ask one girl... one question.','Drops to soft and tender, a small smile, long pause before one question.'),
('n2','But the day I met her... I was losing to a bag of straw.','Dry, amused at himself, land the last three words as the joke.'),
('kw0','Who are you fighting?','Curious and teasing.'),('kr0','Everyone!','Heroic shout, very proud of himself.'),('kw1','Are you winning?','Deadpan, one eyebrow up, trying not to laugh.'),('kr1','Uh... almost.','Dizzy, winded, embarrassed little groan, lying on the ground.'),
('n3','And that was it. I was done for.','Quiet, helplessly in love, a little laugh in it.'),
('kr2',"I'm going to be a knight! And then I'm going to marry you!",'Blurts it out, louder and braver with every word.'),('kw2',"You can't even beat the dummy.",'Giggling, teasing.'),("kr3","Then I'll start with the dummy.",'Dead serious, determined.'),
('kw3','Here. Now you have to win.','Gentle, sincere, almost a whisper.'),
('n4','So I trained. Every morning. Every winter.','Building energy, driving rhythm, each short sentence stronger.'),('n5','And every evening, she came to watch.','Softens, warm, fond.'),('n6',"She grew up. I grew up. The dummy... didn't make it.",'Nostalgic, then a dry comic beat on the last words.'),
('king0','Rise, Sir Rook! The finest knight in my kingdom!','Grand ceremony, echoing across a great hall.'),
('ra0','My sword is yours, until I die.','Solemn oath, kneeling, sincere and strong.'),
('n7','That night, I finally went to ask my question.','Nervous, hopeful, heart beating fast.'),
('wa0','They promised me to the prince of Vael.','Voice breaking, forcing the words out.'),('wa1',"If I say no... it's war.",'Barely above a whisper, trembling.'),
('ra1','Will he be kind to you?','Very gentle, hiding a broken heart.'),('wa2','Rook... tell me not to go.','Pleading, a sob held back.'),
('ra2',"A crown picks a crown. I'm just the sword.",'Quiet, resigned, voice nearly cracking on the last words.'),
('n8','The day she got married, I stood outside in the rain.','Hollow, quiet, exhausted by grief.'),('n9','Then I took off my medal... and walked until nobody knew my name.','Slow and broken, fading away.'),
('rf0','I beat ninety-nine knights! NINETY-NINE!','Drunken roar, slurring, slamming the table.'),('t10','Ha! Sure you did, big man!','Big mocking laugh.'),
('t20',"Did you hear about Vael? Their princess... she's been murdered.",'Leaning in, gossip turning to dread, hush on murdered.'),('rf1','What... did you say?','Suddenly sober, very quiet, dangerous.'),
('n10','Somebody killed her. And I still had one promise to keep.','Cold, low, controlled fury, slow and final.'),
('t21',"The killer left a note. Three words. 'You missed one.'",'Barely breathing, looking over his shoulder; long pause before the note, then reads the three words slowly and chillingly.'),
('n11','I beat ninety-nine knights that day. There were a hundred on the list.','Very quiet, realising it as he says it; matter-of-fact first sentence, long pause, then ice cold.'),
('n12','Follow... or you will never know who I missed.','Leaning in close to one listener, low and dangerous, a quiet dare; clear crisp first word, short pause, then slow.')]
if __name__=='__main__':
    O=[]
    for k,t,s in L:
        w=k[:2] if k[0]=='t' else k.rstrip('0123456789'); o=dict(key='knight1__'+k,room=round(len(t.split())/2.1+1.6,2),text=t,say=s+(N if w=='n' else ''),takes=5)
        o.update({'voice':'Aiden'} if w in('n','ra') else {'design':D[w]}); O.append(o)
    json.dump(O,open('voice/knight1.json','w'),indent=1,ensure_ascii=False); print(len(O),'lines',sum(len(o['text'].split()) for o in O),'words')
    M=[('hook-arena','epic medieval battle score, pounding war drums, brass fanfare, driving strings, heroic, cinematic, instrumental',120,'D minor',24),('kids-meadow','playful tender fairy tale score, pizzicato strings, wooden flute, harp, light bells, childhood wonder, gentle humour, cinematic, instrumental',104,'G major',45),('growing-up','uplifting orchestral montage, building strings, harp, choir, medieval fiddle, hopeful, romantic, swelling to a big heroic climax, cinematic, instrumental',110,'G major',36),('heartbreak','heartbreaking slow solo piano and cello, soft strings, longing, tragic love, cinematic, sparse, instrumental',64,'E minor',50),('tavern','rowdy medieval tavern folk dance, fiddle, lute, hand drum, tin whistle, stomping, merry, instrumental',132,'D major',20),('vow','dark cinematic rising tension, low cello drone, deep heartbeat drum, distant choir, vengeful, ends on a huge hit, instrumental',70,'D minor',26)]
    json.dump([dict(name=a,prompt=b,bpm=c,key=d,sec=e,seed=11+i) for i,(a,b,c,d,e) in enumerate(M)],open('voice/knight1-music.json','w'),indent=1)
