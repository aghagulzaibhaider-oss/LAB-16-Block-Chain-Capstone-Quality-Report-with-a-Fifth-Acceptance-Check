# Lab 16: Capstone Quality Report with a Fifth Acceptance Check

**Course:** Introduction to Blockchain
**Environment:** Google Colab (Python 3), educational / simulated project

## 1. Purpose

A project is not finished just because its demo works. A quality gate should repeat important behaviours, collect evidence, and list what still needs human review.

This lab builds an automated quality gate (`solution.py`) that:

1. Runs the Week 15 certificate-ledger CLI (`lab.py`) and checks its output for expected evidence strings.
2. Writes the results to a machine-readable JSON report.
3. Lists items automation cannot judge (identity, privacy, stakeholders, design justification, accessibility).

**Required extension:** a fifth acceptance check that creates a temporary ledger and verifies that a nonexistent certificate returns `NOT FOUND`.

## 2. Project structure

```
Week_15_Certificate_Ledger/
    lab.py                  # Week 15 project under test (hash-chained certificate ledger CLI)
Week_16_Quality_Report/
    solution.py             # Week 16 quality gate (main lab solution)
    result_table.py         # Builds result table + flow diagram from the JSON report
    week16_quality_report.json   # generated
    final_quality.json           # generated (--report final_quality.json)
    result_table.png             # generated
    result_diagram.png           # generated
README.md
viva_answers.md
```

Note: the original Week 15 `lab.py` was not supplied with the lab PDFs, so this `lab.py` is a rebuilt version that prints the evidence strings the tester expects. If your instructor gave you the original, run the tester with `--project /path/to/lab.py`.

## 3. How `lab.py` works (Week 15)

| Command | What it does |
|---|---|
| `demo` | Issues a synthetic certificate, revokes it, validates the chain, tampers with a copy and shows validation fail |
| `init --file F` | Creates a new ledger with a genesis block |
| `issue ID --student S --course C --file F` | Appends an `ISSUE` block |
| `revoke ID --file F` | Appends a `REVOKE` block |
| `verify ID --file F` | Prints `NOT FOUND` or `STATUS: ...` plus a chain-validity check |

Each block stores `index`, `timestamp`, `prev_hash`, `action`, `data` and its own SHA-256 `hash`. Changing any earlier block breaks its hash and the links that follow, which is how tampering is detected. A certificate's status is found by replaying the ledger: `NOT FOUND` -> `ISSUED` -> `REVOKED`.

## 4. How `solution.py` works (Week 16)

1. **Find the project.** It uses `--project` if given, otherwise looks for `Week_15_*/lab.py` beside its own folder.
2. **Checks 1-4.** Each runs `lab.py demo` and passes only if the exit code is 0 and the evidence string appears in the output.
3. **Check 5 (new).** It creates a temporary directory, runs `init`, then `verify NO-SUCH-ID`. It passes only if both commands succeed and the output contains `NOT FOUND`.
4. **Report.** It writes the JSON report with each check name, a `passed` flag and the evidence string, plus `manual_review_required`.
5. **Exit status.** It prints the pass rate and exits with code 1 if any check failed.

## 5. Running on Google Colab (step by step)

Run each block in its own cell, in this order.

1. **Create folders**
   ```python
   !mkdir -p Week_15_Certificate_Ledger Week_16_Quality_Report
   ```
2. **Write `lab.py`:** a `%%writefile Week_15_Certificate_Ledger/lab.py` cell containing the Week 15 code.
3. **Write `solution.py`:** a `%%writefile Week_16_Quality_Report/solution.py` cell containing the Week 16 code.
4. **Try the Week 15 project (optional)**
   ```python
   !python Week_15_Certificate_Ledger/lab.py demo
   ```
5. **Run the quality gate**
   ```python
   !cd Week_16_Quality_Report && python solution.py
   ```
6. **Read the JSON report**
   ```python
   !cat Week_16_Quality_Report/week16_quality_report.json
   ```
7. **Custom report name**
   ```python
   !cd Week_16_Quality_Report && python solution.py --report final_quality.json
   !cd Week_16_Quality_Report && python -m json.tool final_quality.json | head -n 65
   ```
8. **Show the extension manually**
   ```python
   !python Week_15_Certificate_Ledger/lab.py init --file /tmp/test.json
   !python Week_15_Certificate_Ledger/lab.py verify NO-SUCH-ID --file /tmp/test.json
   ```
9. **Result table and diagram:** write `result_table.py` into `Week_16_Quality_Report/`, then run
   ```python
   !cd Week_16_Quality_Report && python result_table.py --report week16_quality_report.json
   from IPython.display import Image, display
   display(Image('Week_16_Quality_Report/result_table.png'))
   display(Image('Week_16_Quality_Report/result_diagram.png'))
   ```

## 6. Results obtained

| # | Automated check | Evidence string | Result |
|---|---|---|---|
| 1 | built-in demo | `PASS:` | PASS |
| 2 | issuer decision | `ISSUED STATUS: ISSUED` | PASS |
| 3 | revocation | `REVOKED STATUS: REVOKED` | PASS |
| 4 | tamper detection | `AFTER TAMPERING: (False,` | PASS |
| 5 | unknown certificate (new) | `NOT FOUND` | PASS |

```
AUTOMATED PASS RATE: 5 / 5
PASS: educational project checks passed; manual rubric review still required.
```

Demo output confirming tamper detection:
```
ISSUED STATUS: ISSUED
REVOKED STATUS: REVOKED
CHAIN CHECK: (True, 'chain valid')
AFTER TAMPERING: (False, 'block 1 content does not match its hash')
PASS: demo completed
```

Manual extension check:
```
Initialised /tmp/test.json
NOT FOUND | chain: (True, 'chain valid')
```

## 7. The fifth check: why it matters

A verifier that always answers "valid" would pass the other four checks. Check 5 proves the system does not invent or accept certificates that were never issued: an unknown ID must produce `NOT FOUND` with a clean exit code, using a fresh temporary ledger so no earlier data affects the result.

## 8. Limitations (manual review still required)

Passing five smoke checks is **not** a security certification. These areas need human review:

- Real identity verification
- Privacy
- Stakeholder requirements
- Design justification (is a blockchain actually needed?)
- Accessibility
- Also: deployment governance and incident recovery

This project is educational. The issuer is only a text label, and the ledger is a local JSON file with no digital signatures, multi-party consensus or resilient storage.

## 9. Troubleshooting

- **`Missing Week 15 lab.py`:** run `python solution.py --project /full/path/to/lab.py`.
- **A check shows FAIL:** run `python Week_15_Certificate_Ledger/lab.py demo` and compare its output with the evidence strings in section 6.
- **Files missing after reconnecting:** Colab resets its disk when the runtime resets. Re-run the cells from the top.
