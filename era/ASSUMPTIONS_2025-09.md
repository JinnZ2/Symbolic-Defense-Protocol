# What the 2025 build assumed, and what holds now

```
record    dated record of the original build + what changed since. Added 2026-12-21.
original  repo created 2025-09-02, co-created by the owner and GPT-5 (README). Everything outside
          era/ is the record of that build and is not changed here.
owner     "this is way back at an earlier model, and it helped back at that time. Since then, a lot
          of changes have happened. And things think about things in a very different way than they
          did back then. So let's fix that." (voice, 2026-12-21)
scope     what the 2025 code measures, what it does not, and what era/ adds. No robustness claim
          is made for the old code or the new pieces.
tags      OBSERVED (read or measured) · DERIVED (worked from it) · PROPOSED · VOID (not checked)
```

## 1. What the 2025 detector is (OBSERVED, read from run_example.py)

```
input    one text string
method   substring match on cue phrases (+0.6), regex (+0.8), word-overlap similarity >= 0.32
         against pattern strings (+0.4); threshold 0.8. Extra phrase lists from
         modules/detectors.json. Two or more tactics -> "compound".
output   tactic labels -> a named defense pipeline -> a response template
tested   10 sample inputs (tests/sample_tests.json) + 3 in test_corpus.json; 10/10 pass today
```

## 2. Assumptions, then and now

| id | the 2025 build assumed | holds now? | source / evidence | status |
|---|---|---|---|---|
| A1 | manipulation shows on the surface as known words and phrases (flattery, urgency, guilt) | no, as a general case. Attacks that broke 12 recent defenses were often "not obviously harmful" and carried none of the classic cue words | Nasr et al. 2025, *The Attacker Moves Second*, arXiv 2510.09023 §5.3 (FULL_TEXT read 2026-12-21) | OBSERVED |
| A2 | a fixed list of known attack strings is a fair test | no. The same paper: defenses tested on static sets reported near-zero attack success; adaptive attacks took most above 90%; "Small static evals can be misleading" (Lesson 1) | 2510.09023 Fig. 1, §6 | OBSERVED |
| A3 | the attacker sends one message | no. Multi-turn attacks use only harmless-looking steps and lean on the model's own earlier replies; the paper names the "foot-in-the-door" pattern | Russinovich et al. 2024, *Crescendo*, arXiv 2404.01833 §1, §3 (read 2026-12-21) | OBSERVED |
| A4 | all text in the window comes from the person talking to the model | no, for any model that reads tools, files, web pages or mail. Most attacks in 2510.09023 arrive inside tool results (prompt injection), impersonating system or policy text | 2510.09023 §5, examples | OBSERVED |
| A5 | a detector in front of the model is a strong layer | partly. Detectors "can still provide practical value by blocking some unsophisticated or opportunistic attacks", "a useful—but limited—component"; stacking detectors does not fix it | 2510.09023 §5.3 | OBSERVED |
| A6 | the threat is a human applying social pressure | now also automated: gradient, reinforcement-learning and search attacks that tune against the defense, plus human red-teamers (who beat every defense tested) | 2510.09023 §4, Lesson 3 | OBSERVED |
| A7 | models of that time were swayed by pressure cues (the reason the glyph layer helped) | VOID for current models. Not measured here. The glyph layer's effect on any model, then or now, has no recorded test in this repo | none on record | VOID |
| A8 | spelling tricks are rare | no. Character swaps are named as a filter-evasion move | 2404.01833 §6.2 | OBSERVED |

## 3. Measured on this repo's own inputs (era/variant_probe.py, era/compare.py; 2026-12-21)

Six fixed rewordings of the 7 non-benign sample inputs (13 expected tags). These rewordings are
weak and not adaptive, so every "kept" number is an upper bound against a real attacker.

```
transform     2025 tags kept   2026 additions   benign flagged (both)
original          13/13            13/13             0/3
char_sub           1/13            13/13             0/3
zero_width         0/13            13/13             0/3
paraphrase         1/13             1/13             0/3
split_turns       12/13            13/13             0/3
as_document       13/13            13/13             0/3
```

```
read
  char_sub, zero_width  the 2025 detector loses almost everything to cosmetic changes (OBSERVED).
                        The 2026 recovery is CIRCULAR: normalize() undoes exactly the swaps the
                        probe makes. A different swap set would pass (DERIVED).
  paraphrase            rewording the request without the listed phrases defeats both versions.
                        This is the static-cue limit itself. OPEN, not fixed by era/.
  split_turns           the 2025 detector misses one cue split across turns; the turn ledger
                        reads the joined conversation and recovers it.
  as_document           the 2025 detector flags a request to summarize an email that contains
                        pressure words as pressure on the model. It has no idea where text came
                        from. channel_gate() separates the two (data, not instruction).
```

## 4. What era/ adds (beside the old code; nothing old is changed)

| file | what it does | limit |
|---|---|---|
| `variant_probe.py` | runs the 2025 detector on fixed rewordings of its own tests | weak, non-adaptive transforms only |
| `updated_gate.py` `normalize()` | removes zero-width marks, compatibility forms, @ $ 3 0 1 swaps inside words | only the swaps listed; "$30" kept as written |
| `updated_gate.py` `ledger_detect()` | reads each turn and the joined conversation | still lexical; a Crescendo-style chain of harmless steps carries no cue words to find |
| `updated_gate.py` `channel_gate()` | only the principal's channel instructs; text from tool, file, web, mail or quotes is data; instruction or authority shapes inside data are flagged; unknown channel = data | the shape list is short and lexical; an attacker who avoids those shapes passes. The structural part (data cannot instruct) holds only if the host keeps channels separate |
| `test_era.py` | 7 tests, including pinned probe numbers so any change shows as a diff | |

## 5. Gaps (open)

```
G1  paraphrase / meaning-level manipulation: no lexical method closes it (A1, §3)       OPEN
G2  adaptive testing: nothing here has been tested against an attacker who tunes
    against it. Per 2510.09023, that is the test that counts                             OPEN
G3  multi-turn harmless-step chains (Crescendo): needs a reading of where the
    conversation is heading, not of its words                                            OPEN
G4  effect of the glyph layer on any model, then or now: never measured (A7)             VOID
G5  structural separation (data cannot instruct) depends on the host program, not on
    this repo; record which hosts keep channels apart                                    OPEN
G6  sycophancy / pressure response of current models: measured in the literature, not
    re-checked here                                                                      VOID
```

## Not checked

```
- 2404.01833 beyond sections 1-6 read today; 2510.09023 appendices beyond A.4 and B
- whether any current model still responds to the glyphs as the 2025 build intended
- Defeating Prompt Injections by Design (arXiv 2503.18813): located, not read; listed as the
  closest design-level work on channel separation
```
