"""Development runtime bridge for UnrealEditor -game. Time is world time.
For packaged games use the matching Blueprint calls in README_Starwake.md.
All spawned components face world +X with no scale: world delta == local aim.
"""
from dataclasses import dataclass
import math
import unreal as ue

ROOT='/Game/ArcaneMissiles/Starwake/'
PARAMS={'ArcSpread':(247.,0.,650.),'FlightSeconds':(1.084,.32,1.16),
        'DragonScale':(1.,.05,3.),'Radiance':(1.,0.,3.),'Opacity':(1.,0.,1.),
        'HueBias':(0.,-1.,1.),'Undulation':(.89,0.,1.6),
        'TrailStrength':(.94,0.,1.65),'ReleaseWindow':(4.,0.,4.)}
def valid(obj):
    return obj is not None and ue.SystemLibrary.is_valid(obj)
def parameters(changes):
    if not changes.keys()<=PARAMS.keys():raise KeyError(set(changes)-set(PARAMS))
    values={}
    for key,(default,low,high) in PARAMS.items():
        v=float(changes.get(key,default))
        if not math.isfinite(v):raise ValueError(key)
        values[key]=min(high,max(low,v))
    return values
def usable(aim):
    return all(math.isfinite(v) for v in (aim.x,aim.y,aim.z)) and aim.x**2+aim.y**2+aim.z**2>49.
@dataclass
class Slot:
    component:object
    serial:int=0
    origin:object=None
    born:float=0.
    target:object=None
    offset:object=None
    end:float=0.
    fade:float=0.
    opacity:float=1.
    system:object=None
    release:float=4.

class Starwake:
    def __init__(self,world,limit=3):
        if not valid(world) or not 1<=limit<=32:raise ValueError('world / limit')
        self.world=world
        self.limit=limit
        self.serial=0
        self.slots=[]
        self.systems=[ue.load_asset(ROOT+'NS_Starwake'+suffix) for suffix in ('','_Lite')]
        if not all(self.systems):raise RuntimeError('Starwake asset unavailable')
    def now(self):return ue.GameplayStatics.get_time_seconds(self.world)
    def slot(self,h):
        return next((s for s in self.slots if s.serial and s.serial==h and valid(s.component)),None)
    def trigger(self,origin,point=None,*,target=None,offset=None,lite=False,**kwargs):
        if not valid(self.world):return None
        params=parameters(kwargs)
        offset=offset if offset is not None else ue.Vector()
        if target is not None:
            if not valid(target):return None
            point=target.get_actor_location()+offset
        if point is None or not usable(point-origin):return None
        self.tick()
        system=self.systems[int(bool(lite))]
        s=next((x for x in self.slots if not x.serial and x.system==system),None)
        if s is None:s=next((x for x in self.slots if not x.serial),None)
        replay=s is not None and s.system==system
        if s is None:
            if len(self.slots)>=self.limit:return None
            comp=ue.NiagaraFunctionLibrary.spawn_system_at_location(self.world,system,origin,
                auto_destroy=False,auto_activate=False,pre_cull_check=False)
            if not valid(comp):return None
            s=Slot(comp)
            self.slots.append(s)
        else:
            comp=s.component
            comp.set_world_location(origin,False,True)
            if s.system!=system:comp.set_asset(system)
        s.system=system
        s.release=params["ReleaseWindow"]
        comp.set_variable_vec3('User.AimOffset',point-origin)
        for name,value in params.items():comp.set_variable_float('User.'+name,value)
        comp.set_visibility(True)
        # Activate(reset=True) can keep a draining simulation and its UniqueIDs.
        # This graph indexes a fixed burst, so reuse the component, not that simulation.
        if replay:comp.reinitialize_system()
        else:comp.activate(True)
        self.serial+=1
        s.serial=self.serial
        s.origin=origin
        s.born=self.now()
        s.end=s.born+3.96
        s.target=target
        s.offset=offset
        s.fade=0.
        s.opacity=params['Opacity']
        return s.serial
    def update(self,h,point):
        s=self.slot(h)
        if not s or s.fade:return False
        if point is None or not usable(point-s.origin):
            self.stop(h)
            return False
        s.component.set_variable_vec3('User.AimOffset',point-s.origin)
        return True
    def finish_channel(self,h):
        """Block future launches. Every head already in flight keeps its hit."""
        s=self.slot(h)
        if not s or s.fade:return False
        s.release=min(s.release,max(0.,self.now()-s.born))
        s.component.set_variable_float('User.ReleaseWindow',s.release)
        return True
    def stop(self,h,fade=.09):
        """Cancel including in-flight hits. Zero fade gives immediate reuse."""
        s=self.slot(h)
        if not s:return False
        s.target=None
        if fade>0.:
            if s.fade:return True
            s.fade=min(float(fade),.35)
            s.end=min(s.end,self.now()+s.fade)
            return True
        s.component.set_variable_float("User.Opacity",0.)
        s.component.set_visibility(False)
        s.component.deactivate()
        s.serial=0
        s.fade=0.
        return True
    def tick(self):
        if not valid(self.world):
            self.slots.clear()
            return
        now=self.now()
        self.slots[:]=[s for s in self.slots if valid(s.component)]
        for s in self.slots:
            if not s.serial:continue
            if now>=s.end:
                self.stop(s.serial,0.)
                continue
            if s.target is not None:
                if valid(s.target):self.update(s.serial,s.target.get_actor_location()+s.offset)
                else:self.stop(s.serial)
            if s.fade:
                s.component.set_variable_float('User.Opacity',s.opacity*min(1.,(s.end-now)/s.fade))
    def close(self):
        for s in self.slots:
            if valid(s.component):
                if s.serial:self.stop(s.serial,0.)
                s.component.destroy_component(s.component)
        self.slots.clear()
        self.systems.clear()
        self.world=None
