"""Astral Drakes. All layers share one analytic trajectory in emitter space."""
HEADER="""
float t=Particles.Age;
float id=(float)Particles.UniqueID;
float r0=frac(sin(id*12.337+2.311)*4631.383);
float r1=frac(sin(id*41.871+1.573)*3681.863);
float r2=frac(sin(id*26.931+.812)*3867.573);
float3 aim=User.AimOffset;
float gain=max(User.Radiance,0.);
float size=max(.01,User.DragonScale);
float3 pos=float3(0.,0.,0.);
float4 shade=float4(1.,1.,1.,1.);
float sz=0.;
float aspect=1.;
float rot=0.;
"""
def timecode(per=1):
    return 'float idx=floor(id/'+str(float(per))+');\n'+"""
float wave=floor(idx/3.);
float lane=fmod(idx,3.);
float flip=fmod(wave,2.);
float phase=wave*2.39996+lane*1.9708;
float delay=(lane<.5?.029:(lane<1.5?(wave<.5?.232:(wave<1.5?.0:(wave<2.5?.342:(wave<3.5?.139:.203)))):.0));
float elapsed=t-.16-wave*.422-delay;
float timing=lane<.5?.985:(lane<1.5?(1.038+.092*flip):.924);
float duration=clamp(User.FlightSeconds,.3,1.28)*(timing+.026*sin(phase+1.37));
float hit=elapsed-duration;
float visible=saturate(elapsed*18.)*saturate(-hit*23.);
float fraction=saturate(elapsed/duration);
float cobalt=lane<.5?flip:(lane<1.5?.96*flip:.86-.64*flip);
"""
# A moving lateral wave and a vertical wave of different wavelengths travel
# down the spine. The wave envelopes and the flight curve meet both endpoints.
def path(u):
    return 'float u='+u+';\n'+"""
float3 unit=normalize(aim+float3(.001,0.,0.));
float3 side=normalize(float3(-unit.y,unit.x,0.)+float3(0.,.00001,0.));
float3 up=cross(unit,side);
float by=lane<.5?-.79:(lane<1.5?.18:1.035);
float bz=lane<.5?(.531+.402*flip):(lane<1.5?(.772-.356*flip):.03);
float bend=(wave-2.)*.035;
float spread=User.ArcSpread*min(1.,length(aim)/970.);
float3 wing=(side*(by*cos(bend)-bz*sin(bend))+up*(bz*cos(bend)+by*sin(bend)))*spread;
float progress=u*(.63+u*(.82-.45*u));
float envelope=4.*u*(1.-u);
float lean=lane<.5?(-.54+.74*flip):-.40;
float bow=1.+lean*(u-.5);
float rise=envelope*bow;
float swim=12.3*u-5.65*t+phase;
float sweep=10.64*u-4.1*t+phase*1.347;
float3 drift=(side*.088*cos(sweep)+up*.096*sin(swim))*spread;
float3 slope=(-side*.088*10.64*sin(sweep)+up*.096*12.3*cos(swim))*spread;
pos=aim*progress+wing*rise+drift*envelope;
float3 tangent=aim*(.63+u*(1.64-1.35*u))+wing*((4.-8.*u)*bow+lean*envelope)+drift*(4.-8.*u)+slope*envelope;
float growth=(saturate(((u)-(.0))/((.264)-(.0)))*saturate(((u)-(.0))/((.264)-(.0)))*(3.-2.*saturate(((u)-(.0))/((.264)-(.0)))));
float diameter=size*(29.+81.*growth)*(1.+.044*sin(phase+t*7.))*(.46+.54*(saturate(((1.-u)-(0.))/((.157)-(0.)))*saturate(((1.-u)-(0.))/((.157)-(0.)))*(3.-2.*saturate(((1.-u)-(0.))/((.157)-(0.))))));
"""
def layer(name,n,material,body,kind='sprite'):
    program=HEADER+body+'\nParticles.Position=pos;\nParticles.Color=shade;\n'
    if kind=='sprite':program+='Particles.SpriteSize=float2(sz,sz*aspect);\nParticles.SpriteRotation=rot;'
    return name,n,kind,material,program
