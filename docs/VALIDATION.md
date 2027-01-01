# 2.1 validation record

The release was built with TypeScript and Vite. The 53 passing pytest cases include 42 score-range and repeatability checks. Several integration tests make multiple assertions. Two test dependency deprecation warnings were observed. See tests.txt. The browser test uses a separate synthetic database and a 390-pixel width check.

- Backend checks cover document ownership, ticket decisions, expiry, revocation, roles, export permissions, a simulated model response, audit linkage and tampering, archived data recovery, and altered ciphertext rejection.
- Credential tests cover unauthorized reset, administrator reauthentication, temporary expiry, forced replacement, self-service change, session invalidation and exclusion of passwords from event reports.
- The 2.0 migration rehearsal used a disposable fixture with four accounts. Users, tickets, events, documents, reviews, policy and preferences matched across two 2.1 process starts. The previous database was opened read-only.
- The browser walkthrough creates a request, approves it, checks masking and blocking, saves an investigation, downloads a sample PDF and benchmark JSON, and checks missing evidence. Screenshots use synthetic records and an offline model server. The three-minute video is a silent captioned sequence of these screenshots.
- Browser tests require separate empty temporary instances on port 8199 for demo.py and browser_access.py. Do not use your live data.

## Windows acceptance
The new Windows launcher, Docker Desktop upgrade, live GPU inference and hosted GitHub Actions still require verification outside this build environment. Verify the migrated data, test private retrieval and normal chat separately, restart the service, then check the audit chain. Verify a fresh encrypted backup before retiring any previous files. Independent evaluation is outstanding.
