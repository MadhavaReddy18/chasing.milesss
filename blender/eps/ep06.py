exec(open('road.py').read())
ry=lambda t:-v*t
EXP=.28
br=extras(); PH=ph(S); anim_runner(0,PH); anim_extras(0,PH,v,0.,br)
if S==1:   # quick feet, low, from behind
    road_scene(); C=camera(70)
    cam_anim(C,lambda t:((ez(t,-1.15,-.85),ry(t)+ez(t,3.0,2.7),ez(t,.20,.26)),(.02,ry(t)-.05,ez(t,.58,.56)),(0,ry(t)+.1,.4)))
elif S==2: # the whole runner, from the road side
    road_scene(); C=camera(50)
    cam_anim(C,lambda t:((ez(t,-4.1,-3.7),ry(t)+ez(t,2.6,2.1),ez(t,1.0,1.2)),(.05,ry(t)-.05,1.22),(0,ry(t),1.1)))
elif S==3: # headband, sleeves and bracelet, close
    road_scene(); C=camera(85)
    cam_anim(C,lambda t:((ez(t,-2.3,-1.9),ry(t)+ez(t,2.7,3.0),ez(t,1.5,1.62)),(.0,ry(t)-.05,ez(t,1.52,1.50)),(0,ry(t),1.4)))
elif S==4: # short steps, side on
    road_scene(); C=camera(75)
    cam_anim(C,lambda t:((ez(t,-3.6,-3.3),ry(t)+ez(t,.35,.55),ez(t,.40,.48)),(0,ry(t)-.03,ez(t,.60,.58)),(0,ry(t),.5)))
elif S==5: # down the road
    road_scene(); C=camera(50)
    cam_anim(C,lambda t:((ez(t,-.9,-.5),ry(t)+ez(t,5.2,6.2),ez(t,1.9,2.5)),(-.05,ry(t)-.1,ez(t,1.20,1.14)),(0,ry(t),1.)))
elif S==6: # he runs on, the camera stays
    road_scene(y1=-130); C=camera(60); y6=1.2
    cam_anim(C,lambda t:((ez(t,-.75,-.9),4.6,ez(t,1.15,1.5)),(ez(t,.0,-.05),ry(t)-1.,ez(t,1.15,1.3)),(0,ry(t),1.)))
