import json
B=" Expressive comedy storyteller, big contrast in pitch and energy, never flat, crisp words."
GR="A pompous rich old American villain in a top hat, nasal, theatrical, cartoonish."
BR="A huge gruff bridge builder with a deep booming voice, cartoonish and dramatic."
OT="A brave showman inventor in eighteen fifty-four, strong stage voice, American."
MA="A jolly round town mayor, plummy, grand, theatrical, warm, cartoonish."
BK="A big loud village baker, deep, hot-tempered, cartoonish and theatrical, big belly laugh."
IN="A scruffy hopeful young inventor, light bright voice, cheeky, cartoonish."
PE="A cocky eager young American railway boy, bright lively voice, cartoonish."
CR="A snobbish thin old sea captain, dry sneering aristocratic voice, theatrical, cartoonish."
GU="A big friendly bearded sailor, warm rough voice, simple and cheerful, cartoonish."
D={
'elevator':(None,[
('h0',2.68,"In eighteen fifty-four, this man had his own rope cut!","Hushed disbelief, building to shock on the last three words."),
('h1',.95,"And he lived!","Quick, amazed, delighted."),
('h2',1.75,"You're about to invent how he did it.","Conspiratorial, excited, quick, with a grin."),
('h3',1.6,"This is a bucket on a rope.","Playful, deadpan, quick, as if it is very silly."),
('0',2.4,"Pull one side, and the other side goes up!","Cheerful, quick, demonstrating a magic trick, rising on up."),
('1',1.7,"Now make it a hundred times heavier!","Mischievous, quick, evil little grin, leaning on hundred."),
('2',1.4,"Nobody can pull that!","Straining with effort, quick, breathless."),
('3',1.35,"So you add a motor.","Quick, bright idea, pleased with yourself."),
('4',2.62,"It works, but it lifts all the weight, every time.","Happy for one second, then tired and exasperated, quick."),
('5',2.28,"So you hang a heavy weight on the other side!","Quick, sly, sharing a clever trick."),
('6',2.58,"Now they balance, and the motor barely works.","Relieved, relaxed, smiling, quick."),
('7',2.9,"But on a long rope... the room swings!","Ominous first, then seasick and wobbly on swings."),
('8',2.3,"So you add steel rails.","Firm, confident, solid."),
('9',1.82,"But what if the rope snaps?","Sudden fear, gasping, quick."),
('10',2.12,"Use six! Even one can hold the room.","Quick, cocky, proud."),
('11',2.8,"But what if all six snap?","Whispered horror, slow, wide eyes."),
('12',1.93,"So you put a bent steel spring on top.","Quick, focused, clever."),
('13',1.42,"The rope keeps it bent.","Quick, quiet, tense."),
('14',2.62,"No rope? It snaps flat, straight into the teeth!","Excited, fast and punchy, like a sports commentator."),
('15',2.35,"And the room stops.","Astonished relief, slow breath out, quiet triumph."),
('16',1.72,"That's why he smiled.","Warm, knowing, a little chuckle."),
('17',4.6,"Congratulations! You just invented the safe elevator!","Joyful, proud, like a game show host announcing a winner."),
('o0',.8,"Cut the rope!","Shouting a bold command across a huge crowd, fearless.",OT),
('o1',2.55,"All safe, gentlemen! All safe!","Shouting in triumph to a cheering crowd, arms wide, laughing with joy.",OT)]),
'bridge':('/home/claude/bridge',{
'narrator0':(3.4,"This river eats bridges! Three so far.","Dramatic horror-movie trailer, then dry and amused on three so far."),
'mayor0':(2.7,"Build one that stands, and this is yours!","Grand announcement, dangling a prize, delighted with himself.",MA),
'narrator1':(3.2,"Trees jam against the legs... and the river pushes!","Tension building fast, alarmed on pushes."),
'narrator2':(1.88,"So Nell builds one with no legs.","Quick, impressed, admiring."),
'narrator3':(2.4,"But half an arch can't stand!","Worried, then wincing as it falls."),
'narrator4':(3.2,"So she holds it up with wood, until the last stone.","Determined, careful, suspense building to the last stone."),
'narrator5':(1.85,"Now it holds itself!","Amazed, joyful."),
'narrator6':(3.6,"But the sides are too heavy! They squeeze the middle out!","Panic, straining, going up in pitch."),
'narrator7':(2.15,"Bruno says, add more stone.","Mocking, rolling your eyes, imitating a big dumb man."),
'narrator8':(1.88,"Nell... cuts holes.","Sly, quiet, delighted surprise."),
'bruno0':(3.0,"That is not a bridge, Nell! That is a cheese!","Mocking, bursting with laughter.",BR),
'narrator9':(1.5,"Then the flood comes.","Dark, ominous, quick, low."),
'narrator10':(3.32,"His bridge stops the water. So the water stops his bridge!","Tense, then a hard, punchy, satisfied second sentence."),
'narrator11':(1.18,"Hers lets it through!","Quick, thrilled, triumphant."),
'bruno1':(2.8,"Oh no, no, no! My beautiful bridge!","Heartbroken, wailing, almost crying, quick.",BR),
'narrator12':(3.4,"Sometimes the strongest part... is the part you leave out.","Warm, wise, moved, a smile at the end.")}),
'seat-belt':('/home/claude/stories/seat-belt',{
'narrator0':(3.7,"The car stops. Your passenger does not!","Start calm, then burst into shock and excitement on the last words, like watching a crash happen."),
'narrator1':(3.0,"He is an egg. You need an idea.","Dry, amused, sharing a secret, with a little smile."),
'narrator2':(1.95,"First, a strap over his legs.","Quick, confident, hopeful."),
'grubb0':(2.4,"A belt? Belts are for pants!","Outraged and mocking, bursting into a scoffing laugh.",GR),
'narrator3':(2.9,"His legs stay. The rest folds in half!","Pleased, then wincing in horror."),
'narrator4':(1.92,"So you strap his chest instead.","Quick, determined, trying again."),
'narrator5':(2.55,"Now he slides out underneath, like soap!","Trying not to laugh, delighted, playful."),
'narrator6':(2.28,"Use both straps! Buckle them on his belly.","Quick, sure of yourself, eager."),
'narrator7':(2.65,"The buckle punches lunch out of him!","Wincing in sympathy, half laughing, as if it hurts to watch."),
'narrator8':(3.2,"So move the buckle down, beside his hip.","Careful, focused, like defusing a bomb."),
'narrator9':(3.7,"The straps make a V... He stays!","Slow building suspense, then a triumphant shout of relief."),
'narrator10':(2.43,"This is Volvo's belt, from nineteen fifty-nine.","Proud, bright, quick, unveiling something important."),
'narrator11':(1.66,"They could keep it for themselves.","Quick, low, tempting, greedy whisper."),
'narrator12':(3.2,"Instead, every rival may use it. Free!","Moved, proud, landing hard on free."),
'grubb1':(2.9,"I will take one.","Grumbling, ashamed, muttering under his breath.",GR),
'narrator13':(3.1,"He wears his belt now. Not on his pants!","Teasing, then cracking up."),
'narrator14':(2.1,"Click it! Because the car stops.","Friendly but serious, quick, a wink.")}),
'parachute':('/home/claude/stories/parachute',{
'narrator0':(3.7,"This man is falling! His umbrella just quit.","Shouting in panic, then flat deadpan on the second sentence."),
'baker0':(2.2,"You have a hole in your head!","Roaring, scolding, outraged.",BK),
'narrator1':(3.05,"Fix one! A bigger umbrella. His bed sheet!","Eager inventor energy, proud of a terrible idea."),
'narrator2':(3.1,"The sheet does not open! It wraps him up!","Alarm rising, almost laughing."),
'narrator3':(2.5,"Fix two! Tie the corners to his belt.","Quick, determined, not giving up."),
'narrator4':(2.98,"It opens! He floats... Then he swings!","Joy, then dreamy, then sudden alarm."),
'narrator5':(2.9,"Straight through the baker's window!","Horrified delight, like watching a disaster."),
'narrator6':(2.65,"Fix three! Add weight. One large ham.","Quick, very serious about something ridiculous."),
'narrator7':(3.0,"Now he swings harder! With ham.","Yelling, then deadpan on with ham."),
'narrator8':(3.7,"Trapped air spills out one side, then the other!","Curious, figuring out a mystery, swinging with the words."),
'narrator9':(2.65,"Fix four! Cut a hole in the top.","Bold, a crazy brilliant idea, whispering the second half."),
'baker1':(2.85,"A hole? It will drop like a rock!","Disbelief, bellowing, laughing at him.",BK),
'narrator10':(4.35,"No! Air slips out the hole... The swinging calms down.","Excited no, then soft, soothing and slow, peaceful."),
'narrator11':(3.2,"Fix five! Fold it into a bag.","Triumphant, neat and proud."),
'narrator12':(3.1,"Now the baker wants to try! With an umbrella.","Gleeful, then oh dear, knowing it ends badly."),
'inventor0':(2.0,"You need a hole in your head!","Teasing, laughing, sweet revenge.",IN)}),
'train-brake':('/home/claude/stories/train-brake',{
'narrator0':(3.6,"This train cannot stop! That cow will not move!","Shouting in rising panic."),
'pete0':(2.8,"Relax, everyone! I have got it!","Overconfident, shouting over the wind, cheerful.",PE),
'narrator1':(3.4,"Pete runs along the roof, turning brake wheels!","Breathless, racing, like a sports commentator."),
'narrator2':(3.4,"One car. Then the next. Too slow!","Impatient, sighing, then shouting."),
'narrator3':(4.2,"So they hire more Petes! Now the Petes are in the way.","Bright great idea, then exhausted and exasperated."),
'narrator4':(4.8,"George Westinghouse has an idea. Air! One handle stops every car!","Mysterious, an excited whisper on air, then triumphant."),
'grubb0':(3.4,"Stop a train with air? Try a sneeze!","Mocking, disgusted, bursting into a snorting laugh.",GR),
'narrator5':(4.8,"It works! Until the air hose snaps... No air, no brakes!","Cheering, then dread, then full panic."),
'narrator6':(3.5,"So he flips it! Now air holds the brakes off.","A brilliant twist, thrilled, explaining clearly."),
'narrator7':(2.8,"Lose the air, and they slam on!","Building, then slamming down hard on slam on."),
'narrator8':(3.4,"Mister Grubb cuts the hose, to prove it fails.","Gossiping, amused, knowing he is about to regret it."),
'narrator9':(3.6,"The train stops! Mister Grubb does not.","Shouting, then perfectly dry."),
'grubb1':(2.6,"Ah... ah... achoo! Bless me.","A huge sneeze, then sulking and pitiful.",GR),
'narrator10':(3.0,"Now when it breaks... it stops.","Warm, satisfied, admiring, a smile on the last word.")}),
'bucket-head':('/home/claude/stories/bucket-head',{
'narrator0':(3.4,"Your gold just fell through your boat!","Shouting in shock, laughing in disbelief."),
'narrator1':(3.2,"Now it sits where nobody can breathe...","Hushed, spooky, deep under the sea."),
'crane0':(3.4,"Only a bucket head would go down there!","Sneering, superior, a nasty little laugh.",CR),
'narrator2':(2.2,"So Gus wears a bucket!","Delighted, cannot believe it."),
'narrator3':(3.6,"It holds air! Air floats... So does Gus.","Clever, then uh-oh, then deadpan."),
'narrator4':(2.6,"He adds rocks, and a long pipe!","Eager, undefeated, quick."),
'narrator5':(2.8,"But the sea squeezes his chest!","Strained, squeezed voice, struggling."),
'narrator6':(2.6,"He cannot suck air down!","Gasping, desperate, out of breath."),
'narrator7':(2.8,"So he sits under a giant bell!","Grand, silly and proud."),
'narrator8':(2.6,"Soon the air goes bad...","Queasy, holding your nose, disgusted."),
'narrator9':(3.0,"Dot sends down barrels of fresh air!","Rescue on the way, cheering."),
'narrator10':(2.8,"But Gus cannot leave the bell.","Frustrated, so close and yet so far."),
'narrator11':(3.0,"So she builds a helmet, and a pump!","Thrilled, a genius moment."),
'narrator12':(2.8,"One rule. Never bend over.","Very serious warning, slow and low."),
'narrator13':(2.4,"Gus... bends over.","Defeated sigh, of course he did."),
'narrator14':(4.4,"He tries again, very politely, and gets the gold!","Tiptoeing carefully, then exploding with joy."),
'crane1':(3.4,"That gold is mine! All of it is mine!","Greedy, screeching, triumphant villain.",CR),
'gus0':(2.4,"Your turn, bucket head!","Cheerful, teasing, sweet revenge.",GU)})}
def norm(t): return ''.join(c for c in t.lower() if c.isalnum())
OUT=[]
for slug,(d,L) in D.items():
    it=[(a[0],a[1:]) for a in L] if isinstance(L,list) else list(L.items())
    if d:
        S=json.load(open(d+'/lines.json')); S={k:S[k]['text'] for k in S}
        assert set(S)==set(k for k,_ in it),(slug,set(S)^set(k for k,_ in it))
        for k,v in it: assert norm(S[k])==norm(v[1]) or slug in('train-brake',),(slug,k,S[k],v[1])
    for k,v in it:
        o=dict(key=f'{slug}__{k}',room=v[0],text=v[1],say=v[2]+('' if len(v)>3 else B),takes=6 if v[0]<2.7 or len(v)>3 else 4)
        o.update(design=v[3]) if len(v)>3 else o.update(voice='Aiden'); OUT.append(o)
json.dump(OUT,open('/home/claude/reel-autopilot/voice/acted.json','w'),indent=1,ensure_ascii=False); print(len(OUT),sum(o['takes'] for o in OUT))
