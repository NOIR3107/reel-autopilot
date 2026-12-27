"""acted_lines.py <lines.json> <out dir>: speak lines with acting directions (Qwen3-TTS, Apache 2.0).
lines.json: [{"key","text","say": how to act it,"voice": preset speaker such as Aiden or Ryan, or "design": who is speaking,"takes": 3}]"""
import sys,json,os,time,torch,soundfile as sf
from qwen_tts import Qwen3TTSModel
L=json.load(open(sys.argv[1])); O=sys.argv[2]; os.makedirs(O,exist_ok=True)
for kind,name in(('voice','CustomVoice'),('design','VoiceDesign')):
    J=[l for l in L if kind in l]
    if not J: continue
    m=Qwen3TTSModel.from_pretrained(f'Qwen/Qwen3-TTS-12Hz-1.7B-{name}',device_map='cpu',dtype=torch.float32)
    for l in J:
        for k in range(l.get('takes',3)):
            torch.manual_seed(100+k); t=time.time()
            w,sr=m.generate_custom_voice(text=l['text'],language='English',speaker=l['voice'],instruct=l['say']) if kind=='voice' else m.generate_voice_design(text=l['text'],language='English',instruct=l['design']+' '+l['say'])
            sf.write(f"{O}/{l['key']}_{k}.wav",w[0],sr); print(l['key'],k,'%.1fs of sound in %.0fs'%(len(w[0])/sr,time.time()-t),flush=True)
    del m
