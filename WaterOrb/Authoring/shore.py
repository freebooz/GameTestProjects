"""Build independent foreground, bank and forest meshes for the evening camera."""
import unreal as u
from math import *
from random import Random
rng=Random(4047)
U=rng.uniform
V=u.Vector
lib=u.EditorAssetLibrary
art='/Game/WaterOrb/Demo'
lib.make_directory(art)
verts=[];normals=[];indices=[];uv=[]
def patch(n,m,fn):
    for j in range(m+1):
        for i in range(n+1):
            a=i/n;b=j/m
            v,N=fn(a,b)
            verts.append(V(*v));normals.append(V(*N));uv.append(u.Vector2D(a,b))
            if i*j:
                t=len(verts)-1;s=t-n-1
                indices.extend([u.IntVector(s-1,t,s),u.IntVector(s-1,t-1,t)])
def save(name):
    path=art+'/SM_'+name
    if not lib.does_asset_exist(path):
        buf=u.GeometryScriptSimpleMeshBuffers()
        buf.vertices=verts;buf.normals=normals;buf.uv0=uv;buf.triangles=indices
        mesh=u.DynamicMesh()
        u.GeometryScript_MeshEdits.append_buffers_to_mesh(mesh,buf)
        opt=u.GeometryScriptCreateNewStaticMeshAssetOptions()
        opt.enable_collision=False;opt.enable_recompute_normals=False;opt.enable_nanite=False
        sm,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opt)
        assert sm,(path,result)
        slot=u.StaticMaterial()
        slot.material_interface=lib.load_asset('/Engine/BasicShapes/BasicShapeMaterial')
        slot.material_slot_name='Night'
        sm.set_editor_property('static_materials',[slot])
        assert lib.save_loaded_asset(sm,False)
        print(name,len(indices))
    verts.clear();normals.clear();indices.clear();uv.clear()

# Staggered tree silhouettes leave the middle of the waterway open.
trees=[]
for i in range(64):
    x=U(488,872);y=U(-600,600)
    if abs(y)<110 and x<698:continue
    trees.append((x,y,U(5,27)))
for sign in [-1,1]:
    for i in range(12):
        x=U(122,490);y=sign*U(.25,.46)*(442+x)
        trees.append((x,y,U(6,22)))
trees.extend([(199,-240,34),(105,213,21),(302,190,17),(400,-202,14)])
for x,y,thick in trees:
    a0=U(0,tau);slope=U(-.31,.31);ripple=U(.6,1.7)
    height=U(460,660)
    def axis(v):
        return (x+v*21*sin(a0+v*4.),y+v*height*slope+v*26*sin(a0+6*v))
    def trunk(a,b):
        t=a*tau;X,Y=axis(b)
        r=thick*(1.-b*.68+.69*exp(-19.*b))*(1.+.072*sin(6*t+1.71*b+a0)+.13*cos(3*t-b*5.)+.045*sin(11*t+2.*b))
        return (X+r*cos(t),Y+r*sin(t),height*b-15.),(cos(t),sin(t),.08)
    patch(12,13,trunk)
    for j in range(4):
        t0=U(.15,.63);X,Y=axis(t0);s=rng.choice([-1,1]);dist=U(52,164);dz=U(25,119)
        def limb(a,b):
            t=a*tau;r=thick*.39*(1.001-b)**.81
            return (X+r*cos(t)+b*13*sin(a0),Y+s*b*dist+r*sin(t)*.64,height*t0-15.+dz*b**1.47+r*sin(t)+5*sin(8*b)),(cos(t),0,sin(t))
        patch(6,8,limb)
save('NightGrove')
stones=[]
for side in [-1,1]:
    for i in range(95):
        x=U(-175,612);y=side*(U(.275,.52)*(442+x)+16.)
        size=U(10,64)*min(1.25,(x+345)/488)
        stones.append((x,y,size,U(.24,.84)*size))
    for i in range(32):
        x=U(224,700);y=side*U(91,277);size=U(8,38)
        stones.append((x,y,size,U(.19,.55)*size))
for i in range(39):
    x=U(485,731);y=U(-410,410);size=U(35,123)
    stones.append((x,y,size,U(.23,.62)*size))
stones.extend([(-108,-145,42,19),(-85,158,40,25),(92,-205,68,39),(206,217,75,36)])
plants=[]
for x,y,r,h in stones:
    a0=U(0,tau);aspect=U(.52,1.28)
    def rock(a,b):
        t=a*tau;v=b*1.79-.24
        radial=(.01+cos(v))**.74*(1.+.093*sin(3*t+a0)+.076*cos(5*t+v+a0)+.027*sin(9*t-3*v))
        xx=cos(t)*radial;yy=sin(t)*radial
        zz=sin(v)**1.0 if v>=0 else sin(v)
        return (x+r*xx,y+r*yy*aspect,h*(zz+.14*xx+.068*yy+.059*sin(5*t+v)*radial)),(cos(v)*cos(t),cos(v)*sin(t),sin(v))
    patch(12,7,rock)
    if rng.random()<.55:plants.append((x+r*.36,y,h*.82,r))
save('Banks')
for x,y,z,r in plants:
    for j in range(14):
        alpha=U(0,tau);span=U(.36,1.31)*min(35,r)
        rise=U(.37,1.44)*span;wide=U(.026,.118)*span
        def blade(a,b):
            t=alpha+.164*sin(3*b);s=sin(pi*b)**.58*wide*(a*2.-1.)
            v=span*(.26*b+.74*b**1.5)
            return (x+v*cos(t)-s*sin(t),y+v*sin(t)+s*cos(t),z+rise*(1.92*b-1.36*b*b)-.38*abs(s)),(cos(t)*.4,sin(t)*.4,.91)
        patch(2,6,blade)
save('Sedges')

for i in range(126):
    x=U(25,442);y=rng.choice([-1,1])*U(.125,.435)*(442.+x)
    z=U(3,178)*rng.random()**.63
    size=U(2.4,13.)
    def bug(a,b):
        return (x,y+(a-.5)*size,z+(b-.5)*size),(-1.,0.,0.)
    patch(1,1,bug)
save('Glowworms')
