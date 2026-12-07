from pathlib import Path
import unreal as u
folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'SourceArt'
if (folder/'Starwake').exists():folder=folder/'Starwake'
exec((folder/'material_base.py').read_text(encoding='utf-8-sig'))


glow('M_SW_Crown',"""
float2 st=float2(1.-UV.y,UV.x);
float beat=Tint.b;
float blue=Tint.r;
st.y+=smoothstep(.59,1.,1.-st.x)*(.030*sin(beat*3.+st.x*11.)+.023*cos(beat*4.+st.x*9.));
float4 art=Texture2DSample(HeadTex,HeadTexSampler,saturate(st));
float a=art.a*smoothstep(0.,.165,st.x)*smoothstep(0.,.022,st.y)*(1.-smoothstep(.906,.999,st.y));
float glowingGold=smoothstep(.035,.33,art.r-art.b)*smoothstep(.25,.67,art.r);
float3 flesh=lerp(art.rgb*float3(1.23,.72,1.22)+float3(.245,.002,.046)*art.b,art.rgb*float3(.72,1.15,1.37),blue);
float3 base=lerp(flesh,art.rgb*float3(4.48,2.36,.82),glowingGold);
float eye=length((st-float2(.758,.574))*float2(1.82,1.0));
base+=float3(1.86,.061,1.14)*exp(-153.*eye*eye)+float3(5.4,2.6,4.)*exp(-1490.*eye*eye);
float trim=saturate((1.-art.a)*3.21);
base+=float3(.97,.22,1.98)*trim;
float along=saturate(.5+.5*sin(st.x*18.-st.y*3.+beat*6.));
base*=.987+.195*along;
return float4(base*Tint.g,a*Tint.a);
""",u.BlendMode.BLEND_TRANSLUCENT)
glow('M_SW_Nimbus',"""
float2 p=2.*UV-1.;
float d=dot(p,p),r=sqrt(d);
float theta=atan2(p.y,p.x+.00001);
float mist=.89+.07*cos(5.*theta-13.*d+Age01*23.)+.045*sin(8.*theta+Age01*33.);
float3 color=float3(.17,.029,.66)*exp(-6.6*d)*mist+float3(.61,.16,1.16)*exp(-25.*d);
float ring=0.;
if(Tint.r>1.6 && Tint.b>2.4){
    float shaft=pow(saturate(.5+.5*cos(11.*theta+1.8*sin(5.*theta+Age01*19.)+Age01*16.)),82.);
    float flakes=exp(-abs(r-.39-.091*sin(theta*6.+Age01*25.))*30.)*pow(saturate(.5+.5*cos(6.*theta+Age01*12.)),3.);
    color*=.58;
    color+=float3(1.01,.36,.12)*flakes;
    color+=float3(3.99,1.71,2.22)*shaft*exp(-4.9*r)*(.68+.32*sin(theta*4.+r))+float3(3.5,1.32,1.64)*exp(-135.*d);
    float arc=pow(saturate(.5+.5*cos(23.*theta+.4*sin(theta*6.)-Age01*7.)),84.);
    color+=float3(1.51,1.03,1.39)*arc*exp(-4.05*r)*(.68+.32*cos(theta*7.+Age01*34.));
}
if(Tint.g>2.0){
    float rad=.603+.013*sin(47.*Age01);
    float contour=exp(-abs(r-rad)/max(.008,fwidth(r)*.55));
    float sparkle=pow(saturate(.5+.5*cos(theta*12.-Age01*17.)),24.);
    ring=contour*(.53+.37*cos(theta*3.+Age01*24.))+sparkle*exp(-abs(r-rad)*20.)*1.9;
    float border=exp(-abs(r-.748)/max(.006,fwidth(r)*.52));
    float symbol=frac(theta*3.81972+Age01*1.42);
    float2 ink=float2((symbol-.5)*2.,(r-.676)*15.);
    float glyph=exp(-abs(abs(ink.x)*1.64+abs(ink.y)-.79)*7.);
    float radialMark=exp(-16.*abs(ink.x+.32*ink.y))*step(abs(ink.y),.88);
    color*=.64;
    color+=float3(.96,.27,.89)*(border+glyph+.84*radialMark);
    color+=float3(2.17,1.04,.72)*exp(-83.*d)+float3(.91,.26,.41)*ring;
    color+=float3(1.6,.64,.84)*exp(-58.*min(abs(p.x),abs(p.y))-4.8*r);
}
return float4(Tint.rgb*color*(1.-smoothstep(.55,1.,d)),Tint.a);
""")

