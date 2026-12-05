# Global Codex skills index

Slim optimized index. Load the matching on-demand `SKILL.md` only when its trigger applies.

| Skill | Trigger |
| --- | --- |
| `athos-it-department` | explicit-only phased discovery, planning, and operation for substantial browser automation or repeatable workflows |
| `codex-cursor-extension-patch` | Codex UI fails to start in Cursor, renderer timeout, or secondary-sidebar view container; reapply the durable extension patch |
| `document-read-path` | reading PDF, DOCX, PPTX, XLSX, or HTML inputs for analysis |
| `humanize-text` | pre-deliverable prose humanization, source-grounded paraphrasing, AI-tell removal, and Xenophon/academic meaning-drift audit (`audit_prose.py`) |
| `lead-scraper` | Playwright lead scrapers, resume checkpoints, tqdm, or contact-data safeguards |
| `office-com-deliverable` | review-grade Word or PowerPoint authoring on Windows |
| `operator-progress-logs` | live logs for a capture, scrape, export, migration, or other job the user waits on |
| `orchestrator-knowledge` | cross-repo work, reviews, migrations, global-config changes, or repeatable workflows |
| `python-environment` | repo-local Python bootstraps, dependency installs, or uv environment repair |
| `repository-scaffold` | new trusted repositories under Documents/GitHub |
| `research-evidence-to-manuscript` | automatic and technical compatibility entrypoint for Xenophon; not single-article extraction |
| `stack-selection` | choosing known stacks or deciding whether a dependency pattern should be promoted |
| `xenophon` | preferred explicit-only entrypoint for substantial evidence review, synthesis, or manuscript evidence chains |

Canonical knowledge remains in `C:\Users\ppyxe\Documents\GitHub\auto_learning_agent\knowledge\INDEX.md` and `knowledge\catalog.jsonl`.

---

### Orchestrator knowledge control plane

**Triggered by:** Non-trivial tasks, cross-repo work, reviews, migrations, repeatable workflows, global instruction changes, or explicit requests for the master/orchestrator agent.

**Preconditions:**

- Orchestrator repository: `C:\Users\ppyxe\Documents\GitHub\auto_learning_agent`.
- Use local clones under `C:\Users\ppyxe\Documents\GitHub` as the first source of truth unless a task explicitly needs remote GitHub metadata.
- Dirty repositories may be registered and reported, but their current working-tree state must not be promoted as reusable knowledge.

**Steps:**

1. Read active global and repository instructions.
2. Run or inspect `scripts\discover_repositories.py` output when repository scope is unclear.
3. Query `knowledge\catalog.jsonl` with the task's stack/risk/repository terms.
4. Open only the shortlisted full records under `knowledge\pending`, `knowledge\workflows`, or related knowledge folders.
5. Apply compatibility gates before reuse.
6. Verify through the target repository's `AGENTS.md -> ## Verification`.
7. Add new reusable lessons as candidates rather than canonical rules.

**Verification:**

```powershell
cd C:\Users\ppyxe\Documents\GitHub\auto_learning_agent
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe scripts\validate_codex_config.py
.\.venv\Scripts\python.exe scripts\discover_repositories.py
.\.venv\Scripts\python.exe scripts\harvest_repositories.py
```

**Iteration notes:**

- 2026-07-05: Added global orchestrator workflow for governed retrieval, dirty-repo gating, and evidence-based promotion.
