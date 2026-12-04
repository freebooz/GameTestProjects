"""Three lifted current crests and their surface glints follow the pool's phase."""
start="""
float grow=saturate((t-.18)/.43);
float spread=(1.-(1.-grow)*(1.-grow))*(1.+.1*sin(6.*t)*saturate(1.4-t));
float flowTime=1.63*t+.16*sin(2.7*t);
float intro=saturate((t-.234)*5.);
"""
layer('SpiralLips',3,'SpiralLip','SpiralLip',-7,start+"""
float arm=id-floor(id/3.)*3.;
float s=spread*(.99+.058*sin(t*2.13+arm*2.1));
sc=float3(s,s,spread*(1.02+.32*cos(arm*2.1-3.3*t)));
yaw=flowTime+arm*2.094395+.12*sin(t*2.31+3.91*arm);
pos=Z*R*2.36;key=arm*.334;op=intro*saturate(.71+1.23*(t-1.));
""")
layer('SkimmingLight',168,'Prism','',-3,start+"""
float arm=id-3.*floor(id/3.);
float q=frac(b+t*(.23+.17*c));
float u=1.-q;
float arc=flowTime+arm*2.094395-(4.08*u+.19*sin(6.4*u))+.12*sin(t*2.31+3.91*arm);
float r=(13.4+87.*u+1.8*sin(u*10.)+(a-.5)*(6.+d*22.))*(.99+.058*sin(t*2.13+arm*2.1));
float liftGlint=3.4+2.1*sin(q*3.14)+pow(d,7.)*6.6*sin(q*3.14);
pos=R*float3(cos(arc)*r*spread,sin(arc)*r*spread,liftGlint);
float beat=saturate(.5+.5*sin(t*(5.7+5.5*b)+seed*4.));
w=(1.36+2.65*c+8.1*d*d*d*d)*(1.+.42*beat);h=w;
rot=12.*cos(seed+t);
key=d;op=intro*saturate(q*9.)*saturate((1.-q)*6.)*(.084+.87*beat*beat*beat);
""")

# Air pulled into the foam briefly catches the light before receding.
layer('FoamBeads',254,'Bubble','',-4,start+"""
float arm=id-3.*floor(id/3.);
float q=frac(a+t*(.38+.39*c));
float u=.16+.81*(1.-q);
float arc=flowTime+arm*2.094395-(4.08*u+.19*sin(6.4*u))+.12*sin(t*2.31+3.91*arm);
float drift=(.5-b)*(5.+8.*d)+2.4*sin(14.*u+1.4*t+arm);
float r=(13.4+87.*u+1.8*sin(u*10.)+drift)*(.99+.058*sin(t*2.13+arm*2.1));
float hgt=3.1+(1.2+5.4*c*c*c)*sin(q*3.14159);
pos=R*float3(cos(arc)*r*spread,sin(arc)*r*spread,hgt);
w=.81+2.07*b*b;h=w*(.87+.24*d);rot=17.*cos(t*3.+seed);
float gather=saturate(.4+.6*sin(u*22.+3.2*t+arm*1.42)+.35*c);
op=intro*gather*saturate(q*9.)*saturate((1.-q)*7.)*(.33+.43*d);
""")
