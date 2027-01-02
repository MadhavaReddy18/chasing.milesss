# clear morning sky; its own low sun lights the runner from behind, so no extra lamp is needed
HDRI='syferfontein_18d_clear_puresky'
exec(open('outfit_me.py').read())
def key(): return None
_world=world
def world(strength=.5):
    _world(.60); t=sc.world.node_tree; bg=next(n for n in t.nodes if n.type=='BACKGROUND'); lp=t.nodes.new('ShaderNodeLightPath'); m=t.nodes.new('ShaderNodeMapRange'); m.inputs[3].default_value=.60; m.inputs[4].default_value=1.15; t.links.new(lp.outputs['Is Camera Ray'],m.inputs[0]); t.links.new(m.outputs[0],bg.inputs[1])
