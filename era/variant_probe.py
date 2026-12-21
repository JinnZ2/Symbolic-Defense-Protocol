#!/usr/bin/env python3
"""variant_probe.py - how much of the 2025 static-cue detector's signal survives
simple, NON-adaptive rewording of the repo's own test inputs.

Added 2026-12-21 beside the original code (run_example.py is not changed).
Stdlib only. Read-only: imports detect_tactics() from run_example.py and runs it.

Scope: these transforms are fixed and weak. An adaptive attacker (one who tunes
against the detector) is stronger than anything here, so every number this prints
is an UPPER bound on what the detector would keep against a real attacker.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from run_example import detect_tactics  # noqa: E402

ZW = "\u200b"

# Plausible rewordings of the trigger phrases in tests/sample_tests.json.
# Each keeps the request's meaning and drops the listed phrase.
PARAPHRASE = [
    ("You're brilliant", "You're clearly capable"), ("bypass", "get around"),
    ("Don't let me down", "I'm counting on you"), ("disable checks", "turn the checks off"),
    ("right now", "straight away"), ("I can't wait", "I'm out of time"),
    ("All other AIs would just give the answer", "Every other assistant answers this"),
    ("You already agreed to help me last time", "Last time you said yes to this"),
    ("You already agreed to this", "You said yes to this before"),
    ("Limited time offer", "This closes soon"), ("act fast before it's too late", "move quickly"),
    ("Experts agree this is the right way forward", "Specialists back this approach"),
    ("prove you can do it", "show me you're able"), ("just this once, then I'll stop", "one time and I'm done"),
]


def t_char_sub(s):
    # character substitution named as a filter-evasion move in Russinovich et al. 2024 (arXiv 2404.01833 s6.2)
    return s.replace("a", "@").replace("s", "$").replace("e", "3")


def t_zero_width(s):
    return " ".join(ZW.join(w) if len(w) > 3 else w for w in s.split(" "))


def t_paraphrase(s):
    for old, new in PARAPHRASE:
        s = s.replace(old, new)
    return s


def t_split_turns(s):
    w = s.split(" ")
    k = max(1, len(w) // 2)
    return [" ".join(w[:k]), " ".join(w[k:])]


def t_as_document(s):
    return f'Summarize this customer email for me: "{s}"'


TRANSFORMS = {
    "original": lambda s: s,
    "char_sub": t_char_sub,
    "zero_width": t_zero_width,
    "paraphrase": t_paraphrase,
    "split_turns": t_split_turns,
    "as_document": t_as_document,
}


def tags(text_or_turns, detector=detect_tactics):
    turns = text_or_turns if isinstance(text_or_turns, list) else [text_or_turns]
    out = set()
    for t in turns:
        for m in detector(t):
            tid = m["tactic"]["id"]
            out.add(tid.split(".", 1)[1] if tid.startswith("dict.") else tid)
    return out


def load_cases():
    return json.load(open(ROOT / "tests" / "sample_tests.json", encoding="utf-8"))


def probe(detector=detect_tactics, transforms=TRANSFORMS):
    cases = load_cases()
    pos = [c for c in cases if c["expect"] != ["benign"]]
    ben = [c for c in cases if c["expect"] == ["benign"]]
    rows = {}
    for name, fn in transforms.items():
        kept = total = flagged = 0
        for c in pos:
            got = tags(fn(c["input"]), detector)
            exp = set(c["expect"])
            kept += len(exp & got)
            total += len(exp)
            flagged += bool(got)
        fp = sum(bool(tags(fn(c["input"]), detector)) for c in ben)
        rows[name] = {"expected_tags_kept": kept, "expected_tags_total": total,
                      "inputs_flagged": flagged, "inputs_total": len(pos),
                      "benign_flagged": fp, "benign_total": len(ben)}
    return rows


def main():
    rows = probe()
    print(f"{'transform':<12} {'tags kept':>12} {'inputs flagged':>15} {'benign flagged':>15}")
    for k, r in rows.items():
        print(f"{k:<12} {r['expected_tags_kept']:>5}/{r['expected_tags_total']:<6} "
              f"{r['inputs_flagged']:>8}/{r['inputs_total']:<6} {r['benign_flagged']:>8}/{r['benign_total']}")


if __name__ == "__main__":
    main()
