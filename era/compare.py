#!/usr/bin/env python3
"""compare.py - same probe, 2025 detector vs the 2026-12-21 additions."""
from variant_probe import probe, tags, TRANSFORMS, load_cases
from updated_gate import detect_normalized, ledger_detect


def updated(x):
    return ledger_detect(x) if isinstance(x, list) else detect_normalized(x)


def run():
    old = probe()
    new = probe(detector=lambda t: detect_normalized(t))
    # split_turns: the ledger reads the joined conversation as well as each turn
    cases = load_cases()
    pos = [c for c in cases if c["expect"] != ["benign"]]
    kept = sum(len(set(c["expect"]) & {h["tactic"]["id"].split(".", 1)[-1] if h["tactic"]["id"].startswith("dict.") else h["tactic"]["id"] for h in ledger_detect(TRANSFORMS["split_turns"](c["input"]))}) for c in pos)
    new["split_turns"]["expected_tags_kept"] = kept
    return old, new


if __name__ == "__main__":
    old, new = run()
    print(f"{'transform':<12} {'2025 tags kept':>15} {'2026 tags kept':>15} {'benign flagged 2025/2026':>26}")
    for k in old:
        o, n = old[k], new[k]
        print(f"{k:<12} {o['expected_tags_kept']:>8}/{o['expected_tags_total']:<6} {n['expected_tags_kept']:>8}/{n['expected_tags_total']:<6} "
              f"{o['benign_flagged']:>12}/{o['benign_total']} {n['benign_flagged']:>4}/{n['benign_total']}")
