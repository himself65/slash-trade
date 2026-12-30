---
type: Command Reference
title: /trade setup
description: Scaffold a personal knowledge OKF bundle (substack, X, writedowns) in a user-chosen directory, and record the user's own news source.
tags: [command, setup, knowledge-base, scaffolding, news-source]
generated: { by: "claude-code/claude-opus-5-6", at: "2026-12-29T22:20:00Z" }
---

# /trade setup

Scaffold a personal knowledge directory so the user can drop their own trading-related documents — substack posts, X / twitter threads, personal writedowns, screenshots, PDFs — that the `trade` skill loads alongside the curated pitfalls library and case studies.

External content (substack, X) is parsed into structured **YAML** at ingestion time via `/trade import`. User-authored writedowns stay as **markdown**.

`/trade setup news` runs step 7 alone, to add or change the news source without touching the knowledge directory.

## Workflow

### 1. Settle the target directory

If the user already named a path, in the command or earlier in the conversation, that is the target: show the resolved absolute path and continue. Otherwise ask with `AskUserQuestion`, or a plain question where that tool is missing; never pick a path for them. Default suggestion: `./knowledge` relative to the current working directory. If the resolved path sits inside a git repo, step 4a still asks how that repo should treat it.

Show the user the resolved absolute path before creating anything. If the path resolves to `/`, a system directory such as `/usr` or `/etc`, or a home directory root, refuse and ask for another. A path outside the cwd that the user typed is already confirmed.

If the target would sit inside a code repo, say so when you ask, or beside the resolved path when the user already gave one: the notes then live inside that repo, where step 4 would exclude them locally and leave them unversioned. A separate private notes repo, made discoverable in step 6, is the way to give them history.

Accept either:

- A path relative to cwd (e.g., `./knowledge`, `notes/trade-kb`)
- An absolute path (e.g., `/Users/me/trade-knowledge`)

### 2. Create the directory structure

```
<target>/
  index.md                      # OKF navigable index + usage guide (from template)
  README.md                     # One-line stub pointing to index.md (from template)
  substack/
    .gitkeep
    _template.yaml              # YAML schema for parsed substack posts
  twitter/                      # Covers X / twitter
    .gitkeep
    _template.yaml              # YAML schema for parsed X posts / threads
  writedowns/
    .gitkeep
    _template.md                # Markdown template — user authors directly
  plans/
    .gitkeep                    # One file per ticker, written by the `analysis` flow (see plans.md)
  corpora/
    .gitkeep                    # Durable home for crawled / scraped corpora
```

**No `raw/` inside the knowledge dir.** Source artifacts — the PDFs, screenshots and transcripts a digest is written from — are **evidence (L3)**, not judgement (L2). They land in a corpus directory, not beside the digest. This directory is auto-scanned every session and has to stay small enough to read; binaries in it are dead weight. If an existing knowledge dir still has `substack/raw/` or `twitter/raw/`, offer to move their contents to a corpus and drop the empty directories.

**On `corpora/`**: this is where anything *collected* lands — a crawled chat archive, a scraped post history, a downloaded filing set — so that it never goes to a temp directory that the OS purges on boot. Each corpus is its own subdirectory with a `MANIFEST.md`, an append-only `raw/`, a regenerable `derived/`, and the `scripts/` that produced it. See [`../data-collection.md`](../data-collection.md).

If the user expects large collections (tens of MB and up), **ask whether they want a separate repository instead** and point `$TRADE_CORPUS_DIR` at it — a bulk archive inside a notes repo makes the notes repo unusable. `corpora/` is the default, not a requirement.

**Idempotency rules:**

- If a file already exists, **do not overwrite**. Skip silently. Notes and templates from an older setup (OKF v0.1, with `timestamp` and the trade state in `status`) keep working; migrate them only when the user asks, per [`../OKF.md`](../OKF.md).
- If a directory already exists, ensure templates and `.gitkeep` files are present.
- After running, list which files were created vs skipped.

### 3. Write the templates

Read each template file from `references/commands/templates/` of this skill and write it to the corresponding location in the user's knowledge tree:

