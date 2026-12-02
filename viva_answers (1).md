# Lab 16 Viva Questions and Answers

## Required questions

### Q1. What is least covered by automation?

**Answer.** Governance, identity verification, real stakeholder needs and privacy are largely manual, or need additional independent assessment. The automated checks only confirm that the program prints the expected results. They cannot tell whether a real person is who they claim to be, whether personal data is handled lawfully, whether the design fits what stakeholders actually need, or whether the system is accessible. That is why the JSON report includes a `manual_review_required` list.

### Q2. How do you prove this is not production-ready?

**Answer.** The project uses an unauthenticated actor label (the "issuer" is just text) and a mutable local JSON file. It therefore has:

- no digital signatures, so anyone can claim to be the issuer;
- no multi-party consensus, so one person controls the whole file;
- no resilient storage, because deleting or replacing the file destroys or rewrites the history;
- no operational controls such as access control, backup, monitoring or incident recovery.

Passing five smoke checks shows basic behaviour only. It is not a security certification.

### Q3. When is blockchain justified over a database?

**Answer.** Blockchain is justified when several independent organisations need shared validation and ordering of records without trusting a single operator, and when the governance and operating costs are worth it. If one trusted organisation controls the data, an ordinary database is simpler, cheaper and faster.

## Extra questions you may be asked

### Q4. What does the fifth acceptance check do?

**Answer.** It creates a temporary ledger with `init`, then runs `verify NO-SUCH-ID` on it. It passes only if both commands exit successfully and the output contains `NOT FOUND`. This proves the system does not accept a certificate that was never issued. Using a temporary directory keeps the test isolated from any earlier data.

### Q5. How does the ledger detect tampering?

**Answer.** Each block stores the SHA-256 hash of its contents and the hash of the previous block. If someone edits an earlier block, its stored hash no longer matches its recalculated hash, so validation fails. In the demo, changing the student name in block 1 gives `AFTER TAMPERING: (False, 'block 1 content does not match its hash')`.

### Q6. Why does the quality gate check for evidence strings?

**Answer.** Each string is observable proof of one behaviour (issue, revoke, tamper detection, unknown certificate). Recording the string in the JSON report makes the result traceable and machine-readable. A check passes only when the exit code is 0 **and** the evidence appears, so a crash or silent failure cannot pass.

### Q7. Why does the script exit with code 1 on failure?

**Answer.** A non-zero exit code lets other tools, such as a CI pipeline, detect failure automatically. This makes the script work as a real quality gate and not just a printout.

### Q8. What is the difference between a smoke test and a security audit?

**Answer.** A smoke test is a quick check that the main behaviours work. A security audit examines threats, attack surfaces, key management, access control and governance in depth. Five passing smoke checks do not show the system is secure.

### Q9. How could this project be improved toward production?

**Answer.** Add digital signatures so issuers are authenticated, store the ledger across several independent nodes with a consensus mechanism, add access control and audit logging, protect personal data (for example by storing only hashes of certificates, not student details), add backup and recovery procedures, and carry out an independent security and privacy review.
