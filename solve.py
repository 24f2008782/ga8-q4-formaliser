"""GA8 Q4 Formaliser's Gauntlet solver (z3 Optimize).
Instance token: FG-D65AE17D24
Rules reconciled from the prose brief (brief governs over the stale data snapshot):
- A: every line <= 4 jobs
- B: clearances per job (eligibility)
- C: separation pairs never share a line
- D: tier precedence (line number = tier, strictly lower tier number required)
- E: distractor guidance -> NOT encoded
- E2: M2 runs EXACTLY 3 jobs (hard equality)
- F/G: J18 barred from M1 is WAIVED by governing Section G -> J18 may use M1 per Section B
Objective: minimise cost (target <= 32).
"""
import json
from z3 import Int, Optimize, If, Sum, sat

COST = {
    "J1": {"M1": 13, "M2": 9, "M3": 12, "M4": 12, "M5": 1, "M6": 10},
    "J2": {"M1": 1, "M2": 10, "M3": 13, "M4": 7, "M5": 8, "M6": 11},
    "J3": {"M1": 1, "M2": 8, "M3": 8, "M4": 8, "M5": 13, "M6": 11},
    "J4": {"M1": 12, "M2": 12, "M3": 11, "M4": 8, "M5": 1, "M6": 7},
    "J5": {"M1": 11, "M2": 11, "M3": 3, "M4": 11, "M5": 11, "M6": 12},
    "J6": {"M1": 13, "M2": 11, "M3": 8, "M4": 9, "M5": 3, "M6": 9},
    "J7": {"M1": 8, "M2": 11, "M3": 8, "M4": 9, "M5": 10, "M6": 1},
    "J8": {"M1": 9, "M2": 10, "M3": 8, "M4": 1, "M5": 12, "M6": 12},
    "J9": {"M1": 13, "M2": 2, "M3": 9, "M4": 10, "M5": 12, "M6": 8},
    "J10": {"M1": 10, "M2": 13, "M3": 3, "M4": 7, "M5": 13, "M6": 7},
    "J11": {"M1": 9, "M2": 9, "M3": 13, "M4": 8, "M5": 10, "M6": 3},
    "J12": {"M1": 11, "M2": 1, "M3": 9, "M4": 10, "M5": 11, "M6": 9},
    "J13": {"M1": 8, "M2": 11, "M3": 3, "M4": 7, "M5": 13, "M6": 12},
    "J14": {"M1": 1, "M2": 8, "M3": 13, "M4": 8, "M5": 10, "M6": 13},
    "J15": {"M1": 10, "M2": 1, "M3": 7, "M4": 12, "M5": 7, "M6": 11},
    "J16": {"M1": 8, "M2": 11, "M3": 10, "M4": 10, "M5": 11, "M6": 3},
    "J17": {"M1": 1, "M2": 10, "M3": 9, "M4": 2, "M5": 13, "M6": 10},
    "J18": {"M1": 1, "M2": 13, "M3": 12, "M4": 9, "M5": 12, "M6": 10},
}
CLEAR = {
    "J1": ["M2", "M5", "M6"], "J2": ["M1", "M3", "M4"], "J3": ["M1", "M5"],
    "J4": ["M2", "M3", "M4", "M5"], "J5": ["M1", "M3"], "J6": ["M4", "M5"],
    "J7": ["M4", "M5", "M6"], "J8": ["M1", "M2", "M4", "M5"], "J9": ["M1", "M2"],
    "J10": ["M2", "M3", "M4", "M6"], "J11": ["M3", "M4", "M6"], "J12": ["M2", "M3", "M6"],
    "J13": ["M3", "M5", "M6"], "J14": ["M1", "M2", "M5", "M6"], "J15": ["M2", "M4", "M5", "M6"],
    "J16": ["M1", "M4", "M6"], "J17": ["M1", "M4", "M5"], "J18": ["M1", "M3", "M6"],
}
SEPARATED = [("J14", "J15"), ("J13", "J14"), ("J13", "J6"), ("J10", "J7"), ("J6", "J7")]
PRECEDENCE = [("J2", "J10"), ("J8", "J16"), ("J5", "J8"), ("J18", "J1")]  # first strictly higher priority (lower tier no.)
LINES = ["M1", "M2", "M3", "M4", "M5", "M6"]
tier = {m: i + 1 for i, m in enumerate(LINES)}

opt = Optimize()
x = {j: Int(f"x_{j}") for j in COST}
for j, lines in CLEAR.items():
    opt.add(x[j] >= 1, x[j] <= 6)
    for m in LINES:
        if m not in lines:
            opt.add(x[j] != tier[m])
for m in LINES:  # A: capacity <= 4
    opt.add(Sum([If(x[j] == tier[m], 1, 0) for j in COST]) <= 4)
opt.add(Sum([If(x[j] == tier["M2"], 1, 0) for j in COST]) == 3)  # E2
for a, b in SEPARATED:  # C
    opt.add(x[a] != x[b])
for hi, lo in PRECEDENCE:  # D
    opt.add(x[hi] < x[lo])
cost = Sum([Sum([If(x[j] == tier[m], COST[j][m], 0) for m in LINES]) for j in COST])
opt.minimize(cost)
assert opt.check() == sat, "no feasible assignment"
model = opt.model()
assignment = {j: LINES[model.eval(x[j]).as_long() - 1] for j in sorted(COST, key=lambda s: int(s[1:]))}
objective = sum(COST[j][assignment[j]] for j in assignment)
print(json.dumps({"assignment": assignment, "objective": objective, "instance": "FG-D65AE17D24"}, indent=1))
assert objective <= 32, objective
