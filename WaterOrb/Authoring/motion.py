"""Local-space Niagara updates. ParticleColor carries phase, light, random seed and coverage."""
layers=[]
order={}
def layer(name,n,mat,mesh,sort,code):
    root='/Game/WaterOrb/Art/'
    shape='/Engine/BasicShapes/Plane' if mesh=='Plane' else root+'SM_'+mesh if mesh else ''
    order[name]=sort
    head="""
float id=float(Particles.UniqueID);
float a=frac(abs(sin(id*12.271+3.71))*4163.35);
float b=frac(abs(sin(id*24.141+2.29))*5771.21);
float c=frac(abs(sin(id*35.732+1.07))*6218.19);
float d=frac(abs(sin(id*9.57+8.39))*2391.33);
float tau=6.2831853;
float seed=a*tau;
float off=clamp(User.StartAt,0.,4.98);
float age=Particles.Age+off;
float rep=step(.5,User.Repeat);
float t=lerp(age,frac(age*.2)*5.,rep);
float R=clamp(User.Radius,.05,5.);
float3 Z=float3(0.,0.,1.);
float3 dir=float3(cos(seed),sin(seed),0.);
float rise=saturate((t-.475)/.239);
float lift=1.-(1.-rise)*(1.-rise);
float up=clamp(User.Height,60.,1200.)*lift;
float3 center=Z*(up+R*(2.5*sin(t*4.1-1.3)+1.5*cos(6.*t)));
float3 pos=center;
float op=1.;
float yaw=0.;
float tilt=0.;
float roll=0.;
float3 sc=float3(1.,1.,1.);
float w=1.;float h=1.;float rot=0.;
float key=a;
"""
    end="""
Particles.Position=pos;
Particles.Lifetime=lerp(max(.02,5.-off),3600.,rep);
Particles.Color=float4(t,clamp(User.Intensity,0.,8.),key,saturate(op));
"""
    if mesh:
        end+="""
float cy=cos(yaw*.5);float sy=sin(yaw*.5);
float cp=cos(tilt*.5);float sp=sin(tilt*.5);
float cr=cos(roll*.5);float sr=sin(roll*.5);
Particles.MeshOrientation=float4(sr*cp*cy-cr*sp*sy,cr*sp*cy+sr*cp*sy,cr*cp*sy-sr*sp*cy,cr*cp*cy+sr*sp*sy);
Particles.Scale=max(.0001,sc)*R*step(.0001,op);
"""
    else:
        end+="""
Particles.SpriteSize=max(float2(.001,.001),float2(w,h))*R*step(.0001,op);
Particles.SpriteRotation=rot;
"""
    if name=='Tethers':
        # Shortest rotation taking local +Z onto the droplet radius.
        end=end[:end.index('float cy=')]+"""
float normQ=sqrt(max(.00001,2.*(1.+axis.z)));
Particles.MeshOrientation=float4(-axis.y/normQ,axis.x/normQ,0.,normQ*.5);
"""+end[end.index('Particles.Scale='):]
    layers.append((name,n,root+'M_'+mat,shape,head+code+end))
layer('Whirlpool',1,'Vortex','PoolLens',-10,"""
float grow=saturate((t-.18)/.43);
float spread=(1.-(1.-grow)*(1.-grow))*(1.+.1*sin(6.*t)*saturate(1.4-t));
pos=Z*R*1.5;sc=float3(4.8*spread,4.8*spread,1.);
op=saturate((t-.18)*6.);
""")
layer('BreakingLip',1,'Crown','Curl',-6,"""
float q=saturate((t-.361)/.93);
float r=.48+.68*(1.-(1.-q)*(1.-q));
pos=Z*1.8;sc=float3(r,r,3.2*q*(1.-q));
op=saturate(q*8.)*saturate((1.-q)*3.);yaw=q*.87;
""")
layer('Fountain',540,'Spray','',-3,"""
float q=saturate((t-.343-.27*b)/(.42+.43*c));
float r=16.+21.*d+q*(55.+66.*b);
pos=R*(dir*r+Z*(1.+(31.+47.*c)*4.*q*(1.-q)));
w=.72+1.84*d*d;h=w*(1.13+1.28*abs(2.*q-1.));rot=87.*sin(seed)*(1.-2.*q);
op=saturate(14.*q)*saturate(6.*(1.-q))*(.67+.33*c);
""")
layer('Body',1,'Globe','Globe',1,"""
float grow=saturate((t-.463)/.235);
float r=.27+.73*(1.-(1.-grow)*(1.-grow));
float squeeze=.054*sin(15.*t)*saturate(1.8-t)+.019*cos(6.6*t);
sc=float3(r-squeeze,r-squeeze,r+1.7*squeeze);
op=saturate((t-.466)*18.);
""")
layer('Aureole',1,'Glow','',-2,"""
w=218.;h=w;op=saturate((t-.47)*6.)*.49;
""")
# Split the same surface at its tangent so the globe lies between both halves.
for name,depth,back in [('Orbit',3,0),('OrbitBack',0,1)]:
    layer(name,2,'Ribbon','LiquidOrbit',depth,"""
float side=frac(id*.5)*2.;
float q=saturate((t-1.19-side*.28)/.685);
float open=q*q*(3.-2.*q);
float r=.445+.555*(1.-(1.-q)*(1.-q));
sc=float3(r,r,.31+.69*open);key=side+BACKFLAG;
yaw=.058*sin(1.93*t+side*2.);
roll=lerp(-.333+.099*sin(t*2.28),.547+.074*sin(t*2.17+.2),side);
tilt=lerp(-.195+.043*sin(2.24*t),-.243+.053*sin(2.14*t+.34),side);
pos=center-Z*R*(3.8+4.2*side+1.33*sin(t*2.77+side*2.));
op=saturate(q*3.2);
""".replace('BACKFLAG',str(2*back)+'.'))

