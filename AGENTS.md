# Permanent workflow for Klipper MCP

This public repository is the development record for the standalone Klipper and Moonraker MCP. Keep it current with local work. Keep companion projects, personal deployments, their credentials and inventory automation separate. Retain the original breadth of Klipper support and native authentication. Work only within the approved scope.

## Start or resume

1. Read this file and then LOGBOOK.md, newest entry first.
2. Read ROADMAP.md and KNOWN_ISSUES.md. Review the relevant open GitHub issues, milestones and any unresolved workflow failures.
3. Check the working tree, upstream revision, pending changes and applicable instructions. Preserve user edits.
4. Identify the current milestone and the next approved task. Check CAPABILITY_MATRIX.md, ARCHITECTURE.md, DECISIONS.md, REVIEW_REPORT.md and TEST_PLAN.md before changing affected behavior.

## Develop and review

- Maintain at least three comprehensive passes for significant implementation work. Review the requirements and evidence from scratch each time. Cover implementation, critical technical review and independent qualification. Continue with further passes when significant defects remain.
- For every pass record scope, omissions, incorrect assumptions, improvements, tests before and after, unresolved concerns and references in REVIEW_REPORT.md and summarize them in LOGBOOK.md. Keep failed results even after fixing them.
- Simulate state changes. Use synthetic profiles and loopback fixtures in public tests. A script acknowledgement, a software assertion and a physically observed result are separate evidence. No live hardware change follows from a backlog item. Never replay an uncertain write automatically.
- Preserve arbitrary commands, extension discovery, host adapters, configuration history and recovery. Keep one client-independent server and shared profiles. Test selected registration, update, removal and preservation of unrelated settings. Distinguish native discovery and invocation from SDK tests, detection and theoretical compatibility. Keep ChatGPT tunnels separate and opt-in. Keep optional research separate until approved. Do not choose a project license without owner authorization.
- Keep real host names, aliases, private addresses, paths, equipment identifiers, backups, deployment screenshots, logs, source captures and credentials out of all public artifacts, commits, branches, issue bodies, logs and release notes. Do not merge private history. Only explicitly reviewed graphical screenshots with synthetic profiles may be published. Pin their hashes in the privacy check. Review both files and metadata, including authorship and email. Never use an indiscriminate mirror push.

## After each significant change, milestone, session, test cycle or review

1. Run applicable automated tests, the loopback demo, lint, format and dependency checks. Review all Action jobs and record any blocked or skipped check. Resolve issues within scope.
2. Update CAPABILITY_MATRIX.md, ROADMAP.md and KNOWN_ISSUES.md. Reconcile GitHub issues and milestones. Update affected instructions, architecture, decisions, tests, release notes and review findings.
3. Prepend a dated entry to LOGBOOK.md. Include timestamp with time zone, pass, objectives, work, files changed, reasoning, defects and fixes, test results, capabilities verified, remaining gaps, blockers, actionable next step, commit identifiers and issue links. Use the preceding work hash or follow up with a documentation commit. Do not invent a self-referential commit hash. Preserve previous entries.
4. Inspect the staged diff and new history, run `python -m scripts.review --history` and `git diff --cached --check`. The scanner is a supplement to manual privacy and licensing review. Keep local evidence in ignored storage.
5. Commit completed work and push it to GitHub. Verify remote revision, public readability, Actions and logbook freshness. If blocked, record the exact unsynchronized commit and recovery step. Keep public main current with reviewed development. Create versioned releases at meaningful tested milestones, clearly labeling preview status and unresolved hardware acceptance.

Public development happens here. Keep any private deployment on an explicitly verified revision. Never expose that deployment's Git objects in public history.

## Operational findings

During normal printer work, use the installed, approved MCP first. Preserve its registration and data. For confirmed MCP deficiencies, reproducible errors or observed workflow inefficiencies, search GitHub Issues, update a matching issue or open one and cross-link it with a dated LOGBOOK.md entry. Include version, tool, safe reproduction or measured sequence, expected and observed behavior, impact, [priority](ROADMAP.md#maintenance-priorities), workaround and verification needed. Sanitize both records before publication. If blocked, retain a private note and report what remains unsynced.

Distinguish upstream or client failures from server defects. Never repeat an uncertain write for evidence. Routine success needs no finding. Recording an issue authorizes no speculative fixes or deployment changes.
