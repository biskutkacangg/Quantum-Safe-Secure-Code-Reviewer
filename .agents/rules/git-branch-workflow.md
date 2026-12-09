---
trigger: always_on
description: Enforce branch-isolation workflow so main is never modified unless explicitly requested in chat.
---

# Git Branch Workflow Rule

1. **Protect `main`:** NEVER commit directly to or push directly to `main` / `origin/main` unless the user explicitly instructs you in the current chat message to commit or push to `main`.
2. **Always Use a New Feature/Fix Branch:** Whenever making code edits, adding features, fixing bugs, or updating project documents in a future task:
   - First check `git branch --show-current`.
   - If currently on `main`, create and switch to a new descriptive branch from `main` before committing (e.g. `git checkout -b feat/<topic>` or `git checkout -b fix/<topic>`).
3. **Explicit Confirmation for `main`:** Only merge into `main` or push to `origin/main` when the user explicitly requests it in chat.
