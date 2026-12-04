"""Unlit water shaders. The packed field is periodic across both axes."""
mat('Slate',"""
float wall=step(320.,Pws.x)*step(.2,Pws.z);
float2 p=float2(Pws.y,lerp(Pws.x,Pws.z,wall))/37.;
float2 q=abs(frac(p+.5)-.5);
float2 px=max(fwidth(p),.0001);
float2 strokes=1.-smoothstep(.002,.006+px*.68,q);
float grid=max(strokes.x,strokes.y);
float2 mark=abs(frac(p/5.+.5)-.5)*5.;
float heavy=1.-smoothstep(.006,.012+px.x*.7,min(mark.x,mark.y));
float2 v=p-float2(0.,6.);
float r=length(v);
float arc=1.-smoothstep(.006,.016+px.x,min(abs(r-5.),abs(r-2.5)));
float crosshair=1.-smoothstep(.005,.015+px.x,abs(abs(v.x)-abs(v.y)));
float spoke=1.-smoothstep(.009,.02+px.x,abs(v.x));
float tick=(1.-smoothstep(.008,.017+px.x,abs(frac(v.x*8.+.5)-.5)/8.))*step(.53,p.y)*step(p.y,.69+.14*step(.98,frac(v.x+.01)));
float2 corner=abs(v)-float2(7.6,5.45);
float frame=1.-smoothstep(.015,.062+px.x,abs(max(corner.x,corner.y)));
float dash=spoke*step(.54,frac(v.y*3.));
float2 lab=frac((v+float2(1.25,1.25))/2.5)-.5;
float stamp=1.-smoothstep(.002,.005+px.x*.36,abs(length(lab)-.065));
float detail=(arc+.6*crosshair+.6*stamp)*step(max(corner.x,corner.y),0.)+frame+tick+dash;
float3 slate=lerp(float3(.063,.091,.124),float3(.048,.068,.092),wall);
float falloff=1.-.23*saturate(length(v*float2(.087,.079)));
float3 col=slate*falloff*(1.-.62*max(grid,.61*heavy))*(1.-.5*saturate(detail)*wall);
return float4(col,1.);
""",'opaque')

exec((home/'Authoring'/'vortex.py').read_text('utf8'))

