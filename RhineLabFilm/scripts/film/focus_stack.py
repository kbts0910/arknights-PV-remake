"""A contact print, a soft projected legend and an in-focus specimen.
The three paths are composited as premultiplied images in the .blend.
The Edit layer keeps the complete model visible in a single 3D view.
"""
def split_optics(tiers):
    r.film_transparent=True
    r.use_persistent_data=False
    r.image_settings.color_mode='RGB'
    s['optical_composite']=True
    s.use_nodes=True
    tree=s.node_tree
    tree.nodes.clear()
    lens_groups=[]
    used=set()
    for title,radius,roots in tiers:
        layer=collection(title)
        for item in roots:
            for part in layers(item):
                if part in used:continue
                used.add(part)
                for origin in list(part.users_collection):origin.objects.unlink(part)
                layer.objects.link(part)
        lens_groups.append((layer,radius))
    work=s.view_layers[0]
    work.name='Edit'
    work.use=False
    all_groups=[c for c,d in lens_groups]
    def comp(kind,xy,title):
        n=tree.nodes.new('CompositorNode'+kind)
        n.location=xy;n.label=title
        return n
    out=None
    for j,(tier,radius) in enumerate([(None,0)]+lens_groups):
        y=400-j*395
        name=tier.name if tier else 'Dossier'
        view=s.view_layers.new(name)
        for child in list(view.layer_collection.children):
            if child.name.startswith('00 '):continue
            child.exclude=(child.collection!=tier) if tier else (child.collection in all_groups)
        layer=comp('RLayers',(-960,y),name)
        layer.layer=name
        stamp=layer.outputs['Image']
        if radius:
            soft=comp('Blur',(-652,y),'Glass diffusion')
            soft.filter_type='GAUSS'
            soft.inputs['Size'].default_value=(radius,radius)
            tree.links.new(stamp,soft.inputs['Image'])
            stamp=soft.outputs['Image']
        if out is None:out=stamp
        else:
            merge=comp('AlphaOver',(-572+j*242,300-j*173),'Expose')
            tree.links.new(out,merge.inputs[1])
            tree.links.new(stamp,merge.inputs[2])
            out=merge.outputs['Image']
    tree.links.new(out,comp('Composite',(342,120),'Camera negative').inputs[0])
