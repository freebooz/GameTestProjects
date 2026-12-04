mat('Silt',"""
float2 p=2.*UV-1.;
float d=dot(p,p);
float h=exp(-d*6.);
float pin=exp(-d*48.);
float3 c=lerp(float3(.043,.487,1.46),float3(.18,1.43,1.21),Tint.b);
return float4(c*Tint.g*(.17*h+2.8*pin),Tint.a*(1.-smoothstep(.44,1.,d)));
""")
mat('Mist',"""
float2 p=2.*UV-1.;
float2 u=UV*float2(.59,.29)+float2(Tint.b-.053*Tint.r,.04*Tint.r);
float4 n=Texture2DSample(Flow,FlowSampler,u).rgba-.5;
float4 k=Texture2DSample(Flow,FlowSampler,u*1.73+.137*n.gr+float2(.04*Tint.r,.0)).rgba-.5;
float fall=exp(-dot(p,p)*3.6)*(1.-smoothstep(.64,1.,dot(p,p)));
float w=saturate(.36+.83*n.r+.62*k.r+.28*k.g);
return float4(float3(.022,.227,.49)*Tint.g,Tint.a*fall*w);
""")
mat('Capillary',"""
float2 p=(UV-.5)*2.;
float r=length(p);
float4 n=Texture2DSample(Flow,FlowSampler,p*.15+Tint.b+.019*Tint.r).rgba-.5;
float d=r-.757+n.r*.068;
float film=exp(-d*d*1420.);
float second=exp(-pow(abs(d+.127)*25.,2.));
float shine=saturate(.42+n.g*1.5+.42*p.y);
return float4(Tint.g*float3(.19,.87,1.78),Tint.a*shine*(film+.27*second));
""")
mat('Bubble',"""
float2 p=2.*UV-1.;
float r=length(p);
float spec=exp(-pow(abs(r-.584)*7.2,2.))*(.28+.7*abs(p.y)+.24*p.x);
float pin=exp(-38.*dot(p+float2(.26,.33),p+float2(.26,.33)));
return float4(Tint.g*float3(.71,1.67,2.38),Tint.a*(spec+1.35*pin));
""")
mat('Gossamer',"""
float a=UV.x*6.283185;
float t=Tint.r;
float2 uv=float2(UV.x*3.-.27*t,Tint.b+UV.y*.095);
float4 n=Texture2DSample(Flow,FlowSampler,uv).rgba-.5;
float cut=smoothstep(.01,.27,n.r+.71*n.g+.078*sin(a*4.-2.*t));
float y=UV.y+.37*n.g-.5;
float f=exp(-y*y*83.)+.23*exp(-pow(abs(y-.21)*16.,2.));
return float4(Tint.g*float3(.88,1.79,2.7),Tint.a*f*cut);
""",'add',"""
float a=UV.x*6.2831853;
float t=Tint.r;
return float3(0.,0.,1.)*(.83*sin(5.*a+3.3*t)+.47*cos(8.*a-4.8*t));
""")
