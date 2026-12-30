ry=lambda t:-v*t
if S==1:   # front, shoe level, camera backs away in front of him
    ground((6,-22),True,(3.2,6)); stand(30,-60)
    PH=ph(1); anim_runner(0,PH); C=camera(70)
    cam_anim(C,lambda t:((ez(t,.95,.55),ry(t)-ez(t,3.5,2.9),ez(t,.16,.22)),(.02,ry(t),ez(t,.36,.40)),(0,ry(t)-.25,.2)))
elif S==2: # full body from the outside lane, infield and city behind
    ground((3,-34),True,(3.2,12)); put=trees(); towers()
    for i in range(60): put(i%2,rng.uniform(38,85),rng.uniform(-125,-20),2.0)
    PH=ph(2); anim_runner(0,PH); C=camera(50)
    cam_anim(C,lambda t:((-4.6,ry(t)+ez(t,3.9,3.1),ez(t,1.0,1.25)),(.0,ry(t)-.1,1.12),(0,ry(t),1.1)))
elif S==3: # side on, chest to knee, stand behind
    ground((3,-26),False); stand(25,-90)
    PH=ph(3); anim_runner(0,PH); C=camera(85)
    cam_anim(C,lambda t:((ez(t,3.6,3.2),ry(t)+ez(t,-.6,.2),.95),(0,ry(t)-.14,.80),(.12,ry(t),1.0)))
elif S==4: # drone view, long shadow
    ground((8,-24),True,(3.2,6))
    PH=ph(4); anim_runner(0,PH); C=camera(50)
    cam_anim(C,lambda t:((ez(t,-1.6,-.9),ry(t)+ez(t,2.2,1.5),ez(t,6.6,6.0)),(-.62,ry(t)+.62,0.),(-.2,ry(t)+.1,.9)))
elif S==5:
    exec(open('eps/watch.py').read())
elif S==6: # low from behind, stand on the right, long lens
    ground((3,-40),True,(3.2,10)); stand(20,-130); put=trees()
    for i in range(50): put(i%2,rng.uniform(-6,60),-140-rng.uniform(0,40),2.2)
    PH=ph(6); anim_runner(0,PH); C=camera(60)
    cam_anim(C,lambda t:((1.75,ry(t)+ez(t,5.6,6.8),ez(t,.28,.42)),(-.12,ry(t),1.22),(0,ry(t),1.)))
