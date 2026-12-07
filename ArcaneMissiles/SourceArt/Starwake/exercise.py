"""UnrealEditor -game only. Isolated world, no asset saves. See README_Starwake.md."""
from pathlib import Path
import unreal as u, builtins, sys, traceback, json, time
here=Path(__file__).resolve().parent
if str(here) not in sys.path:sys.path.insert(0,str(here))
from starwake import Starwake,valid
def run():
    proj=here.parents[1]
    dest=proj/'Preview'/'Starwake'/'Live'
    dest.mkdir(exist_ok=True,parents=True)
    gs=u.GameplayStatics
    V=u.Vector
    origin=V(0.,0.,119.)
    aim=V(1450.,0.,110.)
    w=None
    fx=None
    marks=[]
    created=[]
    handles=[]
    def note(name):
        marks.append([round(gs.get_time_seconds(w),4),name])
        u.log('STARWAKE '+str(marks[-1]))
    def cmd(s):u.SystemLibrary.execute_console_command(w,s)
    def shot(name):
        cmd('Shot filename='+(dest/(name+'.png')).as_posix()+' -nosuffix')
        note(name)
    def cast(src=origin,dst=aim,**kwargs):
        n=len(fx.slots)
        t=time.perf_counter()
        h=fx.trigger(src,dst,**kwargs)
        ms=(time.perf_counter()-t)*1000
        assert h,'spawn'
        created.append(dict(event='create' if n<len(fx.slots) else 'reuse',ms=round(ms,4)))
        handles.append(h)
        return h
    def check():
        nonlocal fx
        for t,name in ((.46,'Charge'),(1.5,'Flight'),(2.66,'Hit'),(3.91,'Fade'),(5.49,'Detail'),(9.50,'Angle'),(12.67,'Replay')):
            yield t
            shot(name)
        yield 13.0
        seq=gs.get_all_actors_of_class(w,u.LevelSequenceActor)[0]
        seq.sequence_player.stop()
        cameras=gs.get_all_actors_of_class(w,u.CameraActor)
        cam=min(cameras,key=lambda x:abs(x.get_actor_location().y-1950.))
        gs.get_player_controller(w,0).set_view_target_with_blend(cam,0.)
        for actor in gs.get_all_actors_of_class(w,u.NiagaraActor):
            nc=actor.get_component_by_class(u.NiagaraComponent)
            nc.set_visibility(False)
            nc.deactivate()
        fx=Starwake(w,3)
        assert fx.trigger(origin,origin) is None
        h=cast(lite=True)
        initial=fx.slot(h).component
        yield 14.34
        shot('Lite')
        yield 15.4
        shot('LiteHit')
        yield 17.10
        assert not fx.slot(h)
        note('natural expiry')
        shot('Idle')
        yield 17.28
        j=cast()
        assert fx.slot(j).component==initial and j!=h and not fx.stop(h,0.)
        yield 17.98
        assert fx.finish_channel(j)
        cutoff=fx.slot(j).release
        yield 18.55
        assert fx.finish_channel(j) and fx.slot(j).release==cutoff
        shot('ChannelClosed')
        yield 19.56
        shot('AfterChannel')
        yield 19.68
        assert fx.stop(j,0.)
        k=cast()
        yield 20.47
        assert fx.update(k,aim+V(-65.,0.,177.))
        yield 21.05
        shot('Redirect')
        yield 21.10
        assert fx.stop(k)
        yield 21.34
        assert not fx.slot(k)
        shot('Cancelled')
        yield 21.45
        target=min(cameras,key=lambda x:abs(x.get_actor_location().y-1180.))
        assert cam!=target
        m=cast(target=target,offset=aim-target.get_actor_location())
        yield 22.03
        assert fx.slot(m)
        target.destroy_actor()  # unused closeup camera in this transient game world only
        yield 22.37
        assert not fx.slot(m) and not valid(target)
        note('lost target released')
        a=cast(DragonScale=.71,ArcSpread=167.,Radiance=.77)
        yield 22.61
        b=cast(origin+V(35.,-215.,0.),aim+V(-72.,-235.,30.),lite=True,HueBias=.75,DragonScale=.63,ArcSpread=133.,Radiance=.73)
        yield 22.86
        c=cast(origin+V(0.,227.,0.),aim+V(-130.,205.,-38.),lite=True,HueBias=-.65,DragonScale=.6,ArcSpread=113.,Radiance=.78)
        assert not fx.trigger(origin,aim) and len(fx.slots)==3
        yield 23.86
        shot('Concurrent')
        yield 24.19
        for z in [a,b,c]:assert fx.stop(z,0.)
        yield 24.42
        shot('HardStop')
        for light in gs.get_all_actors_of_class(w,u.DirectionalLight):
            light.get_component_by_class(u.DirectionalLightComponent).set_intensity(6.)
        yield 24.71
        h=cast()
        yield 26.04
        shot('Bright')
        yield 26.45
        assert not fx.update(h,origin)
        yield 26.68
        assert not fx.slot(h)
        for i in range(8):
            j=cast(lite=bool(i%2))
            yield 26.86+.19*i
            assert fx.stop(j,0.) and len(fx.slots)==3
        note('8 restarts OK')
        h=cast()
        yield 29.55
        shot('Restart')
        yield 29.8
        owned=[s.component for s in fx.slots]
        fx.close()
        yield 30.14
        assert not fx.slots and not any(valid(c) for c in owned)
        shot('Cleanup')
        yield 30.47
        note('PASS')
        (dest.parent/'Runtime.json').write_text(json.dumps(dict(marks=marks,triggers=created,limit=3),indent=2))
    tasks=check()
    due=next(tasks)
    def tick(dt):
        nonlocal due,w
        try:
            if w is None:
                w=next((x for x in u.ObjectIterator(u.World) if x.get_name()=='L_Starwake' and gs.get_time_seconds(x)>0),None)
                if w is None:return
                note('begin')
            if fx:fx.tick()
            if gs.get_time_seconds(w)>=due:
                due=next(tasks)
        except StopIteration:
            u.unregister_slate_post_tick_callback(handle)
            cmd('quit')
        except Exception:
            u.log_error('STARWAKE FAILED '+traceback.format_exc())
            u.unregister_slate_post_tick_callback(handle)
            if w:cmd('quit')
    handle=u.register_slate_post_tick_callback(tick)
    builtins.starwake_exercise=(handle,tick)
run()
