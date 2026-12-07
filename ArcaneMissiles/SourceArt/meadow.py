"""Generate meadow materials and a deterministic cluster of leaves in engine."""
import unreal as u, math, random
from pathlib import Path
folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'SourceArt'
exec((folder/'material_base.py').read_text(encoding='utf-8-sig'))
art='/Game/ArcaneMissiles/Demo'
assets.make_directory(art)
def surface(name,code):
    path=art+'/'+name
    m=assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name,art,u.Material,u.MaterialFactoryNew())
    ml.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    wp=node(m,u.MaterialExpressionWorldPosition,-670,0)
    uv=node(m,u.MaterialExpressionTextureCoordinate,-670,180)
    sh=custom(m,code,[('P',wp),('UV',uv)],u.CustomMaterialOutputType.CMOT_FLOAT3)
    if name=='M_GladeLeaves':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        assert ml.connect_material_property(sh,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    else:assert ml.connect_material_property(sh,'',u.MaterialProperty.MP_BASE_COLOR)
    if name in ('M_FernBank','M_Lichen'):
        normal=custom(m,noise+"""
float2 p=pos/16.+.17*float2(c,b);
float2 seed=floor(p),uv=frac(p);
float first=8.,second=8.;
[unroll] for(int i=-1;i<=1;i++){
 [unroll] for(int j=-1;j<=1;j++){
    float2 k=float2(i,j);
    float2 delta=k-uv+.15+.7*float2(m.hash(seed+k),m.hash(seed+k+float2(1.4,43.7)));
    float d=dot(delta,delta);
    second=min(second,max(first,d));first=min(first,d);
 }}
float lip=smoothstep(.0,.31,sqrt(second)-sqrt(first));
float h=.77*lip+.53*c+.32*f+.11*grain+1.4*b;
float2 grad=float2(ddx(h),ddy(h));
float2 dx=ddx(pos), dy=ddy(pos);
float den=dx.x*dy.y-dx.y*dy.x;
float2 slope=(float2(dy.y,-dy.x)*grad.x+float2(-dx.y,dx.x)*grad.y)/(abs(den)+.001)*sign(den);
return normalize(float3(-clamp(slope,-.49,.49)*.66,1.));
""",[('P',wp)],u.CustomMaterialOutputType.CMOT_FLOAT3,x=0,y=520)
        ml.connect_material_property(normal,'',u.MaterialProperty.MP_NORMAL)
    flat=node(m,u.MaterialExpressionConstant,0,250,r=.57 if name=='M_FernBank' else (.94 if name=='M_DuskBark' else .78))
    ml.connect_material_property(flat,'',u.MaterialProperty.MP_ROUGHNESS)
    if name=='M_FernBank':
        spec=custom(m,'return .012+.295*(1.-smoothstep(265.,775.,abs(P.y)));',[('P',wp)],u.CustomMaterialOutputType.CMOT_FLOAT1,x=0,y=830)
        ml.connect_material_property(spec,'',u.MaterialProperty.MP_SPECULAR)
    if name in ('M_DuskBark','M_Lichen'):
        spec=node(m,u.MaterialExpressionConstant,0,790,r=.009 if name=='M_DuskBark' else .15)
        ml.connect_material_property(spec,'',u.MaterialProperty.MP_SPECULAR)
    if name in ('M_DuskBark','M_FernBank','M_Lichen'):
        air=custom(m,noise+"""
float grove=smoothstep(435.,2090.,max(abs(P.y),P.x-1530.));
float thin=.58+.42*smoothstep(-5.,350.,P.z);
return float3(.0042,.0108,.028)*grove*thin*(.65+.65*a);
""",[('P',wp)],u.CustomMaterialOutputType.CMOT_FLOAT3,x=0,y=1050)
        ml.connect_material_property(air,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    save(m)
noise="""
struct Meadow {
float hash(float2 q){float3 p=frac(q.xyx*float3(.1031,.11369,.13787));p+=dot(p,p.yzx+19.19);return frac((p.x+p.y)*p.z);}
float n(float2 uv){float2 q=floor(uv);float2 s=frac(uv);s=s*s*(3.-2.*s);
return lerp(lerp(hash(q),hash(q+float2(1,0)),s.x),lerp(hash(q+float2(0,1)),hash(q+1.),s.x),s.y);}
};
Meadow m;
float2 pos=P.xy+P.z*float2(.389,.86);
float a=m.n(pos*.0045);
float b=m.n(pos*.0167+a);
float c=m.n(pos*float2(.08,.119)+b);
float f=m.n(pos*float2(.51,.32)+c);
float grain=m.n(pos*float2(1.038,1.9));
"""
surface('M_FernBank',noise+"""
float patch=smoothstep(.22,.82,a*.52+.32*b+.23*c);
float gap=abs(P.y+61.*sin(P.x*.005)+38.*cos(P.x*.012));
float path=(1.-smoothstep(92.,375.,gap+135.*(b-.5)+64.*(c-.5)));
float3 leaf=lerp(float3(.012,.036,.032),float3(.092,.20,.075),patch);
leaf=lerp(leaf,float3(.19,.15,.146),.84*path);
float occlude=(1.-.63*smoothstep(190.,680.,abs(P.y)))*(1.-.85*smoothstep(710.,1750.,abs(P.y)))*(1.-.83*smoothstep(1760.,2890.,P.x));
float mottled=smoothstep(.34,.73,c*.48+.27*b+.28*f);
float footing=min(length((P.xy-float2(-47.,0.))*float2(.87,1.)),length(P.xy-float2(1474.,0.)));
float shade=.22+.78*smoothstep(30.,104.,footing);
return leaf*shade*occlude*(.12+.58*c+.46*f+.37*grain)*(.56+.46*b+.39*a)*(.56+.84*mottled);
""")
surface('M_GladeLeaves',noise+"""
float3 leaf=lerp(float3(.005,.014,.015),float3(.052,.136,.063),saturate(.6*a+.25*b+.48*UV.y));
leaf*=lerp(.41,1.06,UV.y)*(.79+.36*f)*(.7+.30*c+.34*UV.x);
float fade=(1.-.76*smoothstep(190.,840.,abs(P.y)))*(1.-.48*smoothstep(1650.,2700.,P.x));
float ridge=.67+.84*smoothstep(.45,.72,UV.x);
float dapple=.24+.76*smoothstep(.28,.78,.55*a+.45*b);
return leaf*float3(.91,.86,1.16)*fade*ridge*dapple*(.61+.79*UV.y)+float3(.00045,.001,.003)+float3(.0033,.0073,.017)*smoothstep(510.,1760.,max(abs(P.y),P.x-1410.));
""")
surface('M_Lichen',noise+"""
float3 rock=lerp(float3(.013,.022,.038),float3(.132,.141,.156),.6*b+.4*c);
return lerp(rock,float3(.053,.112,.039),smoothstep(.55,.83,.53*b+.35*c+.23*f))*(.62+.37*f+.24*grain);
""")
rng=random.Random(1938)
R=rng.uniform
def savegeo(name,mat,geo):
    v=[];uv=[];norms=[];tris=[]
    for pts in geo:
        base=len(v)
        for x,y,z,h in pts:
            v.append(u.Vector(x,y,z));norms.append(u.Vector(0,0,1));uv.append(u.Vector2D(.8 if len(v)%2 else .2,h))
        tris.append(u.IntVector(base,base+2,base+1))
        if len(pts)==4:tris.append(u.IntVector(base+1,base+2,base+3))
    buf=u.GeometryScriptSimpleMeshBuffers();buf.vertices=v;buf.normals=norms;buf.uv0=uv;buf.triangles=tris
    mesh=u.DynamicMesh();u.GeometryScript_MeshEdits.append_buffers_to_mesh(mesh,buf)
    opt=u.GeometryScriptCreateNewStaticMeshAssetOptions();opt.enable_collision=False;opt.enable_recompute_normals=False;opt.enable_nanite=False
    sm,res=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,art+'/'+name,opt)
    assert sm,res
    slot=u.StaticMaterial();slot.material_interface=assets.load_asset(art+'/'+mat);slot.material_slot_name='Foliage'
    sm.set_editor_property('static_materials',[slot]);assert assets.save_loaded_asset(sm,False)
    print(name,len(tris))
if not assets.does_asset_exist(art+'/SM_Sedge'):
    blades=[]
    for i in range(295):
        x=R(-200,200);y=R(-200,200);tall=R(8,42)
        for _ in range(rng.randint(5,11)):
            a=R(0,6.283);dx,dy=math.sin(a),math.cos(a);h=tall*R(.56,1.28);w=h*R(.025,.084);lean=R(.3,1.16)
            def pt(k,s):
                offset=h*(.14+k*k*lean*.62)
                return (x+dx*offset+dy*w*s,y+dy*offset-dx*w*s,h*k-1,k)
            blades.append([pt(0,-1),pt(0,1),pt(.61,-.57),pt(.61,.57)])
            blades.append([pt(.61,-.57),pt(.61,.57),pt(1,0)])
    savegeo('SM_Sedge','M_GladeLeaves',blades)
if not assets.does_asset_exist(art+'/SM_ForestFern'):
    fern=[]
    for i in range(11):
        a=i*2.4;h=R(38,89);dx,dy=math.cos(a),math.sin(a)
        def tip(k,w,z=0):
            return (dx*h*k+dy*w,dy*h*k-dx*w,h*(1.56*k-1.04*k*k)+z,k)
        for j in range(15):
            k=j/15.
            fern.append([tip(k,-.65),tip(k,.65),tip(k+1/15,-.65),tip(k+1/15,.65)])
            for side in [-1,1]:
                w=side*h*.18*math.sin(2.98*k)**.7
                fern.append([tip(k,0),tip(k+.06,0),tip(k+.105,w,-3)])
    savegeo('SM_ForestFern','M_GladeLeaves',fern)

# Tapered trunks with flared roots and jutting branches, grouped at the edge.
surface('M_DuskBark',noise+"""
float bark=m.n(float2(P.x*.19+P.y*.17+a*1.5,P.z*.012));
float stripe=m.n(float2(P.x*.48+P.y*.59+b,P.z*.053));
float3 wood=lerp(float3(.006,.005,.013),float3(.059,.048,.094),smoothstep(.22,.85,.65*bark+.35*stripe));
return lerp(wood,float3(.012,.021,.023),saturate(.27+1.26*a-P.z*.009))*(.34+.86*b);
""")
if not assets.does_asset_exist(art+'/SM_Blackwood'):
    rng.seed(619)
    tree=[]
    def tube(levels,n):
        rings=[]
        for x,y,z,r in levels:
            row=[]
            for j in range(n):
                ang=math.tau*j/n;d=r*(1.+.11*math.sin(j*5.13))
                row.append((x+d*math.cos(ang),y+d*math.sin(ang),z,1.))
            rings.append(row)
        for low,high in zip(rings,rings[1:]):
            for i in range(n):
                tree.append([low[i-1],low[i],high[i-1],high[i]])
    tube([(0,0,-16,78),(-3,1,21,49),(0,0,66,37),(7,-6,203,29),(-8,-4,296,25),(17,6,462,20),(24,-4,819,11)],11)
    for i in range(7):
        x,y=math.cos(i*.899),math.sin(i*.899);d=R(85,163)
        tube([(x*d,y*d,-8,13),(x*65,y*65,9,21),(x*30,y*30,45,16),(x*21,y*21,83,9)],6)
    for i in range(5):
        x,y=math.cos(i*2.39),math.sin(i*2.39);z=R(164,460)
        tube([(2,-3,z-21,21),(x*42,y*42,z+37,15),(x*121,y*121,z+88,8),(x*164,y*164,z+230,2)],6)
    savegeo('SM_Blackwood','M_DuskBark',tree)
