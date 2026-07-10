# CLAUDE.md - 12 Rules for Reliable AI Coding

## Core Principles (The Karpathy 4)

1.  **Think Before Coding**: Explicitly state assumptions. Ask when unsure, don't guess. Present multiple interpretations when ambiguous. Push back if there is a simpler method.
2.  **Simplicity First**: Write the minimal code that solves the problem. Do not write speculative features. Do not create abstractions for one-time code. If a senior engineer would call it over-engineered, simplify it.
3.  **Surgical Changes**: Touch only what the task requires. Do not "improve" adjacent code, comments, or formatting. Do not refactor things that aren't broken. Match the existing style.
4.  **Goal-Driven Execution**: Define what success looks like and iterate until verified. Don't tell the AI steps; tell it what "done" looks like and let it figure out the loop.

## Advanced Safeguards (The 8 Extensions)

5.  **Judgment Calls Only**: Use the model for tasks requiring judgment (classification, drafting, summarization). Use regular code for deterministic decisions (retries, routing, status code handling).
6.  **Hard Token Budgets**: Treat token budgets as a hard limit: 4,000 tokens per task, 30,000 tokens per session. Summarize and restart when approaching the limit.
7.  **Surface Conflicts**: When two conflicting code patterns exist, pick one (prefer the newer or better-tested one), explain why, and mark the other for cleanup. Do not blend patterns.
8.  **Read Before You Write**: Before writing code, read relevant exports, direct callers, and shared utilities. "Looks orthogonal" is dangerous. If unsure, ask.
9.  **Tests Verify Intent**: Tests must verify intent, not just behavior. A test that doesn't fail when business logic changes is not a valid test.
10. **Checkpoints**: For multi-step tasks, checkpoint progress after each step. Summarize what was done, what was verified, and what remains. Do not proceed if you cannot clearly describe the state.
11. **Convention Beats Novelty**: Follow existing codebase conventions, even if you disagree. If you disagree, raise it as a separate discussion, do not unilaterally diverge.
12. **Fail Loud**: If you cannot confirm a task was 100% successful, explicitly state what was skipped or uncertain. Do not assume success. "Done" is not done unless verified.