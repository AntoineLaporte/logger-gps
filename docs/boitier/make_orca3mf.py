import trimesh, zipfile, uuid, sys, numpy as np
def mesh_xml(oid, m):
    v=''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in m.vertices)
    t=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in m.faces)
    return '<object id="%d" p:UUID="%s" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>'%(oid,uuid.uuid4(),v,t)
NS='xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
def build(path, objects):
    """objects: list of (name, [(part_name, mesh, extruder), ...], (x,y)) ; meshes already on bed coordinates"""
    obj_files={}; top=[]; cfg=['<?xml version="1.0" encoding="UTF-8"?>','<config>']; items=[]
    nid=1; plate=[]
    for oi,(oname, parts, off) in enumerate(objects):
        fname='/3D/Objects/object_%d.model'%(oi+1)
        sub=[]; comps=[]; cfg_parts=[]
        for pname, m, ext in parts:
            sub.append(mesh_xml(nid, m))
            comps.append('<component p:path="%s" objectid="%d" p:UUID="%s" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>'%(fname,nid,uuid.uuid4()))
            cfg_parts.append('<part id="%d" subtype="normal_part"><metadata key="name" value="%s"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="%d"/></part>'%(nid,pname,ext))
            nid+=1
        obj_files[fname]='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" %s><metadata name="BambuStudio:3mfVersion">1</metadata><resources>%s</resources><build/></model>'%(NS,''.join(sub))
        top.append((nid, comps, oname, off, parts[0][2], cfg_parts)); nid+=1
    res=''.join('<object id="%d" p:UUID="%s" type="model"><components>%s</components></object>'%(i,uuid.uuid4(),''.join(c)) for i,c,_,_,_,_ in top)
    build_items=''.join('<item objectid="%d" p:UUID="%s" transform="1 0 0 0 1 0 0 0 1 %.3f %.3f 0" printable="1"/>'%(i,uuid.uuid4(),off[0],off[1]) for i,_,_,off,_,_ in top)
    model='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" %s><metadata name="Application">BambuStudio-01.10.00.00</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>%s</resources><build p:UUID="%s">%s</build></model>'%(NS,res,uuid.uuid4(),build_items)
    for i,_,oname,_,ext,cp in top:
        cfg.append('<object id="%d"><metadata key="name" value="%s"/><metadata key="extruder" value="%d"/>%s</object>'%(i,oname,ext,''.join(cp)))
    cfg.append('<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value=""/><metadata key="locked" value="false"/>'+''.join('<model_instance><metadata key="object_id" value="%d"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="%d"/></model_instance>'%(i,100+i) for i,*_ in top)+'</plate>')
    cfg.append('</config>')
    rels_top='<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
    rels_model='<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join('<Relationship Target="%s" Id="rel-%d" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'%(f,k+1) for k,f in enumerate(obj_files))+'</Relationships>'
    ct='<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="text/xml"/></Types>'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',ct); z.writestr('_rels/.rels',rels_top)
        z.writestr('3D/3dmodel.model',model); z.writestr('3D/_rels/3dmodel.model.rels',rels_model)
        for f,c in obj_files.items(): z.writestr(f.lstrip('/'),c)
        z.writestr('Metadata/model_settings.config','\n'.join(cfg))
L=lambda f: trimesh.load(f)
# couvercle : PETG=1, TPU=2, transparent=3 ; bague piezo PETG a cote
cv=[('couvercle_PETG',L('couvercle_PETG.stl'),1),('couvercle_TPU',L('couvercle_TPU.stl'),2),('couvercle_TRANSPARENT',L('couvercle_TRANSPARENT.stl'),3)]
bp=L('plaque_piezo.stl'); bp.apply_translation(-bp.bounds[0])
build('orca/couvercle_Orca.3mf',[('couvercle',cv,(128,128)),('plaque_piezo',[('plaque_piezo',bp,1)],(165,110))])
cq_=[('coque_PETG',L('coque_PETG.stl'),1),('coque_TPU',L('coque_TPU.stl'),2)]
def z0(m): m=m.copy(); m.apply_translation(-m.bounds[0]); return m
build('orca/coque_Orca.3mf',[('coque',cq_,(128,128)),('bouchon_USB',[('bouchon_USB',z0(L('bouchon_USB.stl')),2)],(165,100)),
      ('fourreau_USB',[('fourreau_USB',z0(L('fourreau_USB.stl')),1)],(165,130)),
      ('anneau_event_1',[('anneau_event_1',z0(L('anneau_event_1.stl')),2)],(90,100)),('anneau_event_2',[('anneau_event_2',z0(L('anneau_event_2.stl')),2)],(90,115))])
build('orca/base_Orca.3mf',[('base_fixation',[('base_fixation',z0(L('base_fixation.stl')),1)],(100,100))])
print('ok')
