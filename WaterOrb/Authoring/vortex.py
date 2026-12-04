"""Moving water surface. The displaced scene lookup keeps the ground visible under the wake."""
poolField="""
float t=Tint.r;
float2 p=(UV-.5)*5.;
float r=length(p);
float2 radial=p/max(.001,r);
float2 tangent=float2(-radial.y,radial.x);
float timeFlow=1.63*t+.16*sin(2.7*t);
float theta=timeFlow-4.32*r+.51;
float2 s=float2(cos(theta),sin(theta));
float2 q=float2(dot(p,s),dot(p,float2(-s.y,s.x)));
float4 n=Texture2DSample(Flow,FlowSampler,q*.197+float2(.047*t,.192)).rgba-.5;
float4 k=Texture2DSample(Flow,FlowSampler,q*.336+.076*n.gr+float2(-.044*t,.058*t)).rgba-.5;
float2 ray=q/max(r,.003);
float3 triple=float3(ray.x*(4.*ray.x*ray.x-3.),ray.y*(3.-4.*ray.y*ray.y),0.);
float bend=1.04*n.r+.74*k.g+.36*sin(6.8*r-.75)+.18*sin(13.*r+.9*t);
float swell=triple.x*cos(bend)-triple.y*sin(bend);
float rad=r+.182*n.g+.084*k.r;
float span=smoothstep(.05,.32,rad)*(1.-smoothstep(.8,1.17,rad));
float edge=1.-smoothstep(.89,1.27,rad);
float ridge=saturate(.5+.5*swell);
float2 slope=(radial*(.19*n.g+.125*k.r+.254*(ridge-.43))+.117*k.gb+.091*n.rg+tangent*.094*n.b)*(.18+.82*span);

"""
poolOffset=poolField+"""
float2 dx=ddx(p);
float2 dy=ddy(p);
float determinant=dx.x*dy.y-dx.y*dy.x;
float2 pixels=float2(slope.x*dy.y-slope.y*dy.x,dx.x*slope.y-dx.y*slope.x);
pixels*=RefractionGain*.215*sign(determinant)/max(.000001,abs(determinant));
return clamp(pixels*View.ViewSizeAndInvSize.zw,-.022,.022)*edge;
"""
mat('Vortex',poolField+"""
float4 f=Texture2DSample(Flow,FlowSampler,.57*q+.09*k.gr+float2(.058*t,-.041*t)).rgba-.5;
float phase=rad*28.-1.64*t+2.1*n.r+.74*k.g+.66*swell;
float ring=pow(.5+.5*cos(phase),11.);
float taper=exp(-pow(abs(rad-.91)*6.7,2.));
float foam=1.-smoothstep(.72,1.34,t);
float stripes=pow(ridge,4.3)*span;
float thread=exp(-abs(swell-.76+.16*k.r+.09*f.g)*31.)*span;
float interlace=exp(-abs(n.g+.63*k.r+.23*f.g+.17*swell)*58.);
float fold=interlace*span*saturate(.24+1.28*k.g+.84*n.r);
float flicker=saturate(.38+.89*k.r+.9*f.g+.67*n.b);
float edgewave=abs(rad-.984-.021*sin(timeFlow*1.7+6.*n.g)-.021*f.g);
float rim=exp(-edgewave*84.)*saturate(.35+1.8*n.r+.94*k.g);
float spec=pow(saturate(.53+1.26*slope.x+.65*slope.y+.33*f.b),7.)*span;
float2 drift=Texture2DSample(Flow,FlowSampler,p*.345+.14*slope+.072*t).gb-.5;
float iris=saturate(.47+.37*ray.y+.7*n.r+.39*k.g);
float3 ice=lerp(float3(.025,.204,.74),float3(.018,.677,.82),iris);
float3 tint=lerp(float3(.72,.92,1.21),float3(.56,1.16,1.32),iris);
float3 c=Behind.rgb*tint;
c+=float3(.002,.027,.085)*edge+ice*(.043*edge+.31*stripes+.079*taper);
c+=lerp(float3(.41,.093,1.4),float3(.016,.44,.91),iris)*(.45*ring*taper+.051*span);
c+=float3(.084,.96,1.69)*(thread*.81+fold*.85+ring*.24*span)*(.27+flicker);
c+=float3(.58,1.42,2.46)*(rim*.93+spec*1.52+.19*stripes*flicker)*(1.+.63*foam);
c+=float3(.036,.36,.48)*pow(saturate(.28+.83*drift.x+.74*drift.y),3.)*edge;
float opacity=(.41*FilmGain+.19*stripes+.14*taper+.34*rim+.36*spec+.28*thread+.17*fold)*edge;
return float4(c*Tint.g,saturate(opacity)*Tint.a);
""",'alpha',"""
float2 p=(UV-.5)*5.;
float r=length(p);
float t=Tint.r;
float a=atan2(p.y,p.x+.00001);
float phase=3.*(a-1.63*t-.16*sin(2.7*t)+4.32*r-.51);
float w=smoothstep(.04,.28,r)*(1.-smoothstep(.78,1.24,r));
float z=.42*cos(phase)+.18*cos(phase*2.+1.8)+.15*sin(28.*r-1.64*t+.63*cos(phase));
return NormalWS*z*w;
""")

