exec(open('eps/duo.py').read())
ry=lambda t:-v*t; Y0_=0.
if S==1:   # two friends from behind, stand on the right
    ground((3,-36),True,(3.2,9)); stand(20,-130); put=trees()
    for i in range(50): put(i%2,rng.uniform(-6,60),-140-rng.uniform(0,40),2.2)
    PH=ph(1); anim_runner(0,PH); duo(-1.12,.18,38); C=camera(50)
    cam_anim(C,lambda t:((ez(t,.75,.35),ry(t)+ez(t,7.6,6.7),ez(t,1.25,1.0)),(-.62,ry(t),1.18),(-.4,ry(t)+.1,1.1)))
elif S==2: # shoulders, between the two
    ground((3,-30),False); stand(20,-120); put=trees()
    PH=ph(2); anim_runner(0,PH); duo(-1.05,-.30,40); C=camera(85)
    cam_anim(C,lambda t:((ez(t,1.55,1.95),ry(t)+ez(t,3.9,3.6),1.55),(-.40,ry(t)-.1,1.30),(.05,ry(t)+.05,1.4)))
elif S==3: # wide, across the infield
    ground((4,-34),True,(3.2,12)); put=trees(); towers()
    for i in range(60): put(i%2,rng.uniform(38,85),rng.uniform(-125,-20),2.0)
    PH=ph(3); anim_runner(0,PH); duo(-1.15,.25,36); C=camera(50)
    cam_anim(C,lambda t:((-6.2,ry(t)+ez(t,2.6,3.6),ez(t,1.15,.95)),(-.45,ry(t)-.05,1.12),(-.6,ry(t),1.1)))
elif S==4: # feet slow to a walk
    ground((4,-20),True,(3.2,6)); stand(20,-70)
    PH=ph(4); anim_runner(0,PH); C=camera(70)
    cam_anim(C,lambda t:((ez(t,2.9,2.5),ry(t)+ez(t,1.5,1.1),ez(t,.24,.18)),(0,ry(t)-.05,ez(t,.34,.28)),(.12,ry(t),.12)))
elif S==5: # tighter, from the other side
    WATCHCAM=lambda t:((bx-ez(t,.66,.56),by-ez(t,.30,.20),zb+ez(t,.10,.13)),(bx-.075,by+.012,zb+.055))
    exec(open('eps/watch.py').read())
elif S==6: # high rear view, two long shadows
    ground((8,-40),True,(3.2,8)); put=trees()
    for i in range(70): put(i%2,rng.uniform(4,95),-85-rng.uniform(0,30),2.1)
    PH=ph(6); anim_runner(0,PH); duo(-1.2,.1,42); C=camera(50)
    cam_anim(C,lambda t:((ez(t,-3.2,-2.6),ry(t)+ez(t,8.4,9.2),ez(t,3.6,4.4)),(-.75,ry(t)+.2,.9),(-.5,ry(t),1.)))
