if S==1:
    ground((3,-22),True,(3.2,7)); stand(20,-80); put=trees(); 
    for i in range(14): put(1,rng.uniform(-60,-45),-10-12*i,1.3)
    PH=20; anim_runner(1.5,PH); C=camera(70)
    ry=lambda t:1.5-v*t
    cam_anim(C,lambda t:((ez(t,3.0,2.5),ry(t)-ez(t,1.6,1.1),ez(t,.20,.15)),(0,ry(t)+.08,ez(t,.30,.25)),(0.12,ry(t)-.05,.12)))
elif S==2:
    ground((2,-34),True,(3.2,10)); stand(20,-130); put=trees()
    for i in range(16): put(i%2,rng.uniform(6,40),-80-6*i,1.9)
    for i in range(16): put(1,-9-rng.uniform(1,9),-120-5*i,1.5)
    PH=74; anim_runner(0,PH); C=camera(50); ry=lambda t:-v*t
    cam_anim(C,lambda t:((1.15,ry(t)+6.6,ez(t,.75,2.1)),(-.55,ry(t),ez(t,1.15,1.05)),(0,ry(t)+.05,1.1)))
elif S==3:
    ground((2,-30),False); stand(20,-120); put=trees(); towers()
    for i in range(16): put(i%2,rng.uniform(-70,-45),-20-10*i,1.4)
    PH=37; anim_runner(0,PH); C=camera(85); ry=lambda t:-v*t
    cam_anim(C,lambda t:((ez(t,1.9,2.35),ry(t)+ez(t,3.0,2.65),1.52),(-.03,ry(t)-.05,1.36),(.05,ry(t)+.08,1.4)))
elif S==4:
    ground((8,-30),True,(3.2,6)); 
    PH=0; anim_runner(0,PH); C=camera(50); ry=lambda t:-v*t
    cam_anim(C,lambda t:((ez(t,-3.6,-2.9),ry(t)+ez(t,5.4,5.0),ez(t,3.9,4.2)),(-.78,ry(t)+.55,0.35),(-.6,ry(t)+.7,.1)))
elif S==5:
    exec(open('bench.py').read())
elif S==6:
    ground((4,-40),True,(3.2,12)); put=trees(); towers()
    for i in range(60): put(i%2,rng.uniform(6,80),-80-rng.uniform(0,50),2.1-.3*(i%2))
    PH=17; anim_runner(0,PH); C=camera(65); ry=lambda t:-v*t
    cam_anim(C,lambda t:((-1.9,ry(t)+ez(t,8.2,6.6),ez(t,.62,.8)),(.35,ry(t),1.12),(0,ry(t),1.1)))