mat('SpiralLip',"""
float t=Tint.r;
float u=UV.x;
float v=UV.y;
float2 p=float2(1.62*u+.42*t+Tint.b,v*.26+.24*Tint.b);
float4 n=Texture2DSample(Flow,FlowSampler,p).rgba-.5;
float4 k=Texture2DSample(Flow,FlowSampler,p*float2(2.87,1.68)+.137*n.rg-float2(.16*t,.032*t)).rgba-.5;
float4 f=Texture2DSample(Flow,FlowSampler,p*float2(4.4,2.11)+.118*k.rg+float2(.14*t,.128*t)).rgba-.5;
float y=v-.575+.30*n.r+.11*k.g+.041*f.r+.051*sin(23.*u+2.7*t);
float focus=.5+.5*sin(11.6*u+1.76*t+Tint.b*13.4+1.6*n.g);
float shape=smoothstep(.04,.24,u)*(1.-smoothstep(.74,.991,u))*smoothstep(.0,.15,v)*(1.-smoothstep(.825,1.,v));
float hot=saturate(.49+n.g*1.91+.94*k.r+.52*f.b);
float filament=exp(-pow(abs(y)*35.,2.));
float split=exp(-pow(abs(y+.174+.13*k.r-.094*n.r)*48.,2.));
float tail=exp(-pow(abs(y-.09+.18*n.g)*19.,2.));
float wave=exp(-y*y*11.);
float broken=saturate(.38+1.73*k.g+1.34*f.b);
float glint=pow(saturate(.48+1.22*n.g+1.1*k.g+.56*f.a),4.);
float grazing=pow(1.-saturate(abs(dot(normalize(Nrm),Eye))),2.);
float3 violet=float3(.331,.096,1.13);
float3 aqua=float3(.011,.94,1.14);
float3 hue=lerp(violet,aqua,saturate(.48+.57*sin(8.*u+Tint.b*8.+t*1.5)+.54*n.g));
float3 c=hue*(.19+.71*hot+.22*focus)*wave+float3(.029,.268,.85)*tail;
c+=float3(.26,.93,1.52)*(filament*(.66+1.94*hot)+split*(.21+.91*broken)+grazing*.81);
c+=CrestGain*float3(1.97,2.52,2.71)*glint*(.32*wave+.53*filament+.28*tail);
float facets=pow(saturate(.39+.86*k.b+1.13*f.a+.45*f.r),4.);
float fringe=exp(-pow(abs(y+.31+.16*k.g)*29.,2.))*smoothstep(.01,.27,n.g+.4*k.b);
c+=CrestGain*(float3(.29,1.1,2.19)*fringe+float3(1.84,2.65,2.45)*facets*wave);
float cover=shape*saturate(.21*fringe+.18*wave+.39*hot*wave+.14*focus*wave+.53*filament+.52*split+.33*glint+.38*grazing);
return float4(Tint.g*c,Tint.a*cover);
""",'alpha',"""
float t=Tint.r;
float a=UV.x*6.2831853;
float m=sin(3.14159*UV.x)*sin(3.14159*UV.y);
float roll=sin(3.*a+4.6*t+Tint.b*6.28)+.44*cos(9.*a+5.1*t+3.1*UV.y);
float side=cos(2.*a-2.3*t+5.83*Tint.b)+.52*sin(5.*a+3.7*t+6.*Tint.b);
float phi=-4.08*UV.x-.19*sin(6.4*UV.x)+1.63*t+.16*sin(2.7*t)+Tint.b*6.271;
float pulse=sin(3.14159*UV.x);
return NormalWS*(roll*m*1.51)+float3(cos(phi),sin(phi),0.)*(pulse*side*2.2);
""")
mat('Prism',"""
float2 p=(UV-.5)*2.;
float d=dot(p,p);
float glow=exp(-6.*d);
float pin=exp(-81.*d);
float flare=exp(-13.*min(abs(p.x),abs(p.y)))*exp(-4.6*d)*smoothstep(.76,.98,Tint.b);
float3 col=lerp(float3(.048,1.18,1.43),float3(.81,.72,2.19),Tint.b);
col=col*(.13*glow+1.12*flare)+float3(2.65,3.68,4.24)*pin;
return float4(col*Tint.g,Tint.a*(1.-smoothstep(.7,1.,d)));
""")
