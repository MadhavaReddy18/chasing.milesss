import cv2,math
def prev(shots,out,hide=(),res=(560,560),spp=12):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=res
    cam=bpy.data.objects.get('pc') or bpy.data.objects.new('pc',bpy.data.cameras.new('pc'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera=cam
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[1].default_value=.8; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.9,1,1)
    if 'pl' not in bpy.data.objects:
        l=bpy.data.objects.new('pl',bpy.data.lights.new('pl','SUN')); l.data.energy=3; l.rotation_euler=(.7,.5,0); sc.collection.objects.link(l)
    r=[]
    for (loc,tgt,scale) in shots:
        cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=scale
        sc.render.filepath='/tmp/p.png'; bpy.ops.render.render(write_still=True); r.append(cv2.imread('/tmp/p.png'))
    cv2.imwrite(out,np.hstack(r))
if __name__=='__main__' and 'SKIP' not in globals():
    prev([((3,1,.95),(0,0,.95),2),((1.2,3,1.2),(0,0,.95),2),((1,-.6,.45),(.2,-.08,.04),.42),((1.2,.9,-.5),(.2,-.08,.02),.42)],'char.jpg')
