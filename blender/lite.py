# cheaper plants: same picture textures and cut-out, but plain diffuse plus a little light through the leaf
def lite_plants():
    done=[]
    for m in {x for o in PLANTS for x in o.data.materials if x}:
        t=m.node_tree; im=[q for q in t.nodes if q.type=='TEX_IMAGE' and q.image]; nm=lambda q:(q.image.name+q.image.filepath).lower()
        c=[q for q in im if 'diff' in nm(q) or '_col' in nm(q)]; a=[q for q in im if 'alpha' in nm(q) or 'opac' in nm(q) or 'mask' in nm(q)]; out=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL')
        if not c: done.append((m.name,'kept',[q.image.name for q in im])); continue
        d=t.nodes.new('ShaderNodeBsdfDiffuse'); t.links.new(c[0].outputs[0],d.inputs[0]); sh=d.outputs[0]
        if a:
            tr=t.nodes.new('ShaderNodeBsdfTranslucent'); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.38; t.links.new(c[0].outputs[0],tr.inputs[0]); t.links.new(d.outputs[0],mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2])
            tp=t.nodes.new('ShaderNodeBsdfTransparent'); m2=t.nodes.new('ShaderNodeMixShader'); g=t.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.4; t.links.new(a[0].outputs[0],g.inputs[0]); t.links.new(g.outputs[0],m2.inputs[0]); t.links.new(tp.outputs[0],m2.inputs[1]); t.links.new(mx.outputs[0],m2.inputs[2]); sh=m2.outputs[0]
        for i in ('Surface','Displacement'):
            for l in list(out.inputs[i].links): t.links.remove(l)
        t.links.new(sh,out.inputs['Surface']); done.append((m.name,'leaf' if a else 'solid'))
    print('lite',done)
