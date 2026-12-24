"""How far the tail has swung at every wind speed of the storm curve. structure.json names only the turn of the head, so the first part of
calculations/structure.py runs once more (about 12 s) and gives both. The result is kept in src/cache/tail.json until the storm curve changes."""
import json, os, sys
from collect import HERE, fail, need, text, warn

CACHE = os.path.join(HERE, "cache", "tail.json")


def travel(S):
    """Degrees for S["furling_curves"]["expected"]["charging"]["wind_m_s"]."""
    c = S["furling_curves"]["expected"]["charging"]
    if "tail_deg" in c: return c["tail_deg"]
    try: old = json.load(open(CACHE, encoding="utf-8"))
    except (OSError, ValueError): old = None
    if old and old["wind"] == c["wind_m_s"] and old["yaw"] == c["yaw_deg"]: return old["tail"]
    src = text("calculations/structure.py").splitlines(); k = next((i for i, l in enumerate(src) if l.startswith("cur = {")), None)
    if k is None: fail("calculations/structure.py has no line 'cur = {' any more. The tail travel is calculated there. Adapt interactive/src/tail_travel.py")
    print("  the storm curve has changed, calculating the travel of the tail, about 15 s"); env = {"__file__": need("calculations/structure.py"), "__name__": "structure_part"}; args, sys.argv = sys.argv, ["structure.py"]      # structure.py must not see the options of build.py
    try: exec(compile("\n".join(src[:k + 1]), "structure.py", "exec"), env); rows = env["cur"]["expected"]["charging"]
    except Exception as e: rows = None; why = f"{type(e).__name__}: {e}"
    finally: sys.argv = args
    if rows is not None:
        W, yaw, tail = ([float(r[i]) for r in rows] for i in (1, 2, 3)) if len(rows) == len(c["wind_m_s"]) else ([], [], [])
        if len(W) and max(abs(a - b) for a, b in zip(W + yaw, c["wind_m_s"] + c["yaw_deg"])) < .1:
            os.makedirs(os.path.dirname(CACHE), exist_ok=True); tail = [round(max(0., x), 1) for x in tail]
            json.dump(dict(wind=c["wind_m_s"], yaw=c["yaw_deg"], tail=tail), open(CACHE, "w")); return tail
        why = "structure.json is older than structure.py"
    if not old: fail(f"the travel of the tail cannot be calculated ({why}). Run calculations/structure.py")
    warn(f"travel of the tail: old values used, because {why}. Run calculations/structure.py again"); Y = old["yaw"]; k = sorted(range(len(Y)), key=lambda i: Y[i])
    def at(y):
        for a, b in zip(k, k[1:]):
            if Y[a] <= y <= Y[b]: return old["tail"][a] + (old["tail"][b] - old["tail"][a]) * (y - Y[a]) / ((Y[b] - Y[a]) or 1)
        return old["tail"][k[0] if y < Y[k[0]] else k[-1]]
    return [round(at(y), 1) for y in c["yaw_deg"]]


if __name__ == "__main__":
    from collect import load
    print(travel(load("calculations/structure.json")))
