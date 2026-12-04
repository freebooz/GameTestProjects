"""Blue hour atmospheric perspective, forest canopy, wet stone and a rippled water surface."""
air="""
float3 w=Pws;
float3 normal=normalize(Nrm);
float dist=saturate((w.x-20.)/910.);
float shaft=(w.y-.46*w.z+.065*w.x);
float column=exp(-pow(abs(shaft+92.)/157.,2.));
float2 lightUv=float2(shaft*.0019-.006*Clock,(w.x+w.z)*.00039);
float4 sh=Texture2DSample(Flow,FlowSampler,lightUv).rgba-.5;
float beams=saturate(.49+1.35*sh.r+.61*sh.g+.15*sh.b);
float3 mistColor=lerp(float3(.009,.033,.081),float3(.046,.157,.235),column*(.48+.61*beams));
float fog=1.-exp(-(.73+2.49*dist)*dist);
float haze=exp(-abs(w.z-12.)*.018)*(.12+.64*dist);
float3 sky=mistColor*(fog+.63*haze);
float2 st=float2(w.x*.006+w.y*.003,w.z*.006-w.y*.009);
float4 k=Texture2DSample(Flow,FlowSampler,st).rgba-.5;
float4 m=Texture2DSample(Flow,FlowSampler,st*3.09+.16*k.rg).rgba-.5;
float lit=saturate(dot(normal,normalize(float3(.57,.48,.74))))*(.31+beams*.83);
"""
mat('Grove',air+"""
float3 bark=lerp(float3(.0016,.004,.012),float3(.008,.045,.066),lit*(.49+k.r+.28*m.g));
float sheen=pow(saturate(.39*normal.z+normal.y*.57+normal.x*.64+.11*k.r),6.);
bark+=float3(.035,.093,.141)*sheen*.53;
float ground=1.-smoothstep(0.,125.,w.z);
bark+=float3(.001,.009,.012)*ground*saturate(.4+k.g*3.);
return float4(bark*(1.-fog)+sky,1.);
""",'opaque')
mat('Shale',air+"""
float2 uv=w.xy*.0038+float2(.003,.002)*w.z;
float4 n=Texture2DSample(Flow,FlowSampler,uv).rgba-.5;
float4 grit=Texture2DSample(Flow,FlowSampler,uv*4.8+.14*n.rg).rgba-.5;
float3 b=normalize(normal+float3(n.r+grit.b*.41,n.g+grit.r*.51,n.b)*.48);
float wet=1.-smoothstep(1.,23.,w.z);
float glaze=pow(saturate(dot(b,normalize(Eye+normalize(float3(.9,.12,.38))))),31.);
float moss=saturate(1.35*b.z+n.g*1.4+.93*grit.g-.67);
float3 rock=lerp(float3(.0018,.004,.012),float3(.008,.033,.033),moss)*(.34+.72*lit+.47*n.r);
rock+=float3(.007,.062,.105)*glaze*(.43+wet+grit.g);
float damp=exp(-.009*length(w.xy));
rock+=float3(.009,.047,.079)*damp*pow(saturate(dot(b,normalize(float3(-w.xy,146.)))),2.);
return float4(rock*(1.-fog)+sky,1.);
""",'opaque')
mat('Frond',air+"""
float g=abs(UV.x-.5);
float spine=exp(-g*57.);
float glint=pow(saturate(normal.z*.8+normal.y*.21+.32*k.r),3.);
float3 c=lerp(float3(.0007,.003,.009),float3(.004,.047,.049),(.23+.65*glint+.31*lit)*UV.y);
c+=float3(.002,.024,.036)*(spine*.46+smoothstep(.37,.5,g)*.31)*UV.y;
return float4(c*(1.-fog)+sky*.87,1.);
""",'opaque')

