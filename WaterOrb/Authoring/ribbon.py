"""Transparent water stream. Back pass, globe, then front pass, all after DOF."""
orbitOffset="""
float3 right=normalize(cross(Eye,float3(0.,0.,1.))+.00001);
float3 up=normalize(cross(right,Eye));
float3 N=normalize(Nrm);
float facing=abs(dot(N,Eye));
float2 projected=float2(dot(N,right),-dot(N,up));
float z=frac(Tint.b*.5)*2.;
float2 surf=Texture2DSample(Flow,FlowSampler,float2(UV.x*2.+lerp(.41,-.44,z)*Tint.r,UV.y)).rg-.5;
return (-projected*.0152+.004*surf)*smoothstep(.0,.29,facing)*LensGain*clamp(WidthFactor,.32,1.16);
"""
# One continuous width profile around each ring, mirrored to match its tilt.
# Both joins have zero slope, including the wrap from 1 back to 0.
streamWidth="""
float side=frac(Tint.b*.5)*2.;
float phase=lerp(.26,.74,side);
float arc=frac((phase-UV.x)*(1.-2.*side));
float u=saturate(min(arc/.72,(1.-arc)/.28));
float ramp=u*u*(3.-2.*u);
return lerp(clamp(HeadWidth,.2,1.8),clamp(TailWidth,.18,1.8),ramp);
"""
mat('Ribbon',"""
float t=Tint.r;
float back=step(1.5,Tint.b);
float side=Tint.b-2.*back;
float a=UV.x*6.2831853;
float v=UV.y*6.2831853;
float u=UV.x+t*lerp(.221,-.193,side);
float2 p=float2(u*2.,UV.y);
float4 n=Texture2DSample(Flow,FlowSampler,p*float2(1.,1.)+float2(.017*t,.104*t)).rgba-.5;
float4 k=Texture2DSample(Flow,FlowSampler,p*float2(2.,1.)+.049*n.rg+float2(.079*t,-.038*t)).rgba-.5;
float3 N=normalize(Nrm);
float3 radial=normalize(Pws-Centre);
float towards=dot(radial,Eye);
float nearPass=smoothstep(-.117,.117,towards);
float passAlpha=lerp(nearPass,1.-nearPass,back);
// Project the eye onto the section plane. At the curved ends a raw
// Fresnel term would saturate the entire tube, including its clear core.
float3 axis=normalize(ddx(Pws)*ddy(UV.y)-ddy(Pws)*ddx(UV.y)+float3(.0000001,0.,0.));
float perpendicular=length(cross(axis,Eye));
float mu=saturate(abs(dot(N,Eye))/max(.255,lerp(1.,perpendicular,.88)));
float fres=pow(1.-mu,3.3);
float s=v+.195*sin(2.*a+t*1.47)+.067*sin(5.*a-2.31*t)+.086*n.r+.035*k.g;
float wav=cos(s*3.+1.77*sin(2.*a+2.11*t)+1.68*n.r);
float3 B=normalize(N+float3(n.r,n.g,k.r)*.073);
float spec=pow(saturate(dot(B,normalize(Eye+float3(.08,.35,.52)))),107.);
float bounce=pow(saturate(dot(B,normalize(Eye+float3(.02,-.47,-.39)))),74.);
float run=.5+.5*cos(18.84956*u+1.62*sin(12.56637*u-.69*t)+1.97*n.r);
float streak=pow(saturate(.5+.5*cos(6.*s+2.*a-2.14*t+1.9*n.g)),17.);
float ribbon=pow(saturate(.5+.5*wav),3.);
float glint=exp(-pow(abs(mu-.345+.048*k.r)*18.,2.));
float stripe=exp(-pow(abs(mu-.65+.068*n.r+.056*sin(a*3.+t*1.88))*31.,2.));
float water=saturate(.44+.81*n.r+.32*k.g+.25*run);
float accent=saturate(.24+.53*run+.82*k.r+.28*n.g);
float3 blue=lerp(float3(.004,.034,.147),float3(.021,.159,.439),water);
float3 hue=lerp(float3(.096,.183,.84),float3(.008,.688,.98),saturate(.48+.51*sin(a*2.-1.93*t+side)+n.g*.32));
float3 col=Behind.rgb*float3(.58,.92,1.25)+blue;
col+=hue*(.44*ribbon*(.28+water)+.24*streak+.27*glint);
float2 adv=float2(u*3.,.155*sin(v)+.086*cos(v));
float4 foam=Texture2DSample(Flow,FlowSampler,adv+.082*n.rg+float2(.084*t,.12*t)).rgba-.5;
float wisp=sin(s*3.+a*2.+1.51*sin(12.56637*u)+2.67*n.r+.26*k.g);
float caustic=exp(-abs(wisp)*15.)*saturate(.2+.97*foam.g+1.6*k.g);
float eddy=pow(saturate(.45+1.13*foam.r+.64*n.r),3.);
float specularFlow=pow(saturate(.45+1.31*foam.g+.95*k.b),4.);
float thread=(.48*glint+.54*stripe+.29*streak)*accent+1.79*caustic+.56*specularFlow;
col+=hue*(.81*eddy+.21*accent*ribbon)+float3(.055,.018,.146)*(.53+.49*run);
float fire=(spec*1.92+bounce*1.06+thread+fres*(.88+.65*run))*SilkGain;
col+=float3(.74,1.39,1.95)*fire;
col+=float3(.017,.11,.37)*pow(1.-mu,.78);
float cover=saturate(GlassGain*(.148+.117*water+.078*ribbon)+.58*fres+.51*fire+.143*glint+.26*eddy);
float progress=saturate((t-1.19-.28*side)/.685);
// Fade in the entire closed surface as it grows.
float reveal=smoothstep(.0,.78,progress);
float dim=lerp(1.,.62,back);
return float4(Tint.g*dim*col,Tint.a*passAlpha*cover*reveal);
""",'alpha',"""
// The mesh normal is exactly radial within the circular cross section.
// No displacement of the centreline or ripple on the silhouette.
float v=UV.y*6.2831853;
float tubeRadius=5.45;
float3 delta=Pws-Centre;
float scale=length(delta)/length(float2(76.8+tubeRadius*cos(v),tubeRadius*sin(v)));
return NormalWS*(scale*tubeRadius*(WidthFactor-1.));
""")