def build():
    head=timecode()+path('fraction')
    yield layer('CrownedHeads',15,'Crown',head+"""
float3 dir=normalize(tangent);
pos+=up*diameter*.096-dir*diameter*.26;
tangent=lerp(tangent,unit*length(tangent),.235*growth);
sz=diameter*visible;aspect=2.04;
shade=float4(cobalt,gain,phase+t*1.59,visible);
Particles.Velocity=tangent;
""")
    yield layer('Aether',15,'Nimbus',head+"""
pos+=normalize(tangent)*diameter*.155;
sz=diameter*2.26*visible;
shade=float4(.86-.48*cobalt,.37+.15*cobalt,2.18,.59*gain*visible);
""")
    # Each strip follows previous positions of this particular drake.
    # A zero-width invisible pair isolates it from its neighbours.
    yield layer('ScaleMantles',15*67,'Mantle',timecode(67)+"""
float j=fmod(id,67.);
float s=saturate((j-1.)/64.);
float trailTime=min(.57,duration*.379);
float past=elapsed-s*trailTime;
"""+path('saturate(past/duration)')+"""
float gate=(saturate(((past)-(0.))/((.05)-(0.)))*saturate(((past)-(0.))/((.05)-(0.)))*(3.-2.*saturate(((past)-(0.))/((.05)-(0.)))))*(1.-(saturate(((past-duration)-(-.015))/((.065)-(-.015)))*saturate(((past-duration)-(-.015))/((.065)-(-.015)))*(3.-2.*saturate(((past-duration)-(-.015))/((.065)-(-.015))))));
gate*=saturate(1.-max(0.,hit)*6.7)*(.37+.63*saturate((1.-u)*8.));
float cap=step(.5,j)*step(j,65.5);
float width=(65.+115.*growth)*(1.-.31*s)*size;
shade=float4(s,phase+t*4.12,cobalt,cap*gain*gate*(saturate(((s)-(.0))/((.054)-(.0)))*saturate(((s)-(.0))/((.054)-(.0)))*(3.-2.*saturate(((s)-(.0))/((.054)-(.0)))))*(1.-(saturate(((s)-(.65))/((1.)-(.65)))*saturate(((s)-(.65))/((1.)-(.65)))*(3.-2.*saturate(((s)-(.65))/((1.)-(.65)))))));
Particles.RibbonWidth=cap*width*gate;
Particles.RibbonLinkOrder=id;
""",'ribbon')
    yield layer('Aftercurrent',15*53,'Veil',timecode(53)+"""
float j=fmod(id,53.);
float s=saturate((j-1.)/50.);
float lag=min(duration*.71,.79);
float past=elapsed-s*lag;
"""+path('saturate(past/duration)')+"""
float gate=saturate(past*29.)*saturate(1.-max(0.,hit)*2.57)*saturate(1.-max(0.,past-duration)*48.);
float cap=step(.5,j)*step(j,51.5);
float widen=1.-.53*s;
float width=(61.+90.*growth)*widen*size;
shade=float4(s,phase+3.46*t,cobalt,cap*gate*gain*saturate(s*22.)*saturate(3.4-3.4*s));
Particles.RibbonWidth=cap*width*gate;
Particles.RibbonLinkOrder=id;
""",'ribbon')
    yield layer('RuneEchoes',15*4,'Sigil',timecode(4)+"""
float birth=.105+.22*fmod(id,4.)+r2*.087;
float life=elapsed-birth*duration;
"""+path('birth')+"""
float lift=(r0>.5?1.:-1.)*(34.+r1*38.);
pos+=up*(lift+max(0.,life)*(43.+35.*r2))+side*(r0-.5)*107.-unit*life*52.;
float runeLife=(saturate(((life)-(.0))/((.11)-(.0)))*saturate(((life)-(.0))/((.11)-(.0)))*(3.-2.*saturate(((life)-(.0))/((.11)-(.0)))))*(1.-(saturate(((life)-(.18))/((.51)-(.18)))*saturate(((life)-(.18))/((.51)-(.18)))*(3.-2.*saturate(((life)-(.18))/((.51)-(.18))))));
sz=(22.+r0*26.)*runeLife*size;
shade=float4(r1,phase+t*.81,1.,runeLife*gain);
rot=28.+r0*49.+life*62.;
""")
    yield layer('StarDust',15*41,'Glint',timecode(41)+"""
float birth=(fmod(id,41.)+.28+r2*.38)/41.;
float life=elapsed-birth*duration;
"""+path('birth')+"""
float dist=(.24+.76*r1)*(68.+max(life,0.)*165.);
float angle=r0*6.283185+max(life,0.)*1.75;
pos+=side*(dist*cos(angle))+up*(dist*sin(angle)+life*life*48.)-unit*(life*54.);
float twinkle=.64+.36*sin(31.*life+r0*17.);
float fade=saturate(life*33.)*saturate((.32+.22*r0-life)*5.0);
sz=(7.+r2*r2*21.+step(.94,r0)*34.)*fade*size*(.6+.56*twinkle);
shade=float4(r1<.16?float3(1.52,.74,2.65):(r1<.53?float3(.32,.19,2.7):float3(1.54,.17,2.87)),gain*2.02*twinkle*fade);
rot=19.*sin(phase+r0)+life*18.;
""")
    yield layer('Channel',3,'Nimbus',"""
float power=saturate(t*6.5)*saturate((2.17-t)*5.);
float beat=.5+.5*cos((t-.21)*15.708);
pos=float3(-4.,0.,0.)+float3(-11.,sin(id*3.14159+1.57)*25.,4.)*step(.5,id);
sz=power*(id<.5?(161.+8.*beat):58.)*size;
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
    yield layer('ContactBloom',15,'Nimbus',timecode()+"""
pos=aim+float3(-6.,sin(phase)*12.,cos(phase)*12.);
float f=saturate(hit*65.)*saturate(1.-hit*3.34);
sz=(245.+max(hit,0.)*310.)*size*f;
shade=float4(1.65,1.01,2.51,f*gain*1.49);
""")
    yield layer('Splinters',15*8,'Glint',timecode(8)+"""
float angle=r0*6.283185;
float h=max(0.,hit);
pos=aim+float3(-r2*.87,sin(angle),cos(angle))*(h*(190.+r1*287.))+float3(0.,0.,-315.*h*h);
float f=saturate(h*49.)*saturate(1.-h*(2.15+r0));
sz=(22.+r2*45.)*f*size;rot=angle*57.296+t*38.;
shade=float4(r1<.23?float3(1.46,.97,2.83):float3(1.41,.26,3.04),f*gain);
""")
    yield layer('SpellLight',16,'',timecode()+path('fraction')+"""
float hand=step(14.5,id);
float power=saturate(t*7.)*saturate((2.14-t)*5.);
float glow=visible*.84+saturate(hit*82.)*saturate(1.-hit*5.)*1.6;
pos=lerp(pos,float3(0.,0.,0.),hand);
shade=float4(lerp(float3(6.97-3.*cobalt,.83+.72*cobalt,16.7)*glow,float3(6.82,1.21,13.61)*power,hand)*gain,1.);
Particles.LightRadius=lerp(362.,272.,hand);
""",'light')
