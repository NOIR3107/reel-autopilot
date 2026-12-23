"""Read-only: every reel's stats plus its first 4 seconds (small), for calibrating the hook meter."""
import os,json,subprocess,urllib.request,urllib.parse
G='https://graph.instagram.com/v23.0'
def get(p,**q):
    try:return json.load(urllib.request.urlopen((p if p.startswith('http') else G+p+'?'+urllib.parse.urlencode(q)),timeout=60))
    except urllib.error.HTTPError as e:return {'error':json.loads(e.read() or b'{}').get('error',{}).get('message','')[:160]}
M=['views','reach','likes','comments','shares','saved','ig_reels_avg_watch_time','ig_reels_video_view_total_time','reels_skip_rate','total_interactions']
os.makedirs('hk',exist_ok=True);out=[];errs=set()
for acc in ('IG_TOKEN','IG_TOKEN_2'):
    tok=os.environ.get(acc)
    if not tok:continue
    r=get('/me/media',fields='id,caption,media_product_type,media_url,timestamp,permalink',limit=50,access_token=tok);items=[]
    while True:
        if 'error' in r:errs.add(acc+' list '+r['error'])
        items+=r.get('data',[]);n=r.get('paging',{}).get('next')
        if not n or len(items)>=150:break
        r=get(n)
    for m in items:
        if m.get('media_product_type')!='REELS':continue
        s={}
        for k in M:
            d=get(f"/{m['id']}/insights",metric=k,access_token=tok)
            if 'error' in d:errs.add(k+': '+d['error']);continue
            for x in d['data']:s[x['name']]=(x.get('values') or [{}])[0].get('value',x.get('total_value',{}).get('value'))
        u=m.pop('media_url',None)
        if u:
            p=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',u],capture_output=True,text=True);m['sec']=p.stdout.strip()
            subprocess.run(['ffmpeg','-v','error','-y','-t','4','-i',u,'-vf','scale=270:-2,fps=30','-crf','26','-c:a','aac',f"hk/{m['id']}.mp4"])
        out.append({**m,'acc':acc,'stats':s})
json.dump({'reels':out,'errors':sorted(errs)},open('hk/reels.json','w'));print(len(out),'reels')

