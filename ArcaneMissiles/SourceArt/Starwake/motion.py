"""Starwake • three lanes, five staggered waves. All layers share one analytic trajectory in emitter space."""
HEADER="""
float t=Particles.Age;
float id=(float)Particles.UniqueID;
float r0=frac(sin(id*12.337+2.311)*4631.383);
float r1=frac(sin(id*41.871+1.573)*3681.863);
float r2=frac(sin(id*26.931+.812)*3867.573);
float3 aim=User.AimOffset;
float gain=clamp(User.Radiance,0.,3.);
float coverage=saturate(User.Opacity)*saturate(gain*16.)*saturate((length(aim)-6.)*.05);
float size=clamp(User.DragonScale,.05,3.)*clamp(length(aim)/515.,.32,1.);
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
float startAt=.16+wave*.422+delay;
float elapsed=t-startAt;
coverage*=step(startAt,User.ReleaseWindow);
float timing=lane<.5?.985:(lane<1.5?(1.038+.092*flip):.924);
float duration=clamp(User.FlightSeconds,.32,1.16)*(timing+.026*sin(phase+1.37));
float hit=elapsed-duration;
float visible=saturate(elapsed*18.)*saturate(-hit*23.);
float fraction=saturate(elapsed/duration);
float cobalt=saturate((lane<.5?(.32+.65*flip):(lane<1.5?.78*flip:.94-.71*flip))+User.HueBias);
"""
# A moving lateral wave and a vertical wave of different wavelengths travel
# down the spine. The wave envelopes and the flight curve meet both endpoints.
def path(u):
    return 'float u='+u+';\n'+"""
float3 unit=normalize(aim+float3(.001,0.,0.));
float3 side=abs(unit.z)>.999?float3(0.,1.,0.):normalize(float3(-unit.y,unit.x,0.)+float3(0.,.000001,0.));
float3 up=cross(unit,side);
float by=lane<.5?(-.83-.08*flip):(lane<1.5?.24:1.073);
float bz=lane<.5?(.587+.275*flip):(lane<1.5?(.676-.221*flip):.054);
float bend=.038*sin(wave*2.40);
float spread=clamp(User.ArcSpread,0.,650.)*min(1.,length(aim)/1010.);
float flow=clamp(User.Undulation,0.,1.6);
float3 wing=(side*(by*cos(bend)-bz*sin(bend))+up*(bz*cos(bend)+by*sin(bend)))*spread;
float progress=u*(.63+u*(.82-.45*u));
float envelope=4.*u*(1.-u);
float lean=lane<.5?(-.54+.74*flip):-.40;
float bow=1.+lean*(u-.5);
float rise=envelope*bow;
float swim=12.3*u-5.65*t+phase;
float sweep=10.64*u-4.1*t+phase*1.347;
float3 drift=(side*.088*cos(sweep)+up*.107*sin(swim))*spread*flow;
float3 slope=(-side*.088*10.64*sin(sweep)+up*.107*12.3*cos(swim))*spread*flow;
pos=aim*progress+wing*rise+drift*envelope;
float3 tangent=aim*(.63+u*(1.64-1.35*u))+wing*((4.-8.*u)*bow+lean*envelope)+drift*(4.-8.*u)+slope*envelope;
float growth=(saturate(((u)-(.0))/((.264)-(.0)))*saturate(((u)-(.0))/((.264)-(.0)))*(3.-2.*saturate(((u)-(.0))/((.264)-(.0)))));
float diameter=size*(26.+80.*growth)*(1.+.044*sin(phase+t*7.))*(.46+.54*(saturate(((1.-u)-(0.))/((.157)-(0.)))*saturate(((1.-u)-(0.))/((.157)-(0.)))*(3.-2.*saturate(((1.-u)-(0.))/((.157)-(0.))))));
"""
def layer(name,n,material,body,kind='sprite'):
    program=HEADER+body
    if name in ('Gather','Channel'):
        program+='\ncoverage*=saturate((User.ReleaseWindow-t)*7.);'
    if kind=='light':
        program+='\nshade.rgb*=coverage; Particles.LightRadius*=saturate(coverage*10.);'
    else:
        if kind=='ribbon':
            program+='\nshade.a*=clamp(User.TrailStrength,0.,1.65); Particles.RibbonWidth*=saturate(coverage*10.);'
        else:program+='\nsz*=saturate(coverage*10.);'
        program+='\nshade.a*=coverage;'
    program+='\nParticles.Position=pos;\nParticles.Color=shade;\n'
    if kind=='sprite':program+='Particles.SpriteSize=float2(sz,sz*aspect);\nParticles.SpriteRotation=rot;'
    return name,n,kind,material,program
