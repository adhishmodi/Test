# AI Collaboration Protocol
## Intelligent Traffic Monitoring System

**Repository:** https://github.com/adhishmodi/Test  
**Default branch:** main  
**Project owner:** Adhish  
**Technical lead:** ChatGPT  
**Independent reviewer:** Z.ai  
**Frontend specialist:** Google AI Studio (Gemini)

## 1. Purpose

This document defines how the project owner, ChatGPT, Z.ai and Google AI Studio collaborate. Z.ai is used side-by-side with ChatGPT primarily for independent review, cross-checking notebook outputs and identifying defects or overlooked assumptions. The dedicated [Z.ai + ChatGPT workflow](ZAI_COLLABORATION.md) defines that review process. The goals are to prevent conflicting edits, reduce duplicated work, preserve project decisions and deliver verified changes.

GitHub is the source of truth for code, project documentation and accepted decisions.

## 2. Roles and ownership

| Area | ChatGPT | Z.ai | Google AI Studio |
|---|---|---|---|
| Requirements and architecture | Lead | Independent review | Consult |
| Dataset, notebooks and ML | Lead | Independent audit/review | No changes unless assigned |
| Notebook output ZIPs and visual QA | Review and reconcile | Independent checksum, logic and visual review | No changes unless assigned |
| Backend, APIs and database | Lead | Review on request | No changes |
| UI/UX and frontend implementation | Coordinate/integrate | Review on request | Lead assigned UI tasks |
| Testing and QA | Coordinate and verify | Independent second opinion | Execute assigned frontend checks |
| Documentation and decisions | Maintain source of truth | Flag inconsistencies/propose corrections | Document assigned frontend work |
| CI/CD and deployment | Lead | Review on request | No changes unless separately assigned |

The project owner approves requirements, implementation batches, merges and deployments.

## 3. Side-by-side review and hybrid development

- ChatGPT owns the main technical plan, implementation coordination and repository documentation unless the project owner assigns otherwise.
- Z.ai acts as an independent reviewer by default. It should inspect the same pinned GitHub commit/PR and the exact output ZIPs, then report evidence, mismatches, risks and proposed fixes. It must not assume ChatGPT's conclusions are correct.
- ChatGPT must independently assess Z.ai's findings against source code, docs and available artifacts; Z.ai's report is evidence to investigate, not an automatic instruction.
- The project owner shares the same task brief, GitHub links, commit SHA and relevant ZIPs with both agents so their reviews use the same baseline.
- For a review task, both agents should report independently before their findings are reconciled.
- Use [ZAI_COLLABORATION.md](ZAI_COLLABORATION.md) for the detailed handoff prompt, report format and conflict-resolution workflow.

## 3. Hybrid development

Use parallel work only when tasks are independent and file ownership does not overlap.

Use sequential work when one task depends on another agent's output, such as:
1. ChatGPT defines an approved API contract.
2. AI Studio implements the frontend against that contract.
3. ChatGPT reviews integration and coordinates testing.

Do not allow both agents to edit the same files concurrently.

## 4. File ownership

Default ownership:

**ChatGPT**
- Root architecture, API, database, ML and training documents.
- backend/**
- ML-related source and configuration.
- Infrastructure, CI/CD and integration files.
- Cross-cutting security and test configuration.

**Google AI Studio**
- frontend/src/**
- Frontend-specific assets and components.
- Frontend styles and UI-only configuration explicitly assigned in a task.

Ownership can be changed for a specific approved batch. The task brief must list exact allowed paths and excluded paths.

## 5. Approval levels

| Level | Work | Approval |
|---|---|---|
| L0 | Repository inspection, research, analysis and safe checks | Not required |
| L1 | Plans, proposals, architecture drafts and test plans | Not required |
| L2 | Source changes, dependencies, branches, commits, schemas and configuration changes | Explicit batch approval required |
| L3 | Merge, destructive operations, production changes and deployment | Separate explicit approval required |

Approval for one batch does not authorize another batch or a merge/deployment.

## 6. Git workflow

1. Inspect the latest main before beginning.
2. Create a task-specific feature branch.
3. Keep the branch focused on one approved batch.
4. Commit only approved, related changes.
5. Open a pull request against main.
6. ChatGPT reviews the diff and coordinates checks.
7. The project owner reviews and approves the merge.
8. Never push directly to main, force-push over unrelated work, or merge automatically.

Suggested branch names:
- feature/chatgpt/<task>
- feature/aistudio/<task>
- docs/<task>
- fix/<task>

## 7. Required task brief

Every implementation task must state:
- Task ID and objective.
- Owner agent.
- Current repository/branch baseline.
- Allowed file paths.
- Excluded file paths.
- Relevant approved documents.
- Dependencies and risks.
- Acceptance criteria.
- Required tests.
- Expected PR and handoff.

If scope is unclear, stop and ask for clarification rather than guessing.

## 8. Notebook and data workflow

Before creating or renumbering a notebook, inspect the current notebook index, training plan, active phase plan, adjacent notebooks, configuration files and supporting utilities/tests. First document the notebook's purpose, prerequisites, inputs, outputs, execution order and acceptance criteria. Only then implement it in an approved batch.

Notebook numbering is not a substitute for dependency analysis. A notebook must not be created simply because a previous notebook has finished.

The active workflow is Kaggle dataset hosting → Google Colab execution → GitHub code and documentation. Every Colab notebook must have a badge targeting its GitHub main-branch path. Keep datasets, raw media, full derived labels, credentials and model weights out of the public repository.

## 9. Testing and review

ChatGPT coordinates all testing, including AI Studio contributions.

Review every PR for:
- Requirement compliance.
- Correctness and maintainability.
- Security and privacy.
- API and data-contract compatibility.
- Accessibility and responsive behavior where relevant.
- Dependency and license impact.
- Test coverage appropriate to the change.

Use automated checks and independent review where useful. The implementing agent's own explanation is not sufficient evidence.

Report each check as Passed, Failed, Blocked, Not executed or Not applicable.

## 10. Documentation and decisions

- SRS.md is the requirements baseline.
- ARCHITECTURE.md is the approved architecture baseline.
- DECISIONS.md records owner-approved architecture decisions.
- Phase-specific design documents define their own approval status.
- Update relevant documentation when an approved implementation changes behavior or decisions.
- Keep README.md, notebooks/README.md, TRAINING_PLAN.md and phase plans aligned on notebook order and status.
- Never silently change an approved decision.
- Record unresolved decisions and their impact.

## 11. Security and data rules

- Never commit secrets, API keys, credentials or private environment files.
- Do not commit datasets, uploaded media, generated videos or model weights without verified permission.
- Do not retain raw footage or webcam frames by default.
- A job UUID is not authorization.
- Never expose credentials, stack traces, storage keys or internal filesystem paths.
- Verify dataset, package, model and weight licenses independently.
- Do not claim unmeasured model accuracy, FPS or real-time performance.

## 12. Handoff format

Every implementation handoff must include:
1. Objective.
2. Branch and PR.
3. Files changed.
4. Dependencies added or changed.
5. Tests executed and actual results.
6. Review findings.
7. Known limitations and risks.
8. Decisions or approvals still required.

## 13. Conflict resolution

If instructions conflict:
1. Follow the project owner's latest explicit decision.
2. Follow approved SRS and architecture decisions.
3. Follow this collaboration protocol.
4. Follow the relevant role-specific instructions.
5. Ask the project owner if the conflict remains unresolved.

No agent may use a lower-priority instruction to bypass an approval gate.
