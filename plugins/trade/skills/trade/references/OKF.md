---
type: Specification
title: Open Knowledge Format (OKF) Conformance & Mapping
description: How this trade knowledge base maps to the Open Knowledge Format v0.3 — type vocabulary, frontmatter schema, and bundle conventions.
tags: [okf, conformance, schema, meta]
generated: { by: "claude-code/claude-opus-5-6", at: "2026-12-27T06:00:28Z" }
---

# Open Knowledge Format (OKF) Conformance

This knowledge base conforms to **[Open Knowledge Format (OKF) v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)** — an open, vendor-neutral standard for portable, agent- and human-readable knowledge. An OKF bundle is a directory of markdown "concept" files, each carrying YAML frontmatter, cross-linked into a graph via relative markdown links, and navigated through reserved `index.md` files. No SDK, runtime, or proprietary account is required to produce or consume it.

Background: [How the Open Knowledge Format can improve data sharing](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing/) (Google Cloud).

## What is the bundle?

The `references/` tree is the curated, shared OKF bundle that ships with this skill. The user-private knowledge directory scaffolded by [`/trade setup`](commands/setup.md) (default `./knowledge/`) is a second OKF bundle built on the same conventions. Both are plain markdown + YAML — version-controllable, renderable on GitHub, and parseable by any agent.

## Why OKF fits this repo

The skill follows the OKF design pattern:

- **Concept = file.** Each pitfall, case study, and framework is one markdown file; its path is its identity (URI).
- **Cross-linked graph.** Pitfalls ↔ case studies ↔ frameworks reference each other with relative markdown links.
- **Progressive disclosure.** `SKILL.md` → directory `index.md` → individual concepts, loaded lazily only when relevant. This *is* OKF's `index.md` navigation model.

OKF v0.3 formalizes this with the OKF-standard frontmatter fields, the reserved `index.md` / `log.md` filenames, and this conformance contract.

## Frontmatter schema

Every concept file carries a YAML frontmatter block. OKF v0.3 requires only `type`; this repo also always sets `title`, `description`, `tags` and `generated`, plus domain-specific **extension fields**.

| Field | OKF role | Set here | Notes |
|---|---|---|---|
| `type` | **required** | always | Concept type — see the vocabulary below |
| `title` | optional | always | Human-readable title |
| `description` | optional | always | One-line relevance summary; this is what an agent reads to decide whether to load the file |
| *(extension fields)* | producer-defined | varies | `severity`, `appliesTo` on pitfalls; `ticker`, `event`, `date`, `x-trade-status`, `result`, `structures` on case studies |
| `tags` | optional | always | YAML array, e.g. `[earnings, iv-crush]` |
| `generated` | optional | always | `{ by, at }`: who wrote the current content, and the last change in **meaning** (UTC). Format or link fixes do not change it |
| `sources` | optional | when known | What the concept derives from: `resource` (required), `id`, `title`, `author`. Cite a claim with a footnote whose label is the `id` |
| `verified` | optional | when it happened | `{ by, at }` events. One older than `generated.at` no longer counts |
| `status` | optional | rarely | **Document** lifecycle only: `draft`, `stable` (the default, so omit it) or `deprecated` |
| `stale_after` | optional | rarely | Only for a known review date; never guess one |
| `resource` | optional | rarely | URI of the asset the concept describes. Omitted for abstract rules |

**Field order** is: `type`, `title`, `description`, then extension fields, then `tags`, `generated`, and the other optional OKF fields.

**`status` is not the trade's state.** OKF treats any `status` outside its three values as not current, so `status: closed` would hide a case study from a consumer that filters. Whether the trade is open, closed or being watched goes in `x-trade-status`. New extension keys take the `x-trade-` prefix, which OKF guarantees never to claim. The older keys without it are valid and stay, because users' own notes carry them.

**Actors in `generated.by`:** `<tool>/<model>` for an agent (`claude-code/claude-opus-5-6`), `human:<id>` for a person. `project:slash-trade` marks content whose individual author was not recorded. Never infer a `human:` id from a login or git config.

**Reading older notes.** A user's directory may still hold v0.1 notes with `timestamp` and with the trade state in `status`. Read `timestamp` as `generated.at` and that `status` as `x-trade-status`. Rewrite those files only when the user asks.