jets="""
float i=id-10.*floor(id*.1);
float start=.684+.118*floor(i*.5)+.016*frac(i*.5)*2.;
float q=saturate((t-start)/.25);
float angle=1.39-.39*frac(i*.5)*2.+floor(i*.5)*2.49;
float spin=max(0.,t-start-.19);
float el=angle+.19*sin(spin*2.1+i)+.18*spin;
float dep=.34*sin(4.7*i+spin*1.47);
float radius=(82.+16.*b+7.*sin(2.71*spin+seed));
float3 axis=float3(sin(dep),cos(el)*cos(dep),sin(el)*cos(dep));
float dist=32.+(radius-32.)*(1.-(1.-q)*(1.-q));
"""
layer('Pearls',10,'Pearl','',5,jets+"""
pos=center+R*axis*dist;
w=(10.4+8.1*d)*(.4+.6*q);h=w*(1.02+.08*cos(7.*t+seed));rot=9.*sin(t*2.+seed);
op=saturate(q*8.);
""")
layer('Tethers',10,'Filament','Thread',2,jets+"""
pos=center+R*axis*31.;

sc=float3(1.02-.68*q,1.02-.68*q,(dist-31.)/43.);
op=saturate(8.*q)*saturate(3.*(1.-q));
""")
layer('Spindrift',370,'Spray','',6,"""
float q=frac((t-.5)*(.84+1.91*b)+a);
float x=seed+t*(2.4+1.4*b)+q*1.76;
float z=2.*c-1.;
float rad=sqrt(max(.001,1.-z*z))*(37.+q*(4.+d*11.));
pos=center+R*float3(cos(x)*rad,sin(x)*rad,38.*z+q*(9.-26.*q));
w=.43+.92*d*d;h=w*(1.15+2.05*b);rot=120.*sin(x)+b*34.;
op=saturate((t-.47)*8.)*saturate(q*6.)*saturate((1.-q)*5.)*(.32+.68*c);
""")
layer('Drizzle',180,'Spray','',5,"""
float q=frac(t*(1.07+b)+a);
float phi=seed+q*4.+t*3.;
float r=(4.+22.*b)*(1.-q*.58);
pos=center+R*float3(r*cos(phi),r*sin(phi),-29.-q*q*(30.+19.*c));
w=.64+1.29*d*d;h=w*(1.4+1.8*q);rot=43.*sin(phi);
op=saturate((t-.61)*5.)*(1.-q)*saturate(q*9.)*(.78+.22*b);
""")


layer('Bounce',1,'Bounce','Plane',-9,"""
pos=Z*1.21;
sc=float3(5.6,5.6,1.);
op=saturate((t-.25)*2.6);
""")
layer('SurfaceLace',1,'Lace','Globe',4,"""
sc=float3(1.051,1.051,1.077);
op=saturate((t-.494)*6.);
""")
layer('RisingSpray',296,'Spray','',6,"""
float q=saturate((t-.409-.162*b)/(.32+.325*d));
float phi=seed+t*4.4+2.93*q;
float r=(4.+22.*c)*(1.-q*.62);
pos=R*float3(r*cos(phi),r*sin(phi),0.)+Z*(lift*(up*.77+R*21.)*q+R*36.*q*(1.-q));
w=.35+.85*c;h=w*(1.28+2.5*(1.-q));rot=32.*sin(3.*seed+phi);
op=saturate(q*8.)*saturate((1.-q)*5.)*(.28+.32*c);
""")



from pathlib import Path
exec(Path(__file__).with_name('air.py').read_text('utf8'))


exec(Path(__file__).with_name('currents.py').read_text('utf8'))
