"""UE game-mode capture, 12 s warm-up followed by two complete loops."""
from pathlib import Path
import unreal as u, builtins
def run():
    w=None
    phase=0
    out=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Starwake'
    def tick(dt):
        nonlocal phase,w
        try:
            if w is None:
                w=next((x for x in u.ObjectIterator(u.World) if x.get_name() in ('L_AstralDrakes','L_Starwake') and u.GameplayStatics.get_time_seconds(x)>0),None)
                if w is None:return
                u.log('STARWAKE PROFILE '+w.get_name())
                u.log(str([x for x in dir(u.NiagaraComponent) if any(y in x for y in ['deactivate','reset_system','activate','pool','set_variable','is_complete','set_asset'])]))
                u.log(str(u.NiagaraFunctionLibrary.spawn_system_at_location.__doc__))
                u.log(str([x for x in dir(u.LevelSequenceActor) if 'player' in x]))
            now=u.GameplayStatics.get_time_seconds(w)
            def cmd(s): u.SystemLibrary.execute_console_command(w,s)
            if phase==0 and now>12.0:
                cmd('csvprofile start')
                phase=1
            elif phase==1 and now>36.0:
                cmd('csvprofile stop')
                phase=2
            elif phase==2 and now>39.0:
                u.unregister_slate_post_tick_callback(handle)
                u.log('STARWAKE DONE')
                cmd('quit')
        except Exception as e:
            u.log_error('STARWAKE BENCH '+repr(e))
            u.unregister_slate_post_tick_callback(handle)
            if w: u.SystemLibrary.execute_console_command(w,'quit')
    handle=u.register_slate_post_tick_callback(tick)
    builtins.starwake_bench=(tick,handle)
run()
