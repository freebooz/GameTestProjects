"""Arcane Missiles. All layers share one analytic trajectory in emitter space."""
HEADER="""
float t=Particles.Age;
float id=(float)Particles.UniqueID;
float r0=frac(sin(id*12.337+2.311)*4631.383);
float r1=frac(sin(id*41.871+1.573)*3681.863);
float r2=frac(sin(id*26.931+.812)*3867.573);
float3 aim=User.AimOffset;
float gain=max(User.Radiance,0.);
float size=max(.01,User.CrystalScale);
float3 pos=float3(0.,0.,0.);
float4 shade=float4(1.,1.,1.,1.);
float sz=0.;
float aspect=1.;
float rot=0.;
"""
def timecode(per=1):
    return 'float idx=floor(id/'+str(float(per))+');\n'+"""
float wave=floor(idx*.25);
float lane=fmod(idx,4.);
float phase=wave*2.39996+lane*1.5708;
float delay=(lane<.5?.0:(lane<1.5?.038:(lane<2.5?.022:.059)));
float elapsed=t-.205-wave*.40-delay;
float laneTime=lane<.5?1.073:(lane<1.5?.922:(lane<2.5?1.004:1.015));
float duration=clamp(User.FlightSeconds,.25,1.25)*(laneTime+.074*sin(phase+1.37));
float hit=elapsed-duration;
float visible=saturate(elapsed*36.)*saturate(-hit*32.);
float fraction=saturate(elapsed/duration);
"""
# Horizontal and vertical offsets use the local plane orthogonal to the aim.
# Initial lateral kick, gradual forward acceleration and an exact common endpoint.
def path(u):
    return 'float u='+u+';\n'+"""
float3 unit=normalize(aim+float3(.001,0.,0.));
float3 side=normalize(float3(-unit.y,unit.x,0.)+float3(0.,.00001,0.));
float3 up=cross(unit,side);
float by=lane<.5?-.86:(lane<1.5?.32:(lane<2.5?1.06:-.31));
float bz=lane<.5?.87:(lane<1.5?.91:(lane<2.5?.145:.078));
float bend=(wave-2.)*.037+.061*sin(wave*3.9);
float spread=User.ArcSpread*min(1.,length(aim)/970.);
float3 wing=(side*(by*cos(bend)-bz*sin(bend))+up*(bz*cos(bend)+by*sin(bend)))*spread;
float3 drift=(side*sin(phase)+up*cos(phase))*(.061*spread);
float progress=u*(.48+u*(1.06-.54*u));
float rise=4.*u*(1.-u)*(1.52-1.04*u);
float ripple=sin(6.283185*u)*4.*u*(1.-u);
pos=aim*progress+wing*rise+drift*ripple;
float3 tangent=aim*(.48+u*(2.12-1.62*u))+wing*(6.08+u*(-20.48+12.48*u))+drift*(6.283185*cos(6.283185*u)*4.*u*(1.-u)+sin(6.283185*u)*4.*(1.-2.*u));
float growth=saturate((u-.036)*3.68);
growth=growth*growth*(3.-2.*growth);
float pulse=(1.+.043*sin(phase+t*12.));
float diameter=size*(34.+48.*growth)*pulse*(.68+.32*saturate((1.-u)*5.));
"""
def layer(name,n,material,body,kind='sprite'):
    program=HEADER+body+'\nParticles.Position=pos;\nParticles.Color=shade;\n'
    if kind=='sprite':program+='Particles.SpriteSize=float2(sz,sz*aspect);\nParticles.SpriteRotation=rot;'
    return name,n,kind,material,program