def layers():
    head=timecode()+path('fraction')
    yield layer('CrownedHeads',15,'Crown',head+"""
float3 dir=normalize(tangent+float3(.00001,0.,0.));
pos+=up*diameter*.096-dir*diameter*.26;
tangent=lerp(tangent,unit*length(tangent),.235*growth);
sz=diameter*visible;aspect=2.04;
shade=float4(cobalt,gain,phase+t*1.59,visible);
Particles.Velocity=tangent;
""")
    yield layer('Aether',15,'Nimbus',head+"""
pos+=normalize(tangent+float3(.00001,0.,0.))*diameter*.155;
sz=diameter*1.92*visible;
shade=float4(.86-.48*cobalt,.37+.15*cobalt,2.18,.45*gain*visible);
""")
    # Each strip follows previous positions of this particular drake.
    # A zero-width invisible pair isolates it from its neighbours.
    yield layer('ScaleMantles',15*35,'Mantle',timecode(35)+"""
float j=fmod(id,35.);
float s=saturate((j-1.)/32.);
float trailTime=min(.57,duration*.379);
float past=elapsed-s*trailTime;
"""+path('saturate(past/duration)')+"""
float gate=(saturate(((past)-(0.))/((.05)-(0.)))*saturate(((past)-(0.))/((.05)-(0.)))*(3.-2.*saturate(((past)-(0.))/((.05)-(0.)))))*(1.-(saturate(((past-duration)-(-.015))/((.065)-(-.015)))*saturate(((past-duration)-(-.015))/((.065)-(-.015)))*(3.-2.*saturate(((past-duration)-(-.015))/((.065)-(-.015))))));
gate*=saturate(1.-max(0.,hit)*6.7)*(.32+.68*saturate((1.-u)*8.));
float cap=step(.5,j)*step(j,33.5);
float width=(55.+94.*growth)*(1.-.31*s)*size;
shade=float4(s,phase+t*4.12,cobalt,cap*gain*gate*(saturate(((s)-(.0))/((.054)-(.0)))*saturate(((s)-(.0))/((.054)-(.0)))*(3.-2.*saturate(((s)-(.0))/((.054)-(.0)))))*(1.-(saturate(((s)-(.65))/((1.)-(.65)))*saturate(((s)-(.65))/((1.)-(.65)))*(3.-2.*saturate(((s)-(.65))/((1.)-(.65)))))));
Particles.RibbonWidth=cap*width*gate;
Particles.RibbonLinkOrder=id;
""",'ribbon')
    yield layer('Aftercurrent',15*23,'Veil',timecode(23)+"""
float j=fmod(id,23.);
float s=saturate((j-1.)/20.);
float lag=min(duration*.59,.685);
float past=elapsed-s*lag;
"""+path('saturate(past/duration)')+"""
float gate=saturate(past*29.)*saturate(1.-max(0.,hit)*2.57)*saturate(1.-max(0.,past-duration)*48.);
float cap=step(.5,j)*step(j,21.5);
float widen=1.-.53*s;
float width=(47.+59.*growth)*widen*size;
shade=float4(s,phase+3.46*t,cobalt,cap*gate*gain*.69*saturate(s*22.)*saturate(3.4-3.4*s));
Particles.RibbonWidth=cap*width*gate;
Particles.RibbonLinkOrder=id;
""",'ribbon')
    yield layer('RuneEchoes',15*2,'Sigil',timecode(2)+"""
float birth=.18+.427*fmod(id,2.)+r2*.087;
float life=elapsed-birth*duration;
"""+path('birth')+"""
float lift=(r0>.5?1.:-1.)*(34.+r1*38.);
pos+=up*(lift+max(0.,life)*(43.+35.*r2))+side*(r0-.5)*107.-unit*life*52.;
float runeLife=(saturate(((life)-(.0))/((.11)-(.0)))*saturate(((life)-(.0))/((.11)-(.0)))*(3.-2.*saturate(((life)-(.0))/((.11)-(.0)))))*(1.-(saturate(((life)-(.18))/((.51)-(.18)))*saturate(((life)-(.18))/((.51)-(.18)))*(3.-2.*saturate(((life)-(.18))/((.51)-(.18))))));
sz=(22.+r0*26.)*runeLife*size;
shade=float4(r1,phase+t*.81,1.,runeLife*gain);
rot=28.+r0*49.+life*62.;
""")
    yield layer('StarDust',15*15,'Glint',timecode(15)+"""
float birth=(fmod(id,15.)+.28+r2*.38)/15.;
float life=elapsed-birth*duration;
"""+path('birth')+"""
float dist=(.24+.76*r1)*(68.+max(life,0.)*165.);
float angle=r0*6.283185+max(life,0.)*1.75;
pos+=side*(dist*cos(angle))+up*(dist*sin(angle)+life*life*48.)-unit*(life*54.);
float twinkle=.64+.36*sin(31.*life+r0*17.);
float fade=saturate(life*33.)*saturate((.32+.22*r0-life)*5.0);
sz=(9.+r2*r2*19.+step(.89,r0)*34.)*fade*size*(.6+.56*twinkle);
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
    yield layer('Gather',16,'Glint',"""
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
sz=(214.+max(hit,0.)*250.)*size*f;
shade=float4(1.65,1.01,2.51,f*gain*1.08);
""")
    yield layer('Splinters',15*5,'Glint',timecode(5)+"""
float angle=r0*6.283185;
float h=max(0.,hit);
pos=aim+float3(-r2*.87,sin(angle),cos(angle))*(h*(190.+r1*287.))+float3(0.,0.,-315.*h*h);
float f=saturate(h*49.)*saturate(1.-h*(2.15+r0));
sz=(22.+r2*45.)*f*size;rot=angle*57.296+t*38.;
shade=float4(r1<.23?float3(1.46,.97,2.83):float3(1.41,.26,3.04),f*gain);
""")
    yield layer('SpellLight',6,'',timecode().replace('floor(id/1.0)','min(id,4.)*3.+2.')+path('fraction')+"""
float hand=step(4.5,id);
coverage=lerp(coverage,saturate(User.Opacity)*saturate((User.ReleaseWindow-t)*7.)*saturate((length(aim)-6.)*.05),hand);
float power=saturate(t*7.)*saturate((2.14-t)*5.);
float glow=visible*.94+saturate(hit*82.)*saturate(1.-hit*5.)*1.6;
pos=lerp(pos,float3(0.,0.,0.),hand);
shade=float4(lerp(float3(7.9-3.*cobalt,1.27+1.3*cobalt,18.2)*glow,float3(6.82,1.21,13.61)*power,hand)*gain,1.);
Particles.LightRadius=lerp(340.,236.,hand);
""",'light')

# Lite removes entire renderers and uses a shorter strip. Never just hide
# hundreds of CPU particles behind a zero alpha to implement a cheaper tier.
def build(lite=False):
    for name,n,kind,material,program in layers():
        if lite:
            if name not in ('CrownedHeads','ScaleMantles','Channel','ContactBloom','Splinters'): continue
            if name=='ScaleMantles':
                n=15*23
                material='MantleLite'
                program=program.replace('id/35.0','id/23.0').replace('id,35.','id,23.').replace('/32.','/20.').replace('step(j,33.5)','step(j,21.5)')
        yield name,n,kind,material,program