| Source (in skill) | Destination (in user's knowledge dir) |
|---|---|
| `references/commands/templates/knowledge-index.md` | `index.md` |
| `references/commands/templates/knowledge-README.md` | `README.md` |
| `references/commands/templates/substack-template.yaml` | `substack/_template.yaml` |
| `references/commands/templates/twitter-template.yaml` | `twitter/_template.yaml` |
| `references/commands/templates/writedown-template.md` | `writedowns/_template.md` |

### 4. Settle how git treats the knowledge dir

The knowledge dir is **private (L2) and meant to be version-tracked**. It belongs in a private repo the user commits to, usually a separate notes repo found via `knowledge_path` (see `SKILL.md` → Knowledge Architecture). That is also why [`import.md`](import.md) never commits: staging is the user's job. So setup writes **no blanket ignore rule** and **never touches the global gitignore**, because a global pattern cannot tell a notes repo from a code repo. The one thing to prevent is notes being committed to a repo that is *not* meant to hold them. Decide that from the repo that contains the **target**, never from the cwd's repo.

**4a. Classify the host repo.** Find it with `git -C <target> rev-parse --show-toplevel`, then:

| Host repo | Action |
|---|---|
| **None**: the target is in no git repo | Write nothing. Tell the user the notes are unversioned, and that `git init` plus a **private** remote gives them history and a backup. That is their call, not setup's. |
| **Meant to hold the notes**: a private notes repo | Write nothing, then confirm no rule hides the dir (4c). |
| **Not meant to hold them**: a code repo, a work repo, a public repo, a clone of this plugin | Exclude the target in that clone only (4b). |

When there is a host repo, **ask** which of the last two it is. Never infer it silently. Show the repo root and its `origin` remote so the user can answer. Recommend *meant to hold the notes* when the target is the repo root itself, and *not meant* when the repo is plainly code (a package manifest at its root, or this plugin's own repo). If the user picks *meant to hold the notes* and the remote is public (for a GitHub remote, `gh repo view <owner>/<repo> --json visibility`), say so plainly: L2 is private by definition, and a single `paid` or `closed-community` corpus under `corpora/` makes the whole repo private ([`../data-collection.md`](../data-collection.md)). Never change a repo's visibility yourself.

**4b. Not meant to hold them → that clone's `.git/info/exclude`.** This is git's per-clone ignore file. It is never committed, so it adds nothing to the diff of a repo that may not be the user's, and linked worktrees share it. Resolve it with `git -C <target> rev-parse --path-format=absolute --git-path info/exclude` (without `--path-format=absolute` the result is relative to `<target>`). Create the file and its `info/` directory if missing, then append an entry **anchored** at the repo root, so it matches this directory and no other `knowledge/` in the repo:

```
# Personal trade knowledge (/trade setup): this clone only, never committed.
/<target-relative-to-repo-root>/
```

- **Skip the write** if `git -C <target> check-ignore -q --no-index -- index.md` already succeeds. A clone of this plugin, for instance, ignores `knowledge/` in its own `.gitignore`. Report the rule that covers it (`check-ignore -v`).
- **If `git -C <repo-root> ls-files -- <target-relative-to-repo-root>` lists anything**, notes are already committed there, and an ignore rule does not untrack files. Say so and show `git rm -r --cached -- <path>`, which keeps the files on disk. If those commits were pushed, the notes stay in the remote's history until that history is rewritten. Both steps are the user's decision, so run neither.
- Tell the user the notes are now unversioned, and that a separate private repo plus step 6 is how to give them history.

**4c. Meant to hold them → confirm nothing hides the dir.** A stray ignore rule fails silently here. Files git already tracks keep showing their edits, but a **new** note never appears in `git status` and `git add -A` skips it, so the repo looks healthy while new notes never reach a commit. Test the rules directly against files setup just scaffolded:

```
git -C <target> check-ignore -v --no-index -- index.md writedowns/_template.md corpora/.gitkeep
```

Keep `--no-index`: without it, `check-ignore` skips tracked files. No output means nothing hides the dir. Otherwise each line names the rule as `<file>:<line>:<pattern>`. The user wrote that rule: report it and leave the fix to them.

Report what was written, what was already correct, and what was left to the user.

### 5. Tell the user how to add content

After scaffolding, explain the two ingestion paths:

**External content (substack, X, research) — import:**

1. Run `/trade import <file_path | url>` on the PDF / screenshot / `.txt` wherever it already is, or on a link.
2. The import writes structured YAML (or a writedown digest for research) into the knowledge dir and keeps a copy of the source file in a corpus under `corpora/` (or `$TRADE_CORPUS_DIR`).
3. The original is left in place; delete it yourself once you no longer need it.

**User-authored writedowns — direct markdown:**

1. Copy `writedowns/_template.md` → `writedowns/YYYY-MM-DD-<topic>.md`
2. Edit directly. No parsing needed.

### 6. If the knowledge dir is outside the current repo, record its path

`analysis` discovers the knowledge dir by, in order: `$TRADE_KNOWLEDGE_DIR` → a `knowledge_path:` line in the nearest `AGENTS.md` / `CLAUDE.md` → `./knowledge/`. The default `./knowledge/` only works when you run from the repo that holds it.

So **if the user chose a path outside the current working directory** (e.g. a separate private notes repo like `~/code/notes/knowledge`), tell them to make it discoverable from anywhere by **either**:

- adding `knowledge_path: <absolute-or-~-path>` to their global agent instructions — `~/.claude/CLAUDE.md` under Claude Code, `~/.codex/AGENTS.md` under Codex — or a project `AGENTS.md` / `CLAUDE.md`, **or**
- exporting `TRADE_KNOWLEDGE_DIR=<path>` in their shell profile.

Offer to write the line into the current host's global file for them (`~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md`; append-only, deduped). If the chosen path is the default `./knowledge/` inside the current repo, skip this step.

### 7. Record the user's news source

The minute-level news check ([`../spx-0dte-framework.md`](../spx-0dte-framework.md) §5) and the news chart need headlines with a clock time. The skill ships none, so the source is the user's own.

1. **Look for an existing `news_source:` line** in the project `AGENTS.md` / `CLAUDE.md`, then `~/.codex/AGENTS.md` / `~/.claude/CLAUDE.md`. If there is one, show it and ask whether to keep or change it.
2. **Ask which source they use**, unless they already named it: a URL, a file path, or the name of a feed, terminal or connected tool. Say what makes one usable: headlines stamped to the minute or better, that the user has access to. More than one is fine, separated by commas, best first. Do not suggest or pick a provider. Skipping is a normal answer: write nothing, and say that `/trade setup news` adds it later.
3. **Show the line and the file, then write it** once the user agrees. Naming the source in the request and asking to save it counts as agreement. The default is the current host's global file, so it works from any directory: `~/.claude/CLAUDE.md` under Claude Code, `~/.codex/AGENTS.md` under Codex. Use a project file only if the user asks, and warn them first if that file is committed to a shared or public repo.
   ```
   news_source: <URL, file path or name>
   ```
   Keep one such line per file: append it if there is none, and replace only that line if there is one.
4. **Never store a secret.** If the URL carries a key, token or password, save it without that part and tell the user to keep the secret in an environment variable or in the tool's own sign-in.
5. **Try the source once** if a tool in the session can open it, and report whether the headlines carry times. If it needs a sign-in or cannot be opened, say so and keep the line: the user can then paste headlines or export them to a file.

## Constraints

- **The target path comes from the user**, in the request or in answer to the question. Never assume one.
- **Never write outside the user-confirmed directory**, except the host clone's `.git/info/exclude` (4b) and the `knowledge_path:` and `news_source:` lines the user agreed to add to an agent instructions file (steps 6 and 7).
- **Never overwrite existing files.** Skip and report. The `info/exclude` write is append-only and deduped. The one line setup may replace is an existing `news_source:` line the user asked to change.
- **Never write the global gitignore, and never modify `git config`.** A global pattern hides the knowledge dir in the one repo meant to track it.
- **Never commit, untrack files, or change a repo's visibility.** Report what needs doing and leave it to the user.

Parsing rules (file types, field extraction, slug naming, idempotency) live in [`import.md`](import.md) — this command only handles scaffolding.