def build():
    head=timecode()+path('fraction')
    yield layer('CutCrystals',20,'Prism',head+"""
float lengthFactor=1.+(1.34+.12*sin(phase*2.32+.33)+.043*sin(14.*u+phase))*growth;
pos-=normalize(tangent)*diameter*(lengthFactor-1.)*.115;
sz=diameter*visible;aspect=lengthFactor;
shade=float4(growth,gain,phase+t*1.37,visible);
Particles.Velocity=tangent;
""")
    yield layer('VioletHalos',20,'Nimbus',head+"""
sz=diameter*(2.93-.31*growth)*visible;
shade=float4(1.04,.54,2.09,(1.02-.48*growth)*gain*visible);
""")
    # The invisible zero-width guards keep separate paths apart at strip transitions.
    yield layer('WovenTrails',20*43,'Silk',timecode(43)+"""
float j=fmod(id,43.);
float s=saturate((j-1.)/40.);
float trailTime=min(.58,duration*.81);
float tail=max(0.,elapsed-trailTime);
float past=lerp(min(duration,max(elapsed,0.)),min(tail,duration),s);
"""+path('saturate(past/duration)')+"""
float gate=saturate(elapsed*15.)*saturate(1.-max(0.,hit)/trailTime);
float cap=step(.5,j)*step(j,41.5);
float width=(44.+80.*growth)*(.95-.41*s)*size;
shade=float4(s,phase+t*3.65,1.,cap*gain*gate*(1.05-.665*s)*saturate((1.-s)*3.7)*saturate(s*15.));
Particles.RibbonWidth=cap*width*gate;
Particles.RibbonLinkOrder=id;
""",'ribbon')
    yield layer('StarDust',20*41,'Glint',timecode(41)+"""
float birth=(fmod(id,41.)+.28+r2*.38)/41.;
float life=elapsed-birth*duration;
"""+path('birth')+"""
float dist=(.24+.76*r1)*(68.+max(life,0.)*165.);
float angle=r0*6.283185+max(life,0.)*1.75;
pos+=side*(dist*cos(angle))+up*(dist*sin(angle)+life*life*48.)-unit*(life*54.);
float twinkle=.64+.36*sin(31.*life+r0*17.);
float fade=saturate(life*33.)*saturate((.32+.22*r0-life)*5.0);
sz=(7.+r2*r2*21.+step(.89,r0)*53.)*fade*size*(.6+.56*twinkle);
shade=float4(r1<.16?float3(1.52,.74,2.65):(r1<.53?float3(.32,.19,2.7):float3(1.54,.17,2.87)),gain*2.02*twinkle*fade);
rot=19.*sin(phase+r0)+life*18.;
""")
    yield layer('Channel',3,'Nimbus',"""
float power=saturate(t*6.5)*saturate((2.17-t)*5.);
float beat=.5+.5*cos((t-.21)*15.708);
pos=float3(-4.,0.,0.)+float3(-11.,sin(id*3.14159+1.57)*25.,4.)*step(.5,id);
sz=power*(id<.5?(125.+8.*beat):58.)*size;
shade=float4(id<.5?float3(1.29,2.11,3.56):float3(1.18,.31,2.28),gain*power);
""")
    yield layer('Gather',32,'Glint',"""
float ang=r0*6.283185+t*2.9;
float v=frac(t*1.71+r2);
pos=float3((r1-.46)*66.,cos(ang)*63.,sin(ang)*58.)*(1.-v);
float f=saturate(t*6.)*saturate((2.05-t)*5.)*sin(v*3.14159);
sz=(10.+r0*16.)*f*size;
shade=float4(.88,.49,2.65,gain*1.42*f);
""")
    yield layer('ContactBloom',20,'Nimbus',timecode()+"""
pos=aim+float3(-6.,sin(phase)*12.,cos(phase)*12.);
float f=saturate(hit*65.)*saturate(1.-hit*4.85);
sz=(135.+max(hit,0.)*365.)*size*f;
shade=float4(1.65,.70,2.51,f*gain);
""")
    yield layer('Splinters',20*8,'Glint',timecode(8)+"""
float angle=r0*6.283185;
float h=max(0.,hit);
pos=aim+float3(-r2*.87,sin(angle),cos(angle))*(h*(190.+r1*287.))+float3(0.,0.,-315.*h*h);
float f=saturate(h*49.)*saturate(1.-h*(2.15+r0));
sz=(22.+r2*45.)*f*size;rot=angle*57.296+t*38.;
shade=float4(r1<.23?float3(1.46,.97,2.83):float3(1.41,.26,3.04),f*gain);
""")
    yield layer('SpellLight',21,'',timecode()+path('fraction')+"""
float hand=step(19.5,id);
float power=saturate(t*7.)*saturate((2.14-t)*5.);
float glow=visible*.60+saturate(hit*82.)*saturate(1.-hit*5.)*1.6;
pos=lerp(pos,float3(0.,0.,0.),hand);
shade=float4(lerp(float3(4.65,.62,10.8)*glow,float3(4.15,1.12,9.25)*power,hand)*gain,1.);
Particles.LightRadius=lerp(315.,251.,hand);
""",'light')
