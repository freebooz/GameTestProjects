"""Back-to-back game profiles. Change system only during an empty interval.
Use a 12s warm-up for each system, then capture exactly two 12s loops.
"""
from pathlib import Path
import unreal as u,builtins,traceback
def run():
    dest=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Starwake'
    dest.mkdir(exist_ok=True,parents=True)
    w=None
    gs=u.GameplayStatics
    def cmd(s):u.SystemLibrary.execute_console_command(w,s)
    def tasks():
        yield .05
        components=[a.get_component_by_class(u.NiagaraComponent) for a in gs.get_all_actors_of_class(w,u.NiagaraActor)]
        assert len(components)==3
        levels=[('Optimized','Starwake/NS_Starwake'),('Control','Dragon/NS_AstralDrakes'),('Lite','Starwake/NS_Starwake_Lite')]
        if "-StarwakeReverse" in u.SystemLibrary.get_command_line():levels.reverse()
        systems=[u.load_asset('/Game/ArcaneMissiles/'+path) for tag,path in levels]
        assert all(systems)
        for i,(tag,path) in enumerate(levels):
            start=i*48.
            if i:
                yield start-.07
                for nc in components:nc.set_asset(systems[i])
            u.log('STARWAKE WARMUP '+tag)
            yield start+5.50
            cmd('Shot filename='+(dest/(tag+'Warmup.png')).as_posix()+' -nosuffix')
            yield start+12.
            u.log('STARWAKE BEGIN '+tag)
            cmd('csvprofile start')
            yield start+36.
            cmd('csvprofile stop')
            u.log('STARWAKE END '+tag)
        yield 136.
        u.log('STARWAKE DONE')
    steps=tasks()
    due=next(steps)
    def tick(dt):
        nonlocal w,due
        try:
            if w is None:
                w=next((x for x in u.ObjectIterator(u.World) if x.get_name()=='L_Starwake' and gs.get_time_seconds(x)>0),None)
                if not w:return
            if gs.get_time_seconds(w)>=due:due=next(steps)
        except StopIteration:
            u.unregister_slate_post_tick_callback(handle)
            cmd('quit')
        except Exception:
            u.log_error('STARWAKE FAILED '+traceback.format_exc())
            u.unregister_slate_post_tick_callback(handle)
            if w:cmd('quit')
    handle=u.register_slate_post_tick_callback(tick)
    builtins.starwake_compare=(handle,tick)
run()
