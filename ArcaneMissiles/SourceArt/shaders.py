from pathlib import Path
import unreal as u
folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'SourceArt'
exec((folder/'material_base.py').read_text(encoding='utf-8-sig'))

# The leading point, ridge and rear fins share the same plane equations at every scale.
glow('M_AM_Prism',"""
float x=1.-UV.y;
float y=(UV.x-.5)*2.;
float phi=Tint.b;
float v=abs(y);
float q=lerp(.52,.504,Tint.r);
float u=(x-q)/.466;
float w=y/.657;
float a=abs(w);
float d=abs(u)+a;
float aa=clamp(fwidth(d)*.64,.006,.104);
float silhouette=1.-smoothstep(1.-aa,1.+aa,d);
float split=abs(u)*2.64+abs(w)*1.97;
float cut=1.-smoothstep(1.-aa*1.75,1.+aa*1.75,split);
float front=smoothstep(-.003,.003,u);
float upper=smoothstep(-.01,.01,w);
float sweep=.5+.5*cos(phi*4.+6.*u+2.7*w);
float bevel=exp(-11.*abs(1.-d));
float centerSeam=exp(-abs(w)*42.);
float vertical=exp(-abs(u)*96.);
float plane=abs(a-.49*(1.-abs(u)*2.64));
float3 magenta=float3(1.49,.084,2.27);
float3 blue=float3(.105,.038,1.13);
float3 white=float3(2.83,1.73,3.7);
float3 frontColor=lerp(float3(.41,.18,1.16),float3(1.29,.67,2.27),upper);
frontColor*=.54+.45*saturate(u)+.38*sweep;
frontColor+=float3(.49,.34,.84)*smoothstep(.32,.91,u);
frontColor=lerp(frontColor,white,.47*bevel);
float3 backColor=lerp(float3(.52,.026,1.9),magenta,upper);
float shear=abs(w)-.63*(1.+u);
float splitTail=exp(-abs(shear)*17.)+exp(-abs(w+.30*(1.+u))*24.);
float3 outer=lerp(backColor*(.45+.4*sweep),frontColor,front);
float3 core=lerp(float3(.064,.003,.45),float3(.24,.025,.87),upper);
core=lerp(core,float3(.027,.002,.27)+blue*.14*sweep,front*.79);
core+=float3(.46,.014,.63)*(1.-front)*(.34+upper*.51);
float3 body=lerp(outer,core,cut);
float alpha=silhouette*lerp(smoothstep(-1.,-.11,u)*.36+splitTail*.12,.84+.15*bevel,front);
alpha=lerp(alpha,.996,cut);
float contour=exp(-abs(1.-d)/max(.019,aa*.81));
float spine=exp(-abs(1.-split)/max(.036,aa*1.64));
float brace=exp(-abs(a-(1.-u)*.54)/max(.012,aa*.51))*front;
float rail=exp(-abs(a-(1.+u)*.52)/max(.012,aa*.46))*(1.-front);
float3 light=lerp(float3(2.06,.51,3.18),white,front)*contour*(.42+.56*front+.26*sweep);
light+=float3(.79,.46,1.79)*spine*.84;
light+=float3(.66,.38,1.23)*(.87*brace+.92*rail+centerSeam*.76+vertical*.88)*silhouette;
light+=float3(2.74,1.42,3.98)*exp(-34.*abs(u)-16.*a);
light+=float3(.22,.031,.77)*exp(-abs(d-1.)*6.)*(.31+.68*front);
float tip=length(float2((x-.965)*2.75,y));
light+=float3(.92,.68,1.3)*exp(-32.*tip)*silhouette;
float3 radiance=body*alpha+light;
alpha=saturate(alpha+contour*.32+spine*.28+(vertical+centerSeam)*silhouette*.16+.12*bevel);
float edge=smoothstep(0.,.085,x)*(1.-smoothstep(.974,1.,x))*(1.-smoothstep(.84,1.,v));
return float4(Tint.g*radiance/max(.055,alpha),alpha*Tint.a*edge*(1.-smoothstep(.94,1.,x)*smoothstep(1.,1.13,d)));
""",u.BlendMode.BLEND_TRANSLUCENT)

