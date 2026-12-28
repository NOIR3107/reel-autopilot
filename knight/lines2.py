"""Knight series episode 2 (The Belly): lines, acting directions, music prompts -> voice/knight2.json, voice/knight2-music.json"""
import json
N=" First-person storyteller, a grown man looking back on his own life; intimate, warm, dry humour, big emotional range, never flat, crisp words."
H=" A hero in his late twenties, low steady voice."
D={'rf':"A big drunk man in his late twenties, hoarse slurred loud voice, bitter under the bragging, theatrical, American.",
'gr':"A huge tavern debt collector, very deep gravelly booming voice, loud, mean and amused, theatrical.",
'tm':"A charming young man in his late twenties, light quick playful tenor voice with a smile in it, friendly, always a little too calm, American, theatrical.",
'sa':"A dangerous bandit queen in her thirties, low smoky female voice, slow, mocking, theatrical.",
'px':"An aggressive hype man in a Brazilian street party, deep shouting male voice, Brazilian Portuguese, huge energy."}
L=[('n0','I used to beat ninety-nine knights in a day.','Proud for a second, then rueful; quick and punchy.'),
('n1','Tonight... I lost to one man.','Deadpan, embarrassed, dry comic timing.'),
('gr0',"Five years of drinks! And you haven't paid for one!",'Roaring, furious, pointing at him.'),
('rf0','Move! I have a princess to avenge!','Slurred, desperate, trying to sound heroic and failing.'),
('gr1',"You can't even avenge your belly!",'Mocking, bursting into a laugh.'),
('n2','I swung with everything I had. And hit... nothing.','Builds up heroically, then falls flat; dry comic timing.'),
('tm0','Get up, big man. You used to be good at this.','Warm and teasing, leaning down with an open hand.'),
('rf1','Do I know you?','Groggy, squinting up, confused.'),
('tm1',"Don't worry. Everybody forgets me.",'Light and joking on top, something cold underneath; a tiny pause after the first two words.'),
('n3','Round two. He hit like a horse.','Bracing, wincing, quick.'),
('n4',"But I had one thing he didn't. Five years... of belly.",'Slow build like a secret weapon, then a proud comic reveal.'),
('tm2',"That was disgusting. I'm coming with you.",'Delighted, laughing.'),
('n5','His name was Tam. I never asked him why he came.','Fond, then a quiet shadow of regret on the second sentence.'),
('n6','We went back to the meadow. Day one. I lost to the dummy.','Determined, then deadpan.'),
('n7','Day thirty. I lost slower.','Dry, a little prouder.'),
('n8',"Day ninety... it was the dummy's turn.",'Low, gathering power, dangerous.'),
('tm3','You still tie it wrong.','Casual, fond, almost to himself.'),
('ra0','How do you know how I tie it?','Curious, half smiling, slightly puzzled.'),
('tm4','Lucky guess.','A beat too late, bright and smooth.'),
('n9','Then, on the road to Vael, we found a woman burning letters. Every one of them... had my name on it.','Ominous, hushed, a chill on the last words.'),
('sa0','She wrote to you every month, knight. You never answered.','Slow, cruel, savouring it.'),
('ra1','I never got them.','Barely controlled, heartbroken and shaking with anger.'),
('sa1','I know.','A soft cruel smile, two quiet words.'),
('n10','I had a wooden sword. She had fire. You can guess how that went.','Fast, wry, in the middle of the danger.'),
('ra2','Wren...','A whisper from the ground, broken and tender.'),
('n11','And the ribbon woke up.','Hushed awe, building.'),
('ra3','My turn.','Low, calm, terrifying.'),
('ra4','Who paid you to burn them?','Quiet, controlled, standing over her.'),
('sa2',"A man in the dark. I can't remember his face. He only asked me one thing. Is he awake yet?",'Frightened now, whispering, truly confused that she cannot remember; the last question very slow.'),
('n12','Two down. Five to go.','Low, resolved, certain.'),
('n13','Follow... because nobody has ever beaten the next one.','Leaning in close, low and dangerous, a quiet dare; clear crisp first word.'),
('px0','Vai! Vai! Vai! Vai!','Four short barking shouts in rhythm.'),('px1','Segura!','One long stretched party shout.'),('px2','O rei voltou!','Shouting to a huge crowd, triumphant.')]
if __name__=='__main__':
    O=[]
    for k,t,s in L:
        w=k.rstrip('0123456789'); o=dict(key='knight2__'+k,room=round(len(t.split())/2.1+1.8,2),text=t,say=s+(N if w=='n' else H if w=='ra' else ''),takes=6 if w in('tm','n') else 5)
        o.update({'voice':'Aiden'} if w in('n','ra') else {'design':D[w]}); O.append(o)
    json.dump(O,open('voice/knight2.json','w'),indent=1,ensure_ascii=False); print(len(O),'lines',sum(len(o['text'].split()) for o in O),'words')
    P='brazilian phonk, funk automotivo, montagem, aggressive distorted cowbell melody, heavily distorted 808 bass, tamborzao drum pattern, hard clipping kick, dark, menacing, viral edit audio, '
    M=[('phonk-a',P+'big drop at the start of the chorus, high energy, instrumental',130,'F minor',40,21),('phonk-b',P+'slowed heavy drop, gritty lo-fi saturation, huge sub bass, instrumental',124,'F# minor',40,22),('phonk-c',P+'fast, sharp cowbell lead, chopped shouts, hype, instrumental',140,'E minor',40,23),('phonk-build','brazilian phonk intro, muffled cowbell riff, rising tension, filtered drums, snare roll build up into a huge drop, instrumental',130,'F minor',30,24),
       ('tavern2','rowdy medieval tavern folk dance, fiddle, lute, hand drum, tin whistle, stomping, comic, instrumental',132,'D major',24,25),('letters','dark mysterious cinematic underscore, low cello drone, slow distant bells, uneasy, night forest, instrumental',66,'F minor',30,26)]
    json.dump([dict(name=a,prompt=b,bpm=c,key=d,sec=e,seed=f) for a,b,c,d,e,f in M],open('voice/knight2-music.json','w'),indent=1)
