"""Downloads the Poly Haven (CC0) skies, textures and models used in the reels."""
import json,os,urllib.request,concurrent.futures as cf
R='/home/claude/assets/'; UA={'User-Agent':'chasing-miles-reels/1.0'}
def g(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
def files(i): return json.loads(g(f'https://api.polyhaven.com/files/{i}'))
jobs=[(files('kloppenheim_06_puresky')['hdri']['2k']['hdr']['url'],'hdri/kloppenheim_06_puresky.hdr')]
for i in ['rubberized_track','sparse_grass','leafy_grass','box_profile_metal_sheet','bi_stretch','waffle_pique_cotton','concrete_floor_worn_001','terry_cloth']:
    f=files(i)
    for k in ['Diffuse','nor_gl','Rough','AO','Displacement']:
        if k in f:
            r='4k' if i=='rubberized_track' and k in('Diffuse','Displacement') else '2k'; d=f[k].get(r,f[k].get('1k')); e='jpg' if 'jpg' in d else 'png'; jobs.append((d[e]['url'],f'tex/{i}/{k}.{e}'))
for i in ['bananas','painted_wooden_bench','grass_bermuda_01','island_tree_02','tree_small_02','digital_wrist_watch']:
    b=files(i)['blend']; b=b['1k' if '1k' in b else '2k']['blend']; jobs.append((b['url'],f'mod/{i}/{i}.blend')); jobs+=[(v['url'],f'mod/{i}/{p}') for p,v in b.get('include',{}).items()]
def dl(j):
    p=R+j[1]; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(g(j[0]))
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(dl,jobs))
print(len(jobs),'files')
