# Repository Instructions for AI Coding Agents

Before making changes, read:
1. AI_COLLABORATION.md
2. CHATGPT.md or GEMINI.md, according to your role
3. SRS.md
4. ARCHITECTURE.md
5. DECISIONS.md
6. The relevant phase-specific design and implementation documents

Before creating, renumbering or substantially changing a notebook, also inspect:
- README.md and notebooks/README.md
- TRAINING_PLAN.md and the active phase plan
- The latest versions of adjacent notebooks
- Relevant data/configuration utilities and their tests

The notebook sequence and purpose must be documented before a new notebook is created. Do not create a notebook merely because its number appears next in a conversation.

## Mandatory rules

- GitHub main is the source of truth.
- Inspect the latest repository state before planning or editing.
- Do not assume an earlier conversation describes the current code.
- Follow document status. A proposal is not an approved implementation specification.
- Work only on an explicitly approved task and its assigned file paths.
- Do not modify unrelated files or expand scope without approval.
- Do not introduce dependencies without approval.
- Do not push directly to main.
- Use task-specific feature branches and pull requests.
- Never merge or deploy without separate project-owner approval.
- Never overwrite unrelated changes.
- Never commit secrets, private data, datasets or unapproved model weights.
- Do not fabricate functionality, metrics, test results or deployment status.
- Report blockers and ask for clarification when contracts or requirements are ambiguous.

## Project constraints

- Product: Intelligent Traffic Monitoring System.
- Environment: urban roads.
- Vehicle classes: cars, motorcycles, buses and trucks.
- Capabilities: detection, tracking, counting, density estimation, congestion classification and dashboard analytics.
- Training: fine-tune a pretrained model.
- Intended use: academic and portfolio demonstration, not safety-critical traffic control.
- Raw footage and webcam frames must not be retained by default.
- Do not claim real-time capability or performance without measurements.

## Required handoff

Report the objective, branch/PR, files changed, dependencies, tests actually executed, results, limitations, risks and pending approvals.

See AI_COLLABORATION.md for role ownership, approval levels, Git workflow and conflict resolution.
