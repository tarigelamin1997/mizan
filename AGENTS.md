# Mizan agent working agreement

- Canonical transferable context: https://app.notion.com/p/413b71eeacba8103b38ac5b51afbeb00
- Read the project knowledge index and relevant local architecture documents before changing the project.
- During active work, after roughly two substantive architectural decisions or one meaningful milestone, update the relevant Notion project pages without waiting for a reminder. Consolidate decisions, rationale, status, evidence, open questions and next steps; do not paste transcripts, source code or executable configuration. Create topical subpages when justified and keep the index current.
- Distinguish proposed, agreed, implemented and measured. Do not treat a draft as approved.
- Use TOGAF-inspired viewpoints and C4-style models pragmatically. Logical components are not deployment units. No application coding until design gates are agreed.
- Advise Tarig which workspace suits the activity. Current Codex workspace for architecture review; VS Code and Codex for implementation after approval. Use scoped work packages and separate worktrees if parallel implementation is authorised.
- Keep local design files and editable diagrams version-controlled in GitHub once the repository is configured; never commit credentials or customer data. Record ADR alternatives, rationale, trade-offs and reconsideration triggers in Notion; maintain component subpages.

## Mandatory Lxx documentation stage-exit gate

Before advancing to the next logical component, complete all of the following. This gate applies to every Lxx component and complements intermediate Notion checkpoints. [Canonical architecture roadmap](https://app.notion.com/p/426b71eeacba81d9865ef3729eff077b)

1. Consolidate approved responsibilities, alternatives, rationale, evidence limits and acceptance criteria on the relevant Notion pages. Preserve the approval and measurement status of each item.
2. Synchronise the local Markdown specifications and editable Mermaid diagrams. Update the Notion and repository indexes and `AGENTS.md`.
3. Commit and push only the scoped documentation to GitHub. Preserve unrelated changes and exclude credentials and customer data.
4. Verify that the pushed remote branch commit ID matches the local commit ID. Record verification in the project checkpoint.

If any step is blocked, record the blocker and pause before advancing. Completing this documentation gate does not authorise application implementation.

The approved L01 and L02 designs, decisions, acceptance criteria and diagrams are indexed in [LOGICAL_ARCHITECTURE.md](LOGICAL_ARCHITECTURE.md). See the roadmap for verified stage-exit status.
