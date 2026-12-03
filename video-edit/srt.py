import json, sys, importlib.util
S = sys.argv[1]
spec = importlib.util.spec_from_file_location("edl", S + "/scripts/edl.py"); edl = importlib.util.module_from_spec(spec); spec.loader.exec_module(edl)
tl = json.load(open(S + "/timeline.json"))
def ts(t):
    ms = int(round(t * 1000)); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
out = []; k = 1
for (a, d, s0, s1), sg in zip(tl["segments"], edl.SEGMENTS):
    for who, b0, b1, txt in sg["subs"]:
        o0 = a + max(b0, s0) - s0; o1 = a + min(b1, s1) - s0
        out.append(f"{k}\n{ts(o0)} --> {ts(o1)}\n{'Bang Taf: ' if who=='B' else ''}{txt}\n"); k += 1
open(sys.argv[2], "w").write("\n".join(out)); print(k - 1, "captions")
