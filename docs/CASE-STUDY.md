# When an AI assistant should decline to answer

**AgentShield 2.1 · Local AI security and investigation**  
**Stack** · Python, FastAPI, SQLite, React, TypeScript, Docker Desktop and Ollama

## The failure that shaped the project
An administrator uploaded a synthetic refund policy with a 17-day limit. A separate analyst could not retrieve the file, yet the assistant offered a plausible generic refund window. The document boundary held in this test. The answer was still misleading.

## Design decision
The backend filters references by account before ranking them. Strict private retrieval returns a matching excerpt or abstains. It skips model generation entirely. This trades conversational flexibility for an answer that can be checked directly against the document. General chat remains available without private retrieval.

![Missing evidence](screens/07-evidence.png)

## Who can act?
An analyst can submit a fictional invoice ticket. The server stores its masked content and an expiry time. An administrator can accept or reject the pending ticket once. The model has no direct tool execution. Auditors can inspect and export event history. Viewers see limited metadata.

![Review workflow](screens/03-review.png)

## What changed after testing?
A failed login needs a different investigation note from a blocked instruction. Reviewers can record status and rationale, then reopen the event. The audit PDF shows recent status changes and omits the notes. A trusted, separately stored checkpoint helps detect changes to earlier audit history.

The original manual password recovery procedure required a terminal. Settings now provides an administrator reset with a short-lived temporary password and session revocation. Automated tests check wrong confirmation, role restrictions, expiry, forced replacement and invalidated sessions.

## Evidence and limitations
The 42 original examples produced 38 correct decisions. The detector missed three flagged requests and blocked one benign question. Tuning against 540 synthetic variants reduced the error count on that same set from 52 to two. The variants reuse 54 base phrases. This improvement is specific to the development suite. Independent testing would require fresh prompts, independently assigned labels and a frozen detector.

![Error analysis](screens/06-matrix.png)

The learning outcome is that retrieval scope, action approval, session control and detection accuracy require separate tests. A high classification score cannot establish authorization correctness.

## Reproduce the work
Run the Python tests, then compare both suites in Evaluation Lab. Use fictional accounts and a private text file. Replay the refund question as the owner and as a different account. Export the audit summary and inspect the decision reason and source. Review the separate validation record for the scope of testing.
