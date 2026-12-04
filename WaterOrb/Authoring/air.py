
# Air, capillary ripples and water film move independently of the body.
layer('Veils',9,'Mist','',-4,"""
float drift=seed+t*(.16+.14*b);
pos=R*float3(23.+c*58.,sin(drift)*(59.+32.*d),12.+15.*b+6.*cos(drift*3.));
w=112.+d*117.;h=24.+c*38.;rot=7.*sin(seed+1.91*t);
op=saturate((t-.34)*1.71)*(.26+.17*b);
""")
layer('Suspension',144,'Silt','',-1,"""
float q=frac(t*(.114+.075*d)+a);
float phi=t*(.11+b*.28)+c*tau;
float r=58.+106.*b;
pos=R*(float3(cos(phi)*r,sin(phi)*r,3.+q*(141.+94.*c)));
w=2.4+7.*d*d;h=w;key=b;
op=saturate((t-.42)*1.27)*saturate(q*5.)*saturate((1.-q)*5.)*(.2+.65*c)*(.6+.4*sin(3.*t+seed));
""")
layer('Meniscus',34,'Capillary','Plane',-5,"""
float q=frac(t*(.78+.52*b)+c);
float r=53.+60.*d;
pos=R*dir*r+Z*2.48;
sc=float3(1.,1.,1.)*((.036+.29*q*(2.-q))*(.49+.75*b));
op=saturate((t-.67)*5.)*saturate(q*11.)*(1.-q)*(1.-q)*(.19+.51*c);
""")
layer('Bubbles',102,'Bubble','',2,"""
float q=frac(t*(.46+.57*d)+b);
float az=seed+t*1.47+q*.84;
float v=2.*q-1.;
float r=(22.+17.*c)*sqrt(max(.01,1.-v*v));
pos=center+R*float3(cos(az)*r,sin(az)*r,v*38.);
w=.87+3.4*d*d*d;h=w*(1.+.08*cos(t*6.+seed));rot=14.*sin(az);
op=saturate((t-.513)*4.9)*saturate(q*8.)*saturate((1.-q)*6.)*(.21+.45*b);
""")
layer('Filigree',6,'Gossamer','Silk',4,"""
float v=(id-2.5)*.235;
float s=.98+.092*sin(t*2.34+seed);
sc=float3(s,s,1.);yaw=.71*t+seed;roll=v+.25*sin(t*2.6+seed);tilt=.37*cos(seed-1.6*t);
pos=center+R*Z*(v*28.+2.9*cos(2.*t+seed));
op=saturate((t-.54)*6.)*(.5+.36*b);
""")
