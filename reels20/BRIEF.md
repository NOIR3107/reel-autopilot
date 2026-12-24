# One reel story (Instagram, 9:16, about 50 seconds)
You write ONE story and shot list. Another person animates it: flat 2D ink cartoon characters (big white heads, thick outlines, thin black limbs, detailed hats and clothes) inside a photo-real 3D world. Everything moves, in every shot.

## Story rules
- Start with the PROBLEM, already happening, in the first second (something breaking, falling, chasing, flooding). Then solve it step by step: every fix creates the next, funnier or scarier problem. 4 to 6 fixes.
- The opening must hold a stranger who is scrolling for 5 seconds: movement and a loud event before 2 s, a question in their head, no backstory, no "did you know", no names or dates first.
- Give a rival or doubter who mocks the idea, and make the insult come back to him at the end. One visual gag in every shot.
- End with one short line worth repeating, that loops back to the first shot.
- Narrator: calm, dry American voice. Very simple words, short sentences, present tense. A 12 year old outside the US must get every line. 105 to 130 words in total, including character lines. No dashes as punctuation, no hype words.
- Cast: 2 to 4 characters with strong silhouettes (hat, hair, clothes, one prop). Global/Western setting that fits the story; no Indian cast.
- Nobody is shown dying or bleeding. Accidents are cartoon ones: soot, soaked, stuck, flattened hat.
- Real story: it must be true. Check every claim with at most 3 WebSearch calls (mode standard) and at most 1 WebFetch. Do not use Firecrawl tools or any other tool that costs credits. Drop or soften what you cannot confirm. Real people never say invented lines: put jokes in the mouths of invented characters, or quote only a documented short line.
- If the real facts are thin, write it as a made-up story, set "true_story": false and never call it true.

## Shots
9 to 12 shots. Each: seconds, place, camera, what moves, who does what, gag, main sounds. Simple enough to build in Blender: prefer ONE main place with 1 or 2 extra sets, reuse props, no crowds over 10, water at most in 2 shots.

## Output
Write exactly one JSON file at the path you were given (valid JSON, UTF-8), nothing else on disk:
{"n":1,"slug":"","title":"","one_line":"what happens, under 20 words","true_story":true,"hook_line":"first spoken line","lines":[{"who":"narrator","text":""}],"words":0,"cast":[{"name":"","look":""}],"shots":[{"s":4.0,"place":"","camera":"","moves":"","action":"","gag":"","sound":"","lines":[0]}],"facts":[{"claim":"","source":"url"}],"unsure":[""],"made_up":["invented parts"],"caption":"Instagram caption, max 60 words, honest about what is invented","hashtags":["max 5"],"build_risk":"hardest thing to animate"}
Before you finish: run `python3 -m json.tool <file>`, count the words, and read the opening as a bored stranger; rewrite it if you would scroll. Reply with only: slug, hook line, one_line.