glow('M_SW_Glint',"""
float2 p=abs(2.*UV-1.);
float d=dot(p,p);
float star=exp(-84.*p.x)*exp(-3.8*p.y)+exp(-88.*p.y)*exp(-4.6*p.x);
float pin=exp(-150.*d);
float dust=exp(-21.*d);
float3 col=Tint.rgb*(3.27*star+.39*dust+.045*exp(-5.*d))+float3(3.34,2.34,4.04)*pin;
return float4(col*(1.-smoothstep(.54,1.,d)),Tint.a);
""")

glow('M_SW_Sigil',"""
float2 p=UV*2.-1.;
float d=length(p);
float theta=atan2(p.y,p.x+.0001);
float2 q=abs(p);
float ink=abs(q.x+q.y-.73+.14*sin(4.*theta+Tint.g));
float a=abs(length(p+float2(.12,.015))-.258);
float b=abs(q.y-.08-.18*cos(p.x*8.+Tint.g));
float curl=min(a,b+max(abs(p.x)-.48,0.));
float stroke=min(ink,curl);
float3 glyph=lerp(float3(1.13,.07,3.01),float3(2.74,.24,1.91),Tint.r);
float3 rgb=glyph*(exp(-stroke*28.)+.31*exp(-7.*stroke))+float3(2.01,.87,.71)*exp(-stroke*57.);
rgb+=float3(.73,.042,1.47)*exp(-4.*d*d);
return float4(rgb*(1.-smoothstep(.75,.99,d)),Tint.a);
""")
# The geometric strip supplies the 3D spine. Pigment, individual scales,
# luminous belly and the wind-torn fins are evaluated in spine coordinates.
glow('M_SW_Mantle',"""
float s=Tint.r,phase=Tint.g,blue=Tint.b;
float v=1.-2.*UV.y;
float sv=sin(17.*s-1.6*phase);
float f=sin(31.*s+phase*.7);
float twist=.034*sv+.021*f;
float coreRadius=(.277+.035*sin(9.*s-phase*.53)+.013*f)*(1.-.79*s*s);
float y=(v-twist)/max(.045,coreRadius);
float Y=abs(y);
float aa=clamp(fwidth(y)*.59,.022,.32);
float inside=1.-smoothstep(.96-aa,1.+aa,Y);
float3 ice=float3(.018,.50,1.76);
float3 lilac=float3(1.01,.034,1.49);
float3 hot=float3(1.71,.097,1.34);
float3 gold=float3(3.63,1.56,.28);
float3 mist=float3(.35,.055,1.12);
float3 outer=lerp(lilac,ice,.38+.62*blue);
float3 underside=lerp(hot,float3(.89,.17,1.94),blue);
float3 deep=lerp(float3(.17,.006,.47),float3(.022,.035,.36),blue);
float3 skin=lerp(outer,deep,smoothstep(-.68,.09,y));
skin=lerp(skin,underside,smoothstep(.22,.91,y));
float shine=pow(saturate(.5+.5*sin(s*15.-phase*1.92+.88*y)),3.);
float glint=pow(saturate(1.-abs(y+.51-.12*sv)),4.);
float2 lattice=float2(34.*s+1.44*sin(s*4.6)+.15*sin(phase*.4)+.14*y+.064*sin(31.*s-1.46*y),(2.11+.54*sin(s*4.08))*y+.28*sin(phase*.38+s*7.)+.14*sin(17.*s+y));
float furl=.13*cos(lattice.y*2.65+sv)+.127*sin(lattice.x*1.53+phase*.19);
float2 skew=float2(lattice.x+.54*lattice.y+furl,lattice.x-.54*lattice.y+furl);
float2 cell=frac(skew)-.5;
float random=frac(sin(dot(floor(skew),float2(9.191,13.781)))*1871.331);
float2 ramp=abs(cell);
float edge=max(ramp.x,ramp.y)-.075*sin(5.7*(cell.x+cell.y));
float ridge=smoothstep(.327,.49,edge);
float lamp=saturate(.52+cell.y-cell.x+.35*cell.x+.15*random);
float plate=(.11+.75*lamp+.58*random)*(1.-.62*ridge);
float seam=smoothstep(.396,.483,edge)*smoothstep(-.22,.33,cell.x+cell.y);
float shimmer=.5+.5*cos(53.*s-1.7*phase+4.1*y+random*2.8);
float3 scales=skin*plate*(.59+.66*shine+.29*shimmer);
scales+=lerp(float3(.22,.031,.39),float3(.03,.108,.64),blue)*(.22+.52*random)*shimmer;
scales+=float3(.027,.034,.153)*(.47+.49*random);
scales+=float3(.66,.68,.91)*pow(saturate(shimmer*random),3.)*glint;
scales+=lerp(float3(.55,.38,.94),float3(.32,1.15,2.),blue)*glint*lamp*lamp*(.24+1.54*shine);
scales+=lerp(outer,gold,smoothstep(-.28,.26,y))*(.23+.81*shine)*(.56+.44*random)*seam;
float filigree=exp(-abs(y-.39-.24*sin(s*36.+1.3*sv))*24.)*pow(saturate(.5+.5*cos(42.*s-.32*phase)),2.);
scales+=gold*filigree*.63;
float spinal=exp(-abs(y+.87)*12.);
float belly=exp(-abs(y-.77-.074*f)*13.);
scales+=lerp(ice,float3(1.44,1.43,2.91),shine)*spinal*(.86+.29*shimmer);
scales+=lerp(float3(2.04,.27,1.53),gold,.64+.29*sv)*belly*.80;
scales+=float3(.41,.012,.75)*exp(-abs(Y-1.)*12.);
float3 aura=(.08*outer+.064*underside)*exp(-7.9*v*v);
float3 strands=0.;
[unroll] for(int k=0;k<5;k++){
    float j=(float)k;
    float dir=(k%2==0)?-1.:1.;
    float u=phase*(.72+.082*j)+2.39*j;
    float offset=sin(12.*s-u+.53*sin(22.*s+u*.77));
    float thread=sin(32.*s+u-.46*sin(55.*s-2.*u));
    float taper=.48+.52*cos(12.7*s+u*.76+j);
    float wisp=dir*(coreRadius+.01+.044*j+.159*offset+.074*thread+.024*sin(94.*s+u));
    wisp+=.032*sin(u*.86+73.*s)*sin(23.*s-u);
    float q=v-wisp;
    float feather=exp(-abs(q)*max(15.,144.-101.*taper));
    float blade=exp(-abs(q)/max(.0055,fwidth(q)*.48));
    float3 ink=lerp(float3(.012,.019,1.35),lilac,.5+.49*sin(j+phase*.61+6.*s));
    ink=lerp(ink,outer,.29); ink*=.56+.44*sin(2.66*j+phase*.47+15.*s);
    float strength=(.042+pow(saturate(taper),3.1))*(1.-.049*j);
    strands+=strength*(ink*(feather*.34+blade*.67)+float3(.56,.18,.78)*blade*shine);
}
float ragged=.5+.5*cos(s*72.+phase*2.+y*1.36+.66*sin(s*178.+v*8.));
float dissolve=(1.-smoothstep(.46,.95,s+.13*ragged));
float3 base=lerp(aura+strands,scales+.18*strands,inside*.91*dissolve);
float vane=frac(s*17.+.27*sin(s*27.-phase)+.45*v);
float fin=abs(y+.87+.62*vane+.28*sv);
float blip=exp(-fin*(6.+7.*vane))*pow(1.-vane,.68);
base+=blip*lerp(float3(.43,.25,1.13),float3(1.11,.33,2.77),shine)*dissolve;
[unroll] for (int tuft=0;tuft<2;tuft++){
    float h=(float)tuft;
    float t0=s*(6.+1.37*h)+.13*phase+h*.36;
    float z0=frac(t0+.084*sin(17.*s+phase+h));
    float cut0=sin(3.14159*z0);
    float crest=abs(v+coreRadius+.037+.42*z0*z0+.064*sin(18.*s-phase+h)+.052*h);
    float strand=exp(-crest/max(.003,.032*cut0*(1.35-z0)))*cut0;
    base+=lerp(outer,float3(.44,.12,1.36),.44)*strand*(.43+.6*shine)*dissolve;
}
float3 sparks=float3(1.78,.35,1.63)*pow(saturate(.5+.5*sin(112.*s-phase*2.)),19.)*exp(-abs(y-.85)*12.);
float density=saturate(inside*.85*dissolve+.48*blip*dissolve+dot(strands+aura,float3(.18,.18,.25)));
float fade=1.-smoothstep(.795,.991,abs(v));
return float4((base+sparks)/max(.045,density),density*saturate(Tint.a)*fade);
""",u.BlendMode.BLEND_TRANSLUCENT)
print('Dragon crown, gilded scale mantle, runes, corona and starlight saved')

