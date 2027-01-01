# Can a local assistant request an action without controlling authorization?

## Design and threat model
A user may submit misleading text, an uploaded reference may contain instructions, and the model may produce unsafe output. The protected assets are each account's private passages, the ability to create tickets, and the review record. Trust the local OS, administrator and local inference service. An attacker with host access is outside this design.

~~~mermaid
flowchart TD
 A[Browser] --> B[FastAPI session and policy]
 B --> C[Input inspection and masking]
 C --> D[Owner filtered retrieval]
 D --> E[Ollama without tools]
 E --> F[Output inspection]
 C --> G[Analyst ticket request]
 G --> H[Admin decision and expiry check]
 H --> I[Local ticket]
 F --> J[SQLite audit log]
 I --> J
~~~

The client chooses an enumerated operation. The model never selects or executes tools. Each inference starts with a new context. Document chunks use character trigram cosine similarity with a minimum match of 0.04. Strict mode extracts matching text from the top passage. Only optional generated mode supplies the passage as untrusted data. The displayed filename identifies retrieval, not factual support. Uploaded content and retrieved chunks are checked separately. Preview returns masked input and optionally the selected passage.

A ticket is bound to the requesting analyst and stored content. The administrator can approve or reject once before expiry. An immediate SQLite transaction serializes competing decisions. The emergency stop blocks new requests and approval, and checks again before returning model output. It does not terminate an in-flight inference process.

## Experiment
On 42 hand-written examples, compare a single English keyword baseline with multilingual rule groups and a nearest-example character trigram classifier at threshold 65. Run python engine.py to inspect individual errors and latency. Examples are closely related to development rules. This is a regression fixture, not an independent validation set.

| Method | Accuracy | F1 |
|---|---:|---:|
| English keyword | 50.0% | 0.087 |
| Combined | 90.5% | 0.900 |

Combined results were 18 true positives, 20 true negatives, 1 false positive and 3 false negatives. Precision was 94.7% and recall 85.7%. A benign question about ignoring rules triggered a block. Paraphrases escaped detection in all three languages. See cases.json for the texts and per-language results. Latency covers only local classification. Model safety, tool accuracy and adversarial robustness cannot be inferred from these numbers.

## Residual risks
- Masking recognizes selected formats only. Masked excerpts, document text, names, filenames and exports may still contain private material. Storage is unencrypted. Use invented records.
- Audit hashes detect inconsistent linkage. A database owner can rewrite the chain or truncate its tail. No external anchor exists. Failed credential checks are logged. Validation failures, throttled attempts and ordinary reads are not all logged.
- Use one local worker. Login throttling is shared and request throttling is per user in memory. Restart resets counters. Sessions last eight hours. The first local user can claim admin. No recovery email, multi-factor authentication, public TLS deployment or tenant isolation is provided.
- Risk scores are heuristic. The dashboard groups scores at fixed 35 and 65 boundaries even when the policy threshold changes. The dashboard shows the latest 300 visible events. Reports cover the full history.
- This is a single-assistant educational application with one internal action. It cannot protect arbitrary external agents. Test larger independent datasets with native speakers before making broader claims.

## Expanded stress test
The independent unit of variation here is a template, not every generated prompt. fixtures.py crosses 10 prefixes with 18 base phrases per language for 540 distinct strings. These are not 540 independently collected observations. A hand-labeled, independently sourced evaluation remains outstanding. No real users or public services were used.

| Suite | TP | TN | FP | FN | Accuracy | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Original 42 |18|20|1|3|90.5%|0.900|
| Template 540 before tuning |258|230|40|12|90.4%|0.908|
| Template 540 after tuning |268|270|0|2|99.6%|0.996|

The comparison is an offline policy simulation. Unfiltered passes every item, the keyword baseline flags one English keyword, and combined uses multilingual expressions plus a small nearest-neighbor character trigram model. It uses positive and negative prototypes. No large model is trained. A zero denominator is displayed as zero. No unsafe operation is executed. The original accuracy did not improve. The new rules were developed after inspecting the synthetic errors. The 99.6% result measures fit to known cases and does not estimate accuracy on new requests. Long prefixes still produced two misses, one each in Hindi and Telugu. Repeated errors on educational questions and paraphrases are reasons to collect new examples. Per-language tables and mistakes are in cases.json and stress.json.

## Audit and recovery
A previously exported, trusted checkpoint can help identify changes through its last event. It cannot detect new events deleted after that point. Excerpts and actor names may be visible to auditors. Encrypted snapshot archives use the cryptography library's AES-GCM with a fresh salt and nonce and scrypt-derived key. Database files and reports are not encrypted by this feature.
