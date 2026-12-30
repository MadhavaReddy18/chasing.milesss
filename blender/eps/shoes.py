# a pair of running shoes as still life on the trackside bench
_b=open('bench.py').read(); _b=_b[:_b.index('# folded towel')].replace("('bananas_bunch',)","('none',)").replace("bpos=(bx+.03,by+.115,zb+.001)",f"bpos={BOTTLE}")
exec(_b)
def shoe(side,M4):
    out=[]
    for k in ('Midsole','Upper','Tongue','Laces','Outsole'):
        n=f'{k}_{side}'; me=bpy.data.objects[n].data.copy(); r=REST[n].astype('f').copy(); r-=np.array([.2075 if side=='L' else -.2075,-.085,-.0362],'f'); me.vertices.foreach_set('co',r.ravel())
        if 'velocity' in me.attributes: me.attributes.remove(me.attributes['velocity'])
        me.update(); o=bpy.data.objects.new('S_'+n,me); col.objects.link(o); o.matrix_world=M4; out.append(o)
    # insole so the inside is not empty
    a=np.linspace(0,2*np.pi,40,endpoint=False); V=[(.031*np.cos(t)*(1-.12*np.sin(t)),.088+.047*np.sin(t),.0475+.002*np.sin(t)) for t in a]+[(0,.088,.0465)]; F=[(i,(i+1)%40,40) for i in range(40)]
    o=mesh('insole',V,F,MAT['Tongue'],True); o.matrix_world=M4; out.append(o); return out