glow('M_SW_Veil',"""
float s=Tint.r;
float phase=Tint.g;
float v=UV.y*2.-1.;
float3 result=0.;
[unroll] for(int i=0;i<3;i++){
    float n=(float)i;
    float side=(i%2==0)?1.:-1.;
    float p=phase+n*1.91;
    float envelope=.52+.48*cos(22.*s-1.34*p+1.3*sin(34.*s+p));
    float lineY=.17*sin(15.*s-p*.88)+.048*sin(s*48.+p)+.031*sin(107.*s+p*.77);
    lineY+=side*(.11+.089*n+(.17+.072*sin(25.*s+p))*sin(10.6*s-p));
    float q=v-lineY*saturate(s*25.)*(1.-.84*s*s);
    float w=max(.0039,fwidth(q)*.43);
    float stroke=exp(-abs(q)/w);
    float ribbon=exp(-abs(q)*(26.-12.*envelope));
    float3 color=lerp(float3(.062,.046,1.01),float3(.59,.027,1.31),.48+.52*sin(2.*p+7.*s));
    result+=color*(.071+.858*envelope*envelope)*(.67*stroke+.118*ribbon);
    result+=float3(1.81,.67,1.33)*stroke*pow(saturate(envelope),24.)*.68;
}
float k=abs(v+.028*sin(15.*s-phase));
result+=float3(.53,.083,1.64)*(.26*exp(-44.*k)+.086*exp(-34.*k*k));
return float4(result*(1.-smoothstep(.75,.998,abs(v))),Tint.a);
""")

