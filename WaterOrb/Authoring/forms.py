"""Water surfaces in centimetres. The longitude seam shares positions and normals."""
import unreal as u
from math import *
art='/Game/WaterOrb/Art'
lib=u.EditorAssetLibrary
lib.make_directory(art)

def surface(name,n,m,sample):
    path=art+'/SM_'+name
    if lib.does_asset_exist(path):return
    vs=[];uv=[];tri=[];ns=[]
    for j in range(m+1):
        for i in range(n+1):
            a=i/n;b=j/m
            p,N=sample(a*tau,b)
            vs.append(u.Vector(*p));uv.append(u.Vector2D(a,b));ns.append(u.Vector(*N))
            if i*j:
                t=len(vs)-1;s=t-n-1
                tri.extend([u.IntVector(s-1,t,s),u.IntVector(s-1,t-1,t)])
    buf=u.GeometryScriptSimpleMeshBuffers();buf.vertices=vs;buf.normals=ns;buf.uv0=uv;buf.triangles=tri
    mesh=u.DynamicMesh();u.GeometryScript_MeshEdits.append_buffers_to_mesh(mesh,buf)
    opt=u.GeometryScriptCreateNewStaticMeshAssetOptions()
    opt.enable_collision=False;opt.enable_recompute_normals=False;opt.enable_nanite=False
    sm,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opt)
    assert sm,(result,path)
    slot=u.StaticMaterial();slot.material_interface=lib.load_asset('/Engine/BasicShapes/BasicShapeMaterial');slot.material_slot_name='Water'
    sm.set_editor_property('static_materials',[slot])
    assert lib.save_loaded_asset(sm,False)
    print(name,len(tri))

def globe(t,v):
    p=(v-.5)*(pi-.001)
    normal=(cos(p)*cos(t),cos(p)*sin(t),sin(p))
    return tuple(39*x for x in normal),normal
def band(t,v):
    p=v*tau
    w=1+.14*sin(5*t)+.13*sin(8*t+.4)+.05*cos(17*t)
    r=77+1.1*sin(3*t)+6.8*w*cos(p)
    return (r*cos(t),r*sin(t),5.9*w*sin(p)+1.1*sin(6*t)),(cos(p)*cos(t),cos(p)*sin(t),sin(p))
def skirt(t,v):
    peak=.47+.19*sin(5*t)+.1*sin(11*t)+.18*cos(17*t+sin(t*9))+.08*sin(31*t)
    r=39+v*18+v**3*(9*peak+3*sin(t*12))+3*sin(5*t+v)
    return (r*cos(t),r*sin(t),v**1.3*(9+39*peak)+1),(cos(t),sin(t),0)
def spindle(t,v):
    r=(1-v)**1.3*2.5+.035
    return (r*cos(t),r*sin(t),v*43),(cos(t),sin(t),0)
surface('Globe',144,80,globe)
surface('Stream',192,20,band)
surface('Crown',224,20,skirt)
surface('Thread',10,8,spindle)

def silk(t,v):
    r=43.2+1.44*sin(t*4.)+1.34*sin(9*t-.72)+.49*sin(20*t)
    return (r*cos(t),r*sin(t),4.5*(v-.5)+2.2*sin(t*3+.83)+.75*sin(8*t)),(cos(t),sin(t),0)
def surge(t,v):
    u=t+.19*v+.023*sin(t*4.-v*6.)
    split=sin(5*t+.31*sin(8*t)+.53*v)+.61*sin(t*9+.75*sin(5*t))+.21*sin(17*t)
    high=.46+.27*split+.13*sin(t*3)
    r=30.+26.*v+6.*v**3+2.*sin(t*6.+v*4.)+3.2*cos(t*3.-v*3.)+high*6.*v
    h=(15.+22.*high)*sin(1.95*v)+v*v*(1.7*sin(19.*t)+.76*sin(27*t))
    return (r*cos(u),r*sin(u),h),(cos(u),sin(u),0)
surface('Silk',256,10,silk)
surface('Curl',288,24,surge)


# +U, +V are the local X, Y axes. The water normal and the foam ribbons use
# the same handedness and the same 96 cm reference radius.
def pool(a,v):
    return ((a/tau-.5)*100.,(v-.5)*100.,0.),(0.,0.,1.)
def curl(a,v):
    u=a/tau
    taper=sin(pi*u)**.69
    arc=-(4.08*u+.19*sin(6.4*u))
    width=(.08+taper)*(5.6+4.5*u+1.17*sin(u*14.))
    lateral=(v-.5)*2.
    r=13.4+87.*u+width*lateral+1.8*sin(10.*u)
    f=exp(-((lateral-.21)*2.5)**2)
    h=taper*(.48+f*(2.4+1.6*sin(7.*u-.94)+1.1*sin(21.*u)))
    slope=1.27*(lateral-.21)*f
    return (r*cos(arc),r*sin(arc),h),(slope*cos(arc),slope*sin(arc),1.)
surface('PoolLens',128,128,pool)
surface('SpiralLip',192,18,curl)


# Constant-radius centreline. M_Ribbon controls only the cross-section size.
def orbit(t,v):
    h=v*tau
    r=76.8+5.45*cos(h)
    normal=(cos(h)*cos(t),cos(h)*sin(t),sin(h))
    return (r*cos(t),r*sin(t),5.45*sin(h)),normal
surface('LiquidOrbit',384,48,orbit)
