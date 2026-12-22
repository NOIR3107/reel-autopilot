"""Plain gain to -14 LUFS with a peak limiter (no automatic levelling, which would pull the music back up). master.py <ep..>"""
import sys, re, subprocess
lufs = lambda f: [float(re.findall(p, subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1]) for p in (r'I:\s+(-?[\d.]+) LUFS', r'Peak:\s+(-?[\d.]+)')]
for e in sys.argv[1:]:
    g = -14 - lufs(f'mix{e}.wav')[0]
    for _ in range(3): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'mix{e}.wav', '-af', f'volume={g}dB,alimiter=limit=.79:attack=3:release=60:level=0', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', f'mix{e}.m4a'], check=True); i, p = lufs(f'mix{e}.m4a'); g += -14 - i
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'mix{e}.m4a', '-ar', '16000', '-ac', '1', f'final{e}.wav'], check=True); print(e, f'{i:.1f} LUFS, peak {p:.1f} dB')
