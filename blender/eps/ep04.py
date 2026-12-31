ry=lambda t:-v*t
if S==1:   # knees rise into the low sun, camera at knee height
    ground((3,-20),True,(3.2,7)); put=trees(); X0=0.
    for i in range(60): put(i%2,rng.uniform(26,75),rng.uniform(-85,-12),2.0)
    PH=ph(1); anim_runner(0,PH); C=camera(70)
    cam_anim(C,lambda t:((-ez(t,2.45,2.2),ez(t,1.80,1.45),ez(t,.34,.40)),(-.02,-.13,ez(t,.61,.60)),(-.1,-.1,.75)))
elif S==2: # brisk walk past the trees
    ground((3,-34),True,(3.2,12)); put=trees(); towers()
    for i in range(60): put(i%2,rng.uniform(34,85),rng.uniform(-120,-15),2.0)
    PH=ph(2); anim_runner(0,PH); C=camera(50)
    cam_anim(C,lambda t:((ez(t,-4.7,-4.2),ry(t)+ez(t,2.2,3.0),ez(t,.85,1.05)),(.05,ry(t)-.1,1.16),(0,ry(t),1.1)))
elif S==3: # knee lifts, whole body, from behind and the side
    ground((3,-34),True,(3.2,12)); put=trees()
    for i in range(70): put(i%2,rng.uniform(32,85),rng.uniform(-115,-8),2.1)
    PH=ph(3); anim_runner(0,PH); C=camera(50)
    cam_anim(C,lambda t:((ez(t,-3.9,-3.3),ez(t,2.5,3.0),ez(t,.8,1.0)),(0,-.1,1.12),(0,-.1,1.1)))
elif S==4: # leg swings, hand on the infield railing
    ground((3,-30),True,(3.2,10)); put=trees()
    for i in range(70): put(i%2,rng.uniform(24,80),rng.uniform(-90,-4),2.0)
    X0=2.62; m_=Matrix(CY['_fore'][0].tolist()); L_=bpy.data.armatures[0].bones['LeftForeArm'].length if bpy.data.armatures else .25
    d=m_.to_3x3()@Vector((0,1,0)); d.normalize(); w_=m_.translation+d*L_; g_=w_+d*.085; print('wrist',w_[:],'grip',g_[:]); xr,zr=X0+g_.x,g_.z-.004
    pm=m_paint('RailP','c9ccd0','aeb3b8',(.28,.5),.0,.5,.0004,6)
    r_=.021
    for z_ in (zr,zr-.47): tube('Rail',[(xr,30,z_),(xr,-60,z_)],r_ if z_==zr else .016,pm,24)
    for k in range(-30,16):
        y_=k*2.0-.95; tube('Post',[(xr,y_,-.02),(xr,y_,zr)],.021,pm,20); box('Foot',(xr,y_,.004),(.11,.11,.012),pm,.002)
    PH=ph(4); anim_runner(0,PH,x0=X0); C=camera(50)
    cam_anim(C,lambda t:((X0-ez(t,2.7,2.2),ez(t,3.2,3.6),ez(t,.95,1.15)),(X0+.10,-.03,1.12),(X0-.1,0,1.0)))
elif S==5: # small knee bends, side on, stand behind
    ground((3,-26),False); stand(25,-90)
    PH=ph(5); anim_runner(0,PH); C=camera(60)
    cam_anim(C,lambda t:((ez(t,4.5,4.1),ez(t,1.2,.7),ez(t,.75,.9)),(0,-.16,1.12),(.05,-.1,1.1)))
elif S==6: # first easy steps, from behind into the sun
    ground((3,-40),True,(3.2,12)); stand(20,-130); put=trees()
    for i in range(60): put(i%2,rng.uniform(-6,70),-140-rng.uniform(0,40),2.2)
    PH=ph(6); anim_runner(0,PH); C=camera(60)
    cam_anim(C,lambda t:((ez(t,1.5,.9),ry(t)+ez(t,4.9,6.4),ez(t,.35,.8)),(-.25,ry(t),1.18),(0,ry(t),1.05)))
