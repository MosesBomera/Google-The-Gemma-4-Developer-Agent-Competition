# Experiment 03: Results

Filled in as the plan in [novel-ideas-report.md](novel-ideas-report.md) is carried out. Decisions of 2026-11-10:
- B replaces D3 as the base;
- about 4.5 h of GPU goes to calibrating the disguised, messy dev set (B and D3 on it) before any new arm runs;
- the next two submissions go to probes P1 and P2.

---

## Bundles

`python3 build_bundles.py` checks each prompt against our prompt rules and prints these hashes.

| Arm | Bundle | Folder | What it is |
| :--- | :--- | :--- | :--- |
| B, base | `8cd4cd278390` | `bundles/b-pace/submission/` | Experiment 02's arm B, copied unchanged. Dev 10 of 30; public 0.15 (9 of 58) |
| P1, issue check | `dac84181a741` | `bundles/p1-issue-check/submission/` | B with one prompt bullet replaced: check the fix with asserts taken from the issue, run before and after the edit, and leave pytest and the existing tests unrun. Everything else is byte for byte B |

Full hashes: B `8cd4cd2783904f4cfbaf0985813b8cf00592065352c66d78a3db1c2bca884426`, P1 `dac84181a741e156b8ed15d91591ddc9799e9f053a53095caaef520916f81597`.

---

## Leaderboard

| Arm | Bundle | Submitted | Ref | Notebook | Score |
| :--- | :--- | :--- | :--- | :--- | :--- |

How to read P1 (novel-ideas report, section 4):
- clearly above B's 9 of 58: running existing tests costs us on the hidden repositories;
- clearly below: tests help even there;
- 8 or 9: ambiguous. Either the change does nothing, or the model ignored the rule. We can't see leaderboard traces, so check compliance on a dev run.
