# a second runner beside the first: own clothes, skin tone and stride timing
def duo(dx,dy,dph,shirt='c2563f',shorts='23324a'):
    global set_phase
    m2=dict(Shirt=fabric('Shirt2',shirt,'waffle_pique_cotton',True,.28),Shorts=fabric('Shorts2',shorts,'bi_stretch',False,.26)); sk=MAT['Body'].copy(); sk.name='Skin2'
    for n in sk.node_tree.nodes:      # slightly deeper skin tone
        if n.type=='BSDF_PRINCIPLED':
            l=n.inputs['Base Color'].links[0].from_socket; g=sk.node_tree.nodes.new('ShaderNodeHueSaturation'); g.inputs['Value'].default_value=.72; sk.node_tree.links.new(l,g.inputs['Color']); sk.node_tree.links.new(g.outputs[0],n.inputs['Base Color'])
    m2['Body']=sk; two={}
    for n in CHAR:
        o=bpy.data.objects[n]; me=o.data.copy(); q=bpy.data.objects.new(n+'_2',me); col.objects.link(q); two[n]=me
        k=n.split('_')[0]
        if k in m2: me.materials.clear(); me.materials.append(m2[k])
        for f in range(-1,NF+2,NF+2): q.location=(dx,Y0_-SPEED*f/FPS+dy,0); q.keyframe_insert('location',frame=f)
    h=bpy.data.objects['Hair']; h2=bpy.data.objects.new('Hair_2',h.data); col.objects.link(h2); rh=Matrix(np.load('rest_head.npy').tolist()).inverted(); h2.rotation_mode='QUATERNION'; lq=None
    for f in range(-1,NF+2):
        t=f/FPS; l,q,s_=(Matrix.Translation((dx,Y0_-SPEED*t+dy,0))@bone_at('_head',t,PH+dph)@rh).decompose()
        if lq and lq.dot(q)<0: q.negate()
        lq=q.copy(); h2.location=l; h2.rotation_quaternion=q; h2.keyframe_insert('location',frame=f); h2.keyframe_insert('rotation_quaternion',frame=f)
    lin(); one=set_phase
    def both(t,ph0=0.):
        one(t,ph0); ph_=(ph0+dph+t*120)%T; i=int(ph_); f=ph_-i; j=(i+1)%T
        for n,me in two.items(): me.vertices.foreach_set('co',(CY[n][i]*(1-f)+CY[n][j]*f).ravel()); me.attributes['velocity'].data.foreach_set('vector',(VEL[n][i]*(1-f)+VEL[n][j]*f).ravel()); me.update()
    set_phase=both
