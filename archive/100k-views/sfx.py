"""Effects only (no homemade beat) from sound.py -> sfx_reel.wav / sfx_story.wav"""
import sys, re; src = open('sound.py').read()
src = re.sub(r"def music\(a, z, lvl, st=0\):\n", "def music(a, z, lvl, st=0):\n    return\n", src)
src = src.replace("m.L += b.L * dk; m.R += b.R * dk; ", "").replace("kk(at, .45) if q < 7 else None;", "").replace("np.tanh(m.L / pk * 1.9) * .8", "m.L / pk * .8").replace("np.tanh(m.R / pk * 1.9) * .8", "m.R / pk * .8").replace("f'{S}.wav'", "f'sfx_{S}.wav'")
exec(compile(src, 'sfx', 'exec'))