mat('Globe',"""
float t=Tint.r;
float3 N=normalize(Nrm);
float mu=saturate(dot(N,Eye));
float2 p=float2(UV.x*2.-.208*t,UV.y*1.13+.058*sin(t*2.1));
float4 n=Texture2DSample(Flow,FlowSampler,p*.5+float2(.037*t,.066*t)).rgba-.5;
float4 k=Texture2DSample(Flow,FlowSampler,p+float2(-.041*t,.057*t)+.096*n.rg).rgba-.5;
float4 f=Texture2DSample(Flow,FlowSampler,2.*p+.104*k.rg+float2(.082*t,-.071*t)).rgba-.5;
float3 B=normalize(N+float3(n.r,k.g,n.g)*.29+f.rgb*.045);
float facing=saturate(dot(B,Eye));
float fres=pow(1.-mu,3.6);
float a=UV.x*6.2831853;
float lat=UV.y+.091*n.r+.048*k.g+.009*f.g+.002*f.a;
float phase=lat*38.+1.35*sin(a*2.-t*1.43)+t*2.1+.44*sin(a*5.+lat*11.+t);
float ridge=abs(sin(phase*.5));
float radialAA=clamp(fwidth(phase)*.21,.027,.16);
float fine=1.-smoothstep(.014,.03+radialAA,ridge);
float thread=exp(-ridge*ridge*77.);
float facets=saturate(.51+1.7*k.r+1.36*n.g+.63*f.r);
float fork=abs(sin(phase*.5+.44*k.r+.21*sin(a*3.+t*2.)));
float sister=exp(-fork*fork*542.)*saturate(k.g*3.+.11);
float field=k.r+.51*n.g+.133*f.b;
float web=exp(-abs(field)*106.)*saturate(.1+n.b*1.34)*(.24+.76*facets);
float3 L=normalize(Eye+float3(.04,.34,.24));
float caustic=pow(saturate(dot(L,B)),118.);
float broad=pow(saturate(dot(L,B)),17.);
float low=pow(saturate(dot(normalize(Eye-float3(0.,.48,.53)),B)),38.);
float band=exp(-pow(abs(facing-.37)*18.,2.))*saturate(.31+1.8*n.g);
float depth=saturate(.48+.47*n.r+.32*k.r-.37*N.z+.1*mu);
float3 transmitted=Behind.rgb*float3(.44,1.21,1.54);
float3 ocean=lerp(float3(.001,.026,.093),float3(.012,.235,.49),depth);
float3 col=transmitted*.79+ocean*(.51+.53*depth);
col+=float3(.024,.31,.57)*pow(saturate(-B.z),3.)*(.58+n.r);
col+=float3(.038,.209,.53)*exp(-ridge*ridge*7.)*facets;
col+=float3(.26,.78,1.24)*(fres*(.54+1.1*k.g)+.23*band+.47*low);
col+=float3(.32,.57,.74)*broad+float3(1.22,1.28,1.38)*3.9*caustic;
float threads=(4.82*fine+.94*thread)*facets+1.66*sister+2.4*web;
col+=float3(.94,1.24,1.36)*threads;
float opacity=saturate(.31+.26*depth+.32*fres+.41*band+.6*caustic+.13*broad+.64*threads);
return float4(col*Tint.g,Tint.a*opacity);
""",'alpha',"""
float a=UV.x*6.2831853;float h=UV.y*3.141593;float t=Tint.r;
float u=sin(4.*a+7.*h-3.4*t)+.39*sin(9.*a-12.*h+4.3*t)+.14*cos(16.*a+5.*t+25.*h);
return NormalWS*(sin(h)*u*1.06+.64*sin(9.*h+3.1*t));
""")
exec((home/'Authoring'/'ribbon.py').read_text('utf8'))
mat('Crown',"""
float t=Tint.r;
float2 p=float2(UV.x*3.-t*.25,UV.y*.53-t*.65);
float4 n=Texture2DSample(Flow,FlowSampler,p).rgba-.5;
float4 k=Texture2DSample(Flow,FlowSampler,p*2.+n.rg*.15).rgba-.5;
float v=UV.y+.203*n.r+.147*k.g+.068*k.b;
float lip=smoothstep(.61,.93,v);
float foam=saturate(.24+1.62*n.g+.58*k.b+lip);
float3 col=lerp(float3(.014,.175,.71),float3(.19,1.04,1.96),foam);
return float4(Tint.g*col,Tint.a*(.18+.53*foam)*smoothstep(.02,.28,v)*(1.-smoothstep(.84,1.04,v)));
""",'alpha')
mat('Pearl',"""
float2 p=(UV-.5)*2.;
float t=Tint.r;
float4 k=Texture2DSample(Flow,FlowSampler,UV*.235+float2(Tint.b+.132*t,.088*t)).rgba-.5;
p+=k.rg*.088;
float r=length(p);
float z=sqrt(saturate(1.-dot(p,p)*1.57));
float3 N=normalize(float3(p*1.25,z));
float fres=pow(1.-z,1.33);
float glint=pow(saturate(dot(N,normalize(float3(-.46,-.62,1.)))),74.);
float lens=saturate(.5+.53*N.y+.29*N.x+.57*k.g);
float lip=exp(-pow(abs(r-.696)*21.,2.));
float arc=exp(-pow(abs(length(p-float2(.04,-.086))-.59)*12.,2.))*smoothstep(-.31,.57,p.y);
float3 c=lerp(float3(.004,.074,.249),float3(.036,.69,1.32),lens*lens);
c+=float3(.34,1.16,1.8)*(.61*lip+.7*arc+.65*fres);
c+=float3(3.6,4.23,4.75)*glint;
float opacity=(1.-smoothstep(.714,.84,r))*saturate(.43+.4*lens+.58*lip+.7*glint+.28*arc);
return float4(Tint.g*c,Tint.a*opacity);
""",'alpha')
mat('Glow',"""
float r=length(UV*2.-1.);
return float4(float3(.008,.117,.367)*Tint.g,Tint.a*exp(-6.1*r*r)*(1.-smoothstep(.67,1.,r)));
""")
mat('Spray',"""
float2 p=UV*2.-1.;
float r=dot(p,p);
float g=saturate(1.-r);
float pulse=.6+.4*sin(29.*Tint.r+63.*Tint.b);
return float4(Tint.g*lerp(float3(.24,.83,2.26),float3(3.5,4.72,6.4),pulse),Tint.a*g*g);
""")
mat('Filament',"""
return float4(Tint.g*float3(.17,.65,1.52),Tint.a*(.73+.26*sin(UV.y*3.14159)));
""")
mat('Bounce',"""
float2 p=(UV-.5)*2.;
float r=length(p);
float3 c=float3(.005,.048,.125)*exp(-r*r*3.3)*smoothstep(.07,.48,r);
float splash=exp(-21.*(Tint.r-.83)*(Tint.r-.83));
return float4(Tint.g*c*(1.+.8*splash),Tint.a*(1.-smoothstep(.76,.995,r)));
""")
mat('Lace',"""
float t=Tint.r;
float2 p=float2(UV.x*2.-t*.22,UV.y+.057*t);
float4 n=Texture2DSample(Flow,FlowSampler,p+float2(.12*t,.09*t)).rgba-.5;
float4 k=Texture2DSample(Flow,FlowSampler,p*2.+.115*n.rg+float2(.05*t,-.16*t)).rgba-.5;
float4 micro=Texture2DSample(Flow,FlowSampler,p*3.+.08*k.gb).rgba-.5;
float edge=1.-saturate(abs(dot(normalize(Nrm),Eye)));
float v=UV.y+.077*n.r+.045*k.g+.012*micro.b;
float fold=sin(28.*v+t*3.6+sin(UV.x*12.566-3.*t));
float fil=exp(-abs(fold)*17.);
float breaks=saturate(.24+1.73*n.g+.81*k.g+1.13*micro.r);
float fissure=exp(-abs(n.b+.47*k.r+.23*micro.b)*81.);
float frost=pow(edge,2.1)*saturate(.16+k.b*2.7+micro.a*1.2);
float amount=(fil*.74+fissure*.067)*breaks*(.22+edge*1.3)+frost*.009;
return float4(float3(2.7,3.4,4.52)*Tint.g,Tint.a*saturate(amount)*smoothstep(.01,.09,UV.y)*(1.-smoothstep(.93,1.,UV.y)));
""",'add',"""
float a=UV.x*6.2831853;float h=UV.y*3.141593;float t=Tint.r;
float w=sin(5.*a-9.*h-4.*t)+.61*cos(9.*a+16.*h+4.7*t)+.27*sin(17.*a+22.*h-8.*t);
return NormalWS*(sin(h)*w*2.41+1.32*sin(11.*h+6.2*t));
""")

exec((home/'Authoring'/'surface_fx.py').read_text('utf8'))
exec((home/'Authoring'/'forest.py').read_text('utf8'))