# Low-cost ribbon keeps the directional scales, the dorsal highlight and gold belly.
glow('M_SW_MantleLite',"""
float s=Tint.r;
float a=17.*s-Tint.g;
float v=(1.-2.*UV.y-.038*sin(a))/max(.055,(.29+.035*sin(a*.64))*(1.-.74*s*s));
float z=abs(v);
float2 cell=abs(frac(float2(29.*s+v,29.*s-v)+.28*sin(11.*s))-.5);
float tile=smoothstep(.0,.48,max(cell.x,cell.y));
float3 tint=lerp(float3(1.21,.047,1.72),float3(.02,.56,1.77),Tint.b);
float3 skin=tint*(.26+.68*saturate(.52-v)+.21*sin(a))*(1.-.65*tile);
skin+=float3(.41,.61,1.34)*exp(-abs(v+.61)*8.);
skin+=float3(1.97,.72,.28)*exp(-abs(v-.64)*12.);
float edge=exp(-abs(z-.95)*10.);
float3 result=skin+float3(.71,.043,.99)*edge;
float alpha=(1.-smoothstep(.80,1.20,z))*.93+.25*exp(-abs(z-1.32)*6.);
return float4(result,saturate(alpha)*saturate(Tint.a)*(1.-smoothstep(.65,.96,s)));
""",u.BlendMode.BLEND_TRANSLUCENT)