mat('Lake',"""
float3 w=Pws;
float t=Clock;
float2 p=w.xy;
float2 uv=p*float2(.0034,.00091);
float4 n=Texture2DSample(Flow,FlowSampler,uv+float2(.034*t,.009*t)).rgba-.5;
float4 k=Texture2DSample(Flow,FlowSampler,uv*2.17-.042*n.rg-float2(.023*t,.014*t)).rgba-.5;
float4 f=Texture2DSample(Flow,FlowSampler,uv*3.7+.052*k.gb+float2(.013*t,.019*t)).rgba-.5;
float ripple=.68*n.r+.32*k.g+.18*f.b;
float width=1./max(238.,w.x+442.);
float y=(p.y+51.*ripple+7.*k.r)*width;
float depth=saturate((w.x+200.)/1020.);
float horizon=pow(saturate((w.x+146.)/930.),1.6);
float lane=exp(-pow(abs(y+.028)*6.3,2.));
float shade=exp(-pow(abs(y)*3.86,2.));
float x=p.x+31.*ripple+14.*k.r;
float roll=.5+.5*sin(.87*x+2.3*t+1.6*n.g);
float spec=pow(saturate(.37+1.17*ripple+.54*k.r+.31*f.b),4.);
float3 dark=float3(.0018,.005,.014);
float3 blue=float3(.007,.041,.087)*(.24+.74*shade+.38*ripple);
float3 c=lerp(dark,blue,.28+.65*depth);
c+=float3(.011,.083,.125)*lane*(.22+.67*depth)*(.44+.74*ripple);
c+=float3(.076,.271,.4)*spec*(.1+.89*lane)*(.37+.53*roll);
float silver=exp(-pow(abs(y-.138+.029*ripple)*10.,2.));
c+=float3(.029,.135,.139)*silver*pow(saturate(.34+.88*k.g+.61*f.g),3.)*depth;
float pools=smoothstep(.18,.39,abs(y)+.054*n.g+.048*k.r);
c*=1.-.69*pools;
float3 farColor=float3(.012,.055,.089)+float3(.014,.055,.072)*shade;
float shimmer=exp(-pow(abs(y+.04*ripple)*7.1,2.));
float flash=pow(saturate(.46+n.g*.87+.89*k.r+.53*f.b),5.);
float moon=pow(saturate(.09+.86*lane+.14*ripple),2.);
float3 sheen=float3(.066,.32,.51)*flash*shimmer*(.25+moon);
c+=sheen*(.46+.67*roll);
float gleam=exp(-pow(abs(y-.06)*13.,2.))*.13*pow(saturate(.54+n.b+k.g),4.);
c+=float3(.25,.45,.59)*gleam;
float bank=1.-smoothstep(.26,.423,abs(y)+.058*ripple);
c*=.32+.68*bank;
return float4(lerp(c,farColor,horizon*.89),1.);
""",'opaque')
mat('BlueHour',air+"""
float2 plane=float2(w.y,w.z);
float clouds=.4+.8*k.r+.33*m.r;
float d=exp(-pow(abs(w.y-.37*w.z+109.)/322.,2.));
float3 c=float3(.004,.022,.062)+float3(.018,.079,.108)*(.43+.57*clouds);
c+=float3(.039,.139,.183)*d*(.37+.75*beams);
c+=float3(.009,.037,.072)*exp(-abs(w.z-32.)/88.);
return float4(c,1.);
""",'opaque')
mat('Shafts',"""
float2 uv=Pws.yz;
float t=Clock;
float u=uv.x-.57*uv.y+47.;
float4 cloud=Texture2DSample(Flow,FlowSampler,float2(u*.0018+.009*t,uv.y*.00057-.007*t)).rgba-.5;
float4 detail=Texture2DSample(Flow,FlowSampler,float2(u*.0037-.005*t,uv.y*.00033)).rgba-.5;
float shafts=saturate(.41+1.67*cloud.r+.47*cloud.g+.41*detail.r);
float lobe=exp(-pow(abs(u)/84.,2.))+.46*exp(-pow(abs(u+142.)/33.,2.));
float edge=smoothstep(-8.,208.,uv.y)*exp(-pow(abs(uv.x)*.003,2.));
float volume=shafts*lobe*edge;
float bank=exp(-pow(abs(uv.y-43.-18.*cloud.r)/38.,2.))*saturate(.26+cloud.r+.63*detail.r);
return float4(float3(.042,.175,.25),.41*volume+.19*bank);
""",'air')
mat('Glowworms',"""
float2 p=2.*UV-1.;
float d=dot(p,p);
float seed=dot(floor(Pws.xyz/60.),float3(19.1,91.2,27.5));
float pulse=.56+.44*sin(1.9*Clock+seed);
float3 col=lerp(float3(.15,1.58,1.47),float3(1.99,1.26,.34),step(.27,sin(seed*8.39)));
return float4(col*(exp(-d*109.)*1.38+.094*exp(-d*5.6)),pulse*(1.-smoothstep(.56,1.,d)));
""",'air')
