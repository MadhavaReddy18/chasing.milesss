ry=lambda t:-v*t
def T4(x,y,z,rz,rx=0.,ry_=0.): return Matrix.Translation((x,y,z))@Euler((rx,ry_,rz)).to_matrix().to_4x4()
if S==1:   # low, from the outside lane, shoes run past the light
    ground((3,-24),True,(3.2,8)); put=trees()
    for i in range(60): put(i%2,rng.uniform(30,80),rng.uniform(-110,-5),2.0)
    PH=ph(1); anim_runner(0,PH); C=camera(70)
    cam_anim(C,lambda t:((-ez(t,2.7,2.2),ry(t)-ez(t,1.3,.9),ez(t,.16,.13)),(0,ry(t)+.05,ez(t,.27,.22)),(-.1,ry(t)-.02,.12)))
elif S in (2,3):
    BOTTLE='(bx+.17,by+.17,zb+.001)' if S==2 else '(bx+.2,by+.26,zb+.001)'
    exec(open('eps/shoes.py').read()); fl.energy=30
    # toes point to the camera side, pair slightly splayed
    shoe('L',T4(bx-.01,by-.075,zb+.0006,math.radians(-90+24))); shoe('R',T4(bx+.03,by+.065,zb+.0006,math.radians(-90+38)))
    PH=ph(S); anim_runner(by+v*(2.3 if S==2 else 9),PH); C=camera(85)
    if S==2: cam_anim(C,lambda t:((bx-1.42,by+ez(t,-.34,-.06),zb+ez(t,.36,.30)),(bx,by-.005,zb+.085),(bx-.08,by-.08,zb+.06)))
    else: cam_anim(C,lambda t:((bx-ez(t,.80,.70),by-ez(t,.36,.20),zb+ez(t,.17,.21)),(bx-.075,by-.085,zb+.062),(bx-.125,by-.11,zb+.045)))
elif S==4: # evening walk towards the low sun
    ground((3,-40),True,(3.2,12)); stand(20,-130); put=trees()
    for i in range(50): put(i%2,rng.uniform(-6,60),-140-rng.uniform(0,40),2.2)
    PH=ph(4); anim_runner(0,PH); C=camera(70)
    cam_anim(C,lambda t:((ez(t,1.0,.6),ry(t)+ez(t,3.6,3.0),ez(t,.30,.42)),(-.05,ry(t),.50),(0,ry(t)+.15,.3)))
elif S==5: # soles from behind, very low
    ground((3,-30),True,(3.2,8)); put=trees()
    for i in range(60): put(i%2,rng.uniform(4,80),-85-rng.uniform(0,40),2.1)
    PH=ph(5); anim_runner(0,PH); C=camera(85)
    cam_anim(C,lambda t:((ez(t,-.7,-.35),ry(t)+ez(t,3.5,3.0),ez(t,.22,.30)),(.02,ry(t)+.1,.42),(0,ry(t)+.32,.35)))
elif S==6: # wide, whole runner, camera drifts across
    ground((3,-40),True,(3.2,12)); put=trees(); towers()
    for i in range(70): put(i%2,rng.uniform(30,95),rng.uniform(-130,-25),2.1)
    PH=ph(6); anim_runner(0,PH); C=camera(50)
    cam_anim(C,lambda t:((ez(t,-3.4,-2.6),ry(t)+ez(t,5.6,6.4),ez(t,1.0,1.5)),(.3,ry(t),1.15),(0,ry(t),1.1)))