## Type vocabulary

| `type` | Concept | Location |
|---|---|---|
| `Trading Pitfall` | analytical-bias rule | `pitfalls/NN-*.md` |
| `Trade Case Study` | worked example of one setup: the read, the structures examined, how they turned out on public prices | `ticker/*.md` |
| `Framework` | always-relevant decision framework | `strategies.md`, `gamma-framework.md`, `spx-0dte-framework.md`, `price-action-framework.md`, `ict-framework.md`, `overnight-futures-framework.md`, `parent-order-flow-framework.md`, `macro-framework.md` |
| `Command Reference` | subcommand workflow | `commands/*.md` |
| `Data Source` | provider access contract — availability gate, auth, endpoint map, field traps | `unusual-whales.md`, `data-access.md` |
| `Convention` | working protocol the agent must follow — collection, storage, provenance, output format | `data-collection.md`, `strategy-card.md` |
| `Specification` | this document | `OKF.md` |
| `Trade Plan` | a saved trigger, its invalidation and its lapse date; one file per ticker | `<knowledge>/plans/*.md` |
| `Writedown` | user-authored note | `<knowledge>/writedowns/*.md` |

The user-private substack / X artifacts are `.yaml` files. OKF v0.3 counts only `.md` files as concepts, so these are **assets** of the user's bundle; the `trade` skill still finds them by filename. To turn one into a concept, map `title` → `title`, `tags` → `tags` (as a list), `url` → `sources[].resource`, `author` or `handle` → `sources[].title`, `date` → `sources[].last_modified`, and `ingested_at` → `generated.at`. See [`commands/templates/substack-template.yaml`](commands/templates/substack-template.yaml).

## Bundle conventions

- **Identity = path.** A file's path is its concept URI. Links between concepts are relative markdown links (e.g. `../ticker/snow-2026-05.md`), forming the knowledge graph.
- **`index.md` is the canonical navigable index** (OKF reserved name, not a concept). Only the bundle-root [`index.md`](index.md) has frontmatter, and it describes the bundle: `okf_version`, `title`, `description`, `license`. An `index.md` in a subdirectory has none. To preserve GitHub's directory-level rendering without duplicating content, each directory also keeps a one-line `README.md` stub that points to its `index.md`.
- **`log.md`** (OKF reserved name, not a concept) records the knowledge base's chronological evolution, newest date first, under `## YYYY-MM-DD` headings. It has no frontmatter — see [`log.md`](log.md).
- **Files without a `type` are not concepts.** The `README.md` stubs and `commands/templates/knowledge-index.md` are in this group. Files that do not end in `.md`, such as `strategy-card.html`, are assets.
- **Retiring a concept.** Keep the file, set `status: deprecated`, and point `superseded_by` at the replacement with a path from the bundle root (`/pitfalls/NN-slug.md`). Do the same at the old path when you move a file.
- **Bundle entry point** is [`index.md`](index.md) at the `references/` root, which links out to every sub-area.
- **Portable.** The bundle ships as a git repo / tarball; nothing here depends on a specific cloud, model provider, or agent framework.

## Conformance checklist (new concept)

When adding a pitfall, case study, framework, or writedown:

- [ ] File has YAML frontmatter with at least `type`.
- [ ] `title`, `description`, `tags` (array), and `generated` (`by` and `at`, both quoted) are set.
- [ ] No trade state in `status`; it goes in `x-trade-status`.
- [ ] No `verified` entry unless a person confirmed the text and gave their id.
- [ ] Extension fields for the type are filled (see `_template.md` in the directory).
- [ ] Cross-links to related concepts use relative markdown links.
- [ ] A row is added to the directory's `index.md`.
- [ ] A dated entry is added to [`log.md`](log.md).

## OKF spec & tooling

- **Spec, reference bundles, and tooling:** https://github.com/open-knowledge-format/open-knowledge-format
- **Validator:** `skills/okf-generate/scripts/validate.py <bundle-root>` in that repository. Expected here: no errors; `W120` for the `README.md` stubs and `knowledge-index.md`, and `W101` for the date placeholder in each template.
- **Announcement:** https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing/
- **Lineage** OKF cites: Karpathy's LLM-wiki gist, Obsidian vaults, and the `AGENTS.md` / `CLAUDE.md` convention.
