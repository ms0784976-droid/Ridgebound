"""Small mesh tools. All construction measurements are metres."""
import bpy, bmesh, math, sys, random, os
from math import sin,cos,pi,sqrt,exp,atan2,radians
from mathutils import Vector, Matrix
from pathlib import Path
import numpy as np
from models import *
S=bpy.context.scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global S
    S=bpy.context.scene
    bpy.context.preferences.filepaths.save_version=0
    random.seed(122)
reset()
def group(name):
    global collection
    collection=bpy.data.collections.get(name)
    if not collection:
        collection=bpy.data.collections.new(name)
        S.collection.children.link(collection)
group("01 Coachwork")
# Hex paint and linear scalar values
palette={
 'Paint':(car.color,pick(.22,.19,.21,.265,.33),pick(.45,.65,.47,.27,.42)),'Satin':('30383B',.33,.42),'Piano':('14191D',.17,.32),
 'Glass':('192832',.12,.28),'Seal':('0F1214',.58,0),'Tire':('232526',.67,0),
 'Alloy':(car.alloy,.23,.87),'Gunmetal':('50555A',.32,.79),'Red':('B61619',.24,.27),
 'Optic':('D0E4F0',.21,.36),'Signal':('EC7327',.29,.29),'Hide':(car.hide,.55,0),
 'Shadow':('090C10',.47,0),'Bash':('777C78',.46,.68),'Lens':('52616C',.12,.12)}
def rgb(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def shader(m):return m.node_tree.nodes.get('Principled BSDF')
def material(name,color,rough,metal):
    m=bpy.data.materials.new(name); m.use_nodes=True
    p=shader(m)
    for k,v in [('Base Color',rgb(color)),('Roughness',rough),('Metallic',metal)]:p.inputs[k].default_value=v
    m.diffuse_color=rgb(color);m.roughness=rough;m.metallic=metal
    return m
M={k:material(k,*v) for k,v in palette.items()}
shader(M['Paint']).inputs['Coat Weight'].default_value=.58
shader(M['Paint']).inputs['Coat Roughness'].default_value=.145
for k,a in [('Lens',.145),('Glass',.54)]:
    p=shader(M[k]);p.inputs['Alpha'].default_value=a
    M[k].surface_render_method='DITHERED'
bone='root'
def mesh(name,verts,faces,mat,sm=False,out=None,closed=False,bev=0):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me);collection.objects.link(ob)
    ob['drive']=bone
    me.materials.append(M[mat] if isinstance(mat,str) else mat)
    if closed or out:
        bm=bmesh.new();bm.from_mesh(me)
        if closed:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        elif sum(f.normal.dot(Vector(out))*f.calc_area() for f in bm.faces)<0:
            bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(me);bm.free()
    if sm:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if bev:
        d=ob.modifiers.new('Tool radius','BEVEL');d.width=bev;d.segments=5 if 'Mirror' in name else 3;d.harden_normals=True
        d=ob.modifiers.new('Panel normals','WEIGHTED_NORMAL');d.keep_sharp=True
    return ob
def grid(name,rows,mat,out=None,wrap=False,ring=False,sm=True,closed=False):
    n=len(rows);m=len(rows[0])
    faces=[]
    for i in range(n-1+wrap):
        for j in range(m-1+ring):
            k=(i+1)%n;l=(j+1)%m
            faces.append((i*m+j,k*m+j,k*m+l,i*m+l))
    return mesh(name,[v for row in rows for v in row],faces,mat,sm,out,closed)
def solid(o,t):
    d=o.modifiers.new('Sheet return','SOLIDIFY');d.thickness=t;d.offset=-1;d.use_even_offset=True
    return o
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def mix(a,b,t):return a+(b-a)*t
def sat(x):return max(0,min(1,x))
def fade(t):t=sat(t);return t*t*(3-2*t)
def g(x,c,w):return exp(-((x-c)/w)**2)
def box(n,pos,size,mat,b=0,rot=None):
    if J>=9 and b>=min(size)*.47:b=min(size)*.32
    o=mesh(n,[(i*size[0]/2,j*size[1]/2,k*size[2]/2) for i in (-1,1) for j in (-1,1) for k in (-1,1)],
      [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],mat,bev=b)
    o.location=pos
    if rot:o.rotation_euler=rot
    return o
def tube(n,pts,r,mat,k=8,loop=False):
    pts=[Vector(v) for v in pts];rows=[];u=None
    for i,p in enumerate(pts):
        a=pts[i-1] if loop or i else p;b=pts[(i+1)%len(pts)] if loop or i<len(pts)-1 else p
        t=(b-a).normalized()
        if u is None:u=t.orthogonal().normalized()
        v=t.cross(u).normalized();u=v.cross(t)
        rows.append([p+r*(u*cos(j*2*pi/k)+v*sin(j*2*pi/k)) for j in range(k)])
    # cross(section,path) points outwards
    ob=grid(n,rows[::-1],mat,wrap=loop,ring=True)
    if not loop:
        m=ob.data;bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
        bm.faces.new([bm.verts[j] for j in range(k)])
        base=len(bm.verts)-k
        bm.faces.new([bm.verts[base+j] for j in reversed(range(k))])
        for e in bm.edges:
            if all(v.index<k for v in e.verts) or all(v.index>=base for v in e.verts):e.smooth=False
        bm.to_mesh(m);bm.free()
    return ob
def ring(n,center,profile,mat,N=64):
    x,y,z=center
    return grid(n,[[(x+r*cos(a),y+d,z+r*sin(a)) for d,r in profile] for a in seq(0,2*pi,N)[:-1]],mat,wrap=True,ring=True,closed=True)
def cylinder(n,p,q,r,mat,N=20):
    a,b=Vector(p),Vector(q);t=(b-a).normalized();u=t.orthogonal().normalized();v=t.cross(u)
    verts=[c+r*(cos(j*2*pi/N)*u+sin(j*2*pi/N)*v) for c in (a,b) for j in range(N)]
    ob=mesh(n,verts,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(reversed(range(N))),tuple(range(N,2*N))],mat)
    for f in list(ob.data.polygons)[:N]:f.use_smooth=True
    return ob
def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/path),compress=True)