glow('M_AM_Nimbus',"""
float2 p=2.*UV-1.;
float d=dot(p,p),r=sqrt(d);
float theta=atan2(p.y,p.x+.00001);
float mist=.89+.07*cos(5.*theta-13.*d+Age01*23.)+.045*sin(8.*theta+Age01*33.);
float3 color=float3(.17,.029,.66)*exp(-6.6*d)*mist+float3(.61,.16,1.16)*exp(-25.*d);
float ring=0.;
if(Tint.r>1.6 && Tint.b>2.4){
    float shaft=pow(saturate(.5+.5*cos(11.*theta+1.8*sin(5.*theta+Age01*19.)+Age01*16.)),82.);
    color*=.77;
    color+=float3(1.5,.71,1.12)*shaft*exp(-3.2*r)+float3(2.1,1.3,1.32)*exp(-125.*d);
}
if(Tint.g>2.0){
    float rad=.575+.013*sin(47.*Age01);
    float contour=exp(-abs(r-rad)/max(.008,fwidth(r)*.55));
    float sparkle=pow(saturate(.5+.5*cos(theta*12.-Age01*17.)),24.);
    ring=contour*(.53+.37*cos(theta*3.+Age01*24.))+sparkle*exp(-abs(r-rad)*20.)*1.9;
    color*=.49;
    color+=float3(2.15,.94,.61)*exp(-83.*d)+float3(.91,.26,.41)*ring;
    color+=float3(1.6,.64,.84)*exp(-58.*min(abs(p.x),abs(p.y))-4.8*r);
}
return float4(Tint.rgb*color*(1.-smoothstep(.55,1.,d)),Tint.a);
""")

glow('M_AM_Glint',"""
float2 p=abs(2.*UV-1.);
float d=dot(p,p);
float star=exp(-84.*p.x)*exp(-3.8*p.y)+exp(-88.*p.y)*exp(-4.6*p.x);
float pin=exp(-150.*d);
float dust=exp(-21.*d);
float3 col=Tint.rgb*(3.27*star+.39*dust+.045*exp(-5.*d))+float3(3.34,2.34,4.04)*pin;
return float4(col*(1.-smoothstep(.54,1.,d)),Tint.a);
""")

# Trail age travels in R; the core, wisps and peripheral threads have different
# wavelengths. The outer arcs stay hairline-thin even in a close view.
glow('M_AM_Silk',"""
float s=Tint.r, phase=Tint.g;
float v=UV.y*2.-1.;
float z=v+.031*sin(12.*s-phase*.6);
float3 result=float3(.095,.003,.46)*exp(-18.*z*z)*.54;
float2 cell=float2(s*166.,v*97.);
float speck=frac(sin(dot(floor(cell),float2(42.23,18.73)))*4171.8);
[unroll] for(int j=0;j<7;j++){
    float f=(float)j;
    float secondary=step(3.5,f);
    float offset=phase*.72+f*2.39996;
    float swirl=sin((7.2+f*.9)*s+offset+.42*sin(12.*s-phase+f));
    float bend=sin(3.87*s+offset*1.39);
    float wiggle=.018*cos(27.*s+offset)+.013*sin(45.*s-phase+f);
    float wave=lerp((.115+.052*f)*swirl+.076*bend,.62*bend+.17*swirl,secondary);
    float q=z-wave-wiggle;
    float width=max(.0065,fwidth(q)*.49);
    float fade=.165+.835*pow(.5+.5*cos(10.2*s+phase*.8+f*2.7),2.);
    float3 hue=lerp(float3(.026,.036,1.64),float3(.96,.051,1.56),.31+.57*sin(phase*.46+4.45*s+f*2.12));
    float broad=exp(-q*q*151.);
    float mid=exp(-40.*abs(q));
    float narrow=exp(-abs(q)/width);
    float3 lineCol=lerp(hue,float3(1.42,.75,2.9),.32*fade);
    result+=fade*((.112*broad+.38*mid)*hue*(1.-.95*secondary)+lineCol*narrow*(.99-.64*secondary));
}
float flicker=.6+.4*sin(s*12.+phase+z);
result+=float3(.37,.17,1.33)*exp(-43.*abs(z))*.59*flicker;
result+=float3(.75,.21,1.72)*smoothstep(.991,1.,speck)*exp(-3.5*v*v);
return float4(result*(1.-smoothstep(.8,1.,abs(v))),Tint.a);
""")
print('Violet prism, cast ring, stars and filaments saved')
