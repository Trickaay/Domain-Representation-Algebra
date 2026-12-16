"""Exploratory removal of the spanning-preparation certificate."""
import numpy as np
from selector import fit, choose
from selection import BANKS, TARGETS, I, scramble


def decide(p, histories, labels, auxiliary=()):
    # The witness is not an available bank. The state dimension is at most four.
    joint = [row for _, rows in histories for row in rows]+labels+list(auxiliary)
    unit = [[int(i == j) for j in range(4)] for i in range(4)]
    if fit(joint, unit, p) is None:
        return "uncertain", None
    decision = choose(p, histories, labels, 4, 4)
    return ("selected" if decision is not None else "impossible"), decision


def run():
    results = {}
    for p in (2, 3, 5, 7):
        for pool in ("all", "unmarked"):
            rows = {"selected": 0, "impossible": 0, "uncertain": 0, "resolved_by_mark": 0,
                    "deficient_deferred": 0}
            for seed in range(801, 813):
                rng = np.random.default_rng(seed)
                X = scramble(rng, 4, p)
                keys = [k for k in BANKS if pool == "all" or not k.startswith("mark")]
                rng.shuffle(keys)
                arms = [(BANKS[k][0], scramble(rng, len(BANKS[k][1]), p) @ BANKS[k][1])
                        for k in keys]
                for T in TARGETS.values():
                    for deficient in (False, True):
                        preps = X[:, [0, 1, 2, 0]] if deficient else X
                        histories = [(fee, (op @ preps % p).tolist()) for fee, op in arms]
                        labels = (T @ preps % p).tolist()
                        witness = (I[:1] @ preps % p).tolist()
                        outcome, decision = decide(p, histories, labels)
                        extra, checked = decide(p, histories, labels, witness)
                        if deficient:
                            assert outcome == extra == "uncertain"
                            rows["deficient_deferred"] += 1
                            continue
                        reference = choose(p, histories, labels, 4, 4)
                        assert extra != "uncertain" and checked == reference
                        if outcome != "uncertain":
                            assert decision == reference
                        else:
                            rows["resolved_by_mark"] += 1
                        rows[outcome] += 1
            results[f"{p}-{pool}"] = rows
    return results
