import unreal
from scene_constants import RUN_MAP


def world() -> unreal.World:
    w = unreal.find_object(None, f"{RUN_MAP}.{RUN_MAP.rsplit('/', 1)[1]}")
    if w is None:
        raise RuntimeError("game world not found")
    return w


def pose_camera(name: str) -> unreal.Actor:
    cams = unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.CineCameraActor)
    for c in cams:
        if c.actor_has_tag(f"pose_{name}"):
            return c
    raise RuntimeError(f"camera {name} missing")


def look_through(name: str) -> None:
    pc = unreal.GameplayStatics.get_player_controller(world(), 0)
    pc.set_view_target_with_blend(pose_camera(name), 0.0)


def console(cmd: str) -> None:
    unreal.SystemLibrary.execute_console_command(world(), cmd)


def run(steps):
    """Drive a generator on the slate tick; it yields ('s', seconds) or ('f', frames) waits."""
    unreal.EditorPythonScripting.set_keep_python_script_alive(True)
    gen = steps()
    st = {"s": 0.0, "f": 0, "h": None}

    def tick(dt: float) -> None:
        st["s"] -= dt
        st["f"] -= 1
        if st["s"] > 0 or st["f"] > 0:
            return
        try:
            kind, n = next(gen)
        except StopIteration:
            unreal.unregister_slate_post_tick_callback(st["h"])
            console("quit")
            return
        except Exception as exc:
            unreal.log_error(f"DRIVE failed: {exc!r}")
            unreal.unregister_slate_post_tick_callback(st["h"])
            console("quit")
            return
        st["s"], st["f"] = (n, 0) if kind == "s" else (0.0, n)

    st["h"] = unreal.register_slate_post_tick_callback(tick)
