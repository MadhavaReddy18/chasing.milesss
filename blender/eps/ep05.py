ry=lambda t:-v*t
def guide(xf):      # where the hips, the ground under them and the shoes are in the picture, for the guide lines
    from bpy_extras.object_utils import world_to_camera_view as wc
    sc.render.resolution_x,sc.render.resolution_y=576,1024; R_=REST['Shorts']; top=R_[:,2]>R_[:,2].max()-.05; G=[]
    for f in range(NF):
        t=f/FPS; sc.frame_set(f); p_=(PH+t*120)%T; i=int(p_); hip=CY['Shorts'][i][top].mean(0); y=ry(t); o={}
        bpy.context.view_layer.update(); pr=lambda a:[round(q,5) for q in wc(sc,sc.camera,Vector(a))[:2]]
        o['hip']=pr((xf,y+hip[1],hip[2]-.06)); o['gnd']=pr((xf,y+hip[1],0))
        for s_ in 'LR': z=CY['Outsole_'+s_][i]; o[s_]=pr((xf,y+z[:,1].mean(),0))+[round(float(z[:,2].min()),4),round(float(hip[1]-z[:,1].mean()),4)]
        G.append(o)
    json.dump(G,open(f'eps/ep05_g{S}.json','w'))
if S==1:   # slow motion, the shoe meets the track
    ground((3,-16),False); stand(25,-70)
    PH=ph(1); anim_runner(0,PH); C=camera(85)
    cam_anim(C,lambda t:((ez(t,2.15,1.85),ry(t)-ez(t,1.35,1.05),ez(t,.15,.19)),(0,ry(t)-ez(t,.05,.07),ez(t,.34,.31)),(.08,ry(t)-.15,.2)))
elif S in(2,3): # same camera for the wrong and the good landing
    ground((3,-22),False); stand(25,-80)
    PH=ph(S); anim_runner(0,PH); C=camera(60)
    cam_anim(C,lambda t:((ez(t,5.45,5.25),ry(t)-.10,ez(t,.92,.94)),(0,ry(t)-.10,ez(t,1.29,1.28)),(.1,ry(t),1.)))
    guide(0.)
elif S in(4,7): # two close views: heel first, midfoot first
    ground((3,-22),False); stand(25,-80)
    PH=ph(4); anim_runner(0,PH); C=camera(85)
    cam_anim(C,lambda t:((ez(t,2.75,2.6),ry(t)-.30,.24),(0,ry(t)-.14,.40),(.1,ry(t)-.1,.2)))
elif S==5: # short quick steps, from the front
    ground((6,-30),True,(3.2,7)); stand(30,-70)
    PH=ph(5); anim_runner(0,PH); C=camera(85)
    cam_anim(C,lambda t:((ez(t,1.25,.85),ry(t)-ez(t,3.6,3.25),ez(t,.24,.30)),(-.03,ry(t),ez(t,.66,.64)),(0,ry(t)-.15,.45)))
elif S==6: # easy and relaxed, long shadow
    ground((8,-40),True,(3.2,9)); put=trees()
    for i in range(80): put(i%2,rng.uniform(4,95),-85-rng.uniform(0,35),2.1)
    PH=ph(6); anim_runner(0,PH); C=camera(50)
    cam_anim(C,lambda t:((ez(t,-1.5,-1.1),ry(t)+ez(t,4.5,5.3),ez(t,1.5,1.9)),(-.12,ry(t)-.1,1.12),(0,ry(t),1.)))
