"""Poly Haven (CC0) files for the roadside reels."""
import json,os,urllib.request,concurrent.futures as cf
R='/home/claude/assets/'; UA={'User-Agent':'chasing-miles-reels/1.0'}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=200).read(); files=lambda i:json.loads(g(f'https://api.polyhaven.com/files/{i}')); jobs=[]
for h in ['syferfontein_18d_clear_puresky','kloofendal_43d_clear_puresky']: jobs.append((files(h)['hdri']['2k']['hdr']['url'],f'hdri/{h}.hdr'))
for i in ['asphalt_04','dry_decay_leaves','dirt','concrete_pavement']:
    f=files(i)
    for k in ['Diffuse','Rough','Displacement']:
        if k in f: d=f[k].get('2k',f[k].get('1k')); e='jpg' if 'jpg' in d else 'png'; jobs.append((d[e]['url'],f'tex/{i}/{k}.{e}'))
for i in ['shrub_02','shrub_03','searsia_lucida','searsia_burchellii','jacaranda_tree','island_tree_01','dry_branches_medium_01']:
    b=files(i)['blend']; r='1k' if '1k' in b else '2k'; b=b[r]['blend']; jobs.append((b['url'],f'mod/{i}/{i}.blend')); jobs+=[(v['url'],f'mod/{i}/{p}') for p,v in b.get('include',{}).items()]
def dl(j):
    p=R+j[1]
    if os.path.exists(p) and os.path.getsize(p)>0: return
    os.makedirs(os.path.dirname(p),exist_ok=True); d=g(j[0]); open(p,'wb').write(d)
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(dl,jobs))
print(len(jobs),'files')
