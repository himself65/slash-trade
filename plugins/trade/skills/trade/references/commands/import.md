---
type: Command Reference
title: "/trade import <file_path>"
description: Ingest one external item — a raw artifact (PDF, image, text) or a shared link/article — into the user's PERSONAL knowledge bundle (YAML for a clean platform post; a writedown digest for research). Never the curated references/ library.
tags: [command, import, parsing, digest, knowledge-base]
generated: { by: "claude-code/claude-opus-5-6", at: "2026-12-27T06:00:28Z" }
---

# /trade import &lt;file_path | url&gt;

Ingest one external trading-knowledge item into the **user's personal knowledge directory** — two shapes:

- **A clean platform post** (a substack post, or an X / twitter post / thread), as a raw artifact *or* a link → parse per the matching template into **structured YAML** in `substack/` or `twitter/`.
- **Other external research** (a macro / brokerage report, a blog or WeChat article, a pasted thesis — anything you must *read and synthesize* rather than mechanically extract) → write a **writedown** markdown digest in `writedowns/`.

> **Destination — read first.** Output **always** lands in the user's personal knowledge dir (resolved the way `analysis` does: `$TRADE_KNOWLEDGE_DIR` → a `knowledge_path:` line in `AGENTS.md` / `CLAUDE.md` → `./knowledge/`). A third-party article digest is the *user's* collected research — it does **NOT** go in this repo's curated `references/` library, **even if the user says "our knowledge base."** `references/` is first-party content that ships to every installer; see the destination rule in `SKILL.md` → "Knowledge Architecture." If you genuinely can't tell which is meant, ask before writing.

> **Keep the source.** Every imported file or paste is copied into a **corpus directory (L3)** — resolved per [`../data-collection.md`](../data-collection.md) — not into the knowledge dir next to the digest; a digest whose source has vanished cannot be re-checked. The copy step is at the end of step 3. The original stays where the user put it.
>
> **Scope.** `/trade import` handles items the user names — files, screenshots, links — one output per item. Anything that requires *crawling* (a whole chat archive, an account's full post history, a bulk filing pull) is a **corpus**, not an import: it goes to the durable corpus directory with a manifest and a resumable fetcher, never to a temp path. See [`../data-collection.md`](../data-collection.md), then digest from the corpus into a writedown as usual.

## Workflow

### 1. Resolve the source

Each item is a **file path**, a **URL / shared link**, or **pasted text**. If the user names several, run the workflow once for each. Accept:

- Absolute paths; paths relative to cwd; paths relative to the knowledge dir (e.g., `substack/raw/foo.pdf`)
- A **URL** (substack / X / WeChat / blog / research link) — read it with the web reader (`finance-social-readers:opencli-reader`'s `web read`, or the host's own page reader: `WebFetch` in Claude Code, the web or browser tool in Codex). If the page is paywalled or unreadable, ask the user for a PDF / screenshot / paste instead.
- **Pasted text** in the message: treat the paste as the source, and any link beside it as `url:` / the source line.

For a file, verify it exists and is a supported type:

| Type | Extensions | Read with |
|---|---|---|
| PDF | `.pdf` | Claude Code: `Read` (use `pages` if >10 pages). Codex: extract the text with a shell tool such as `pdftotext`, and render pages that hold charts or have no text layer to images and view them |
| Image | `.png`, `.jpg`, `.jpeg`, `.webp` | Claude Code: `Read`. Codex: `view_image` |
| Text | `.txt`, `.md` | `Read`, or the shell |

If a file doesn't exist or the type isn't supported, stop and report — do not guess.

### 2. Locate the knowledge directory

An explicit `--knowledge-dir=<path>` flag wins (accept it as an optional inline flag). Otherwise resolve it the way `analysis` does — first hit wins:

1. `$TRADE_KNOWLEDGE_DIR`, if set.
2. A `knowledge_path:` line in the nearest agent instructions file (project-root `AGENTS.md` or `CLAUDE.md`, then `~/.codex/AGENTS.md` or `~/.claude/CLAUDE.md`) — this is how a knowledge dir kept in a different repo is found.
3. `./knowledge/` in the cwd.
4. The source path sits inside a `*/{substack,twitter}/raw/` subtree → walk up to that knowledge root.
5. Walk up from cwd looking for a directory containing `index.md` (or, without one, `README.md`) with `# Personal Trade Knowledge` as the heading.
6. None found → write no file. Read the item, give the parsed fields or the digest in the reply, and end by saying it is not saved: the user can name a directory now or run `/trade setup`, and the import then writes it there.

### 3. Detect content kind

Decide among three kinds: **substack post**, **X / twitter post / thread**, or **research digest** (other external research → a writedown).

**What the user asked for wins, over every signal below.** A request to digest, summarize or extract viewpoints is a research digest even when the link is a substack or X post.

**Strong signals (when the user did not ask for a digest):**

- Path contains `substack/raw/` or URL on `https://*.substack.com` → substack (YAML)
- Path contains `twitter/raw/` or URL on `https://(twitter|x).com` → twitter (YAML)

**Inference from content (if signals are absent):**

- Substack branding or a substack footer / Subscribe block visible in the artifact → substack (YAML). Long prose with a byline is not enough on its own.
- Short numbered posts, @handle visible, like/retweet counts, "Quote" / "Reply" UI → twitter (YAML)
- **Anything that isn't a clean substack/X post** — a macro or brokerage research report, a WeChat / blog article, a long thesis you must read and *synthesize* (distilling viewpoints, not extracting a post's fields) → **research digest → writedown** (markdown, not YAML). This is the default for "read this article and save its viewpoints."

**Not identifiably a substack or X post → research digest.** Write it, and say in the summary which kind you chose so the user can redirect; the source is kept, so it can be re-parsed as substack or twitter YAML. Ask only when the content is unreadable or it is unclear whether the user wants it saved at all.

For the **research-digest** kind, skip the YAML steps (4 & 6) and follow [§ Research-digest path](#research-digest-path-writedown) below.

**Then keep the source (all three kinds).** Copy the file, or save pasted text verbatim as `.md`, to `<corpus>/<source>-<subject>-<YYYY-MM>/raw/`, with a short `MANIFEST.md` beside `raw/` (Source, Collected, `access_class`). Record the copy's path in the output: `raw_artifact:` in YAML, the source line in a writedown. A link you read directly needs no copy; its URL is the provenance.

### 4. Read and parse

Read the file with the method from step 1. Then extract every field defined in the matching template:

- Substack → `<knowledge>/substack/_template.yaml`
- X / twitter → `<knowledge>/twitter/_template.yaml`

Field rules:

- **Required fields** (`author`/`handle`, `title`/`posts`, `date`, `tickers`, `body`/`posts`): fill from the source. If a required field truly isn't present, set `null` and note in your post-import summary which fields you couldn't extract.
- **Optional fields**: `null` if not in the source. Do not invent.
- **Tickers**: lowercase, comma-separated string, includes every ticker mentioned in the body.
- **Body / posts text**: verbatim from source. Drop nav, ads, paywall stubs, footer, UI chrome. Preserve paragraph breaks. Use YAML `|` block scalar for multi-line strings.
- **Media description**: if charts / screenshots are embedded, describe what they show in plain English. The model can't recall the image later from a YAML file.
- **Provenance**: fill `raw_artifact:` with the path of the source copy kept in the corpus (see *Keep the source* above; `null` for a link-only import, where `url:` is the provenance) and `ingested_at:` with today's date in `YYYY-MM-DD`.

### 5. Choose the output path

Derive a slug from author/handle + a short title or topic, kebab-case, lowercase, ASCII.

| Kind | Path | Example |
|---|---|---|
| substack | `<knowledge>/substack/<author-slug>-<title-slug>.yaml` | `substack/anonresearch-nvda-thesis.yaml` |
| twitter | `<knowledge>/twitter/<handle-slug>-<topic-slug>.yaml` | `twitter/unusual_whales-nvda-gex-pin.yaml` |
| research (digest) | `<knowledge>/writedowns/YYYY-MM-DD-<topic-slug>.md` | `writedowns/2026-06-14-example-macro-note.md` |

If a file at the target path already exists, do **not** overwrite. Append a numeric suffix (`-2`, `-3`, …), write the file, and name both files in the summary so the user can delete one.

### 6. Write the YAML

Write the parsed YAML. Validate it's valid YAML 1.2. Common gotchas:

- Multi-line strings: use `|` (preserves newlines) or `|-` (strips trailing newline). Don't use `>` for body text — it folds newlines.
- Strings with `:` or leading `-`: quote them.
- Empty lists / nulls: `[]` and `null`, not blank.

### 7. Summarize

Report to the user:

- The output file path
- Which fields were filled vs left `null`
- Any parsing concerns (multi-page PDF truncation, blurry image regions, ambiguous tickers)
- Suggested next step: review the YAML, fill `why_saved` / `my_take` / `related` if not done

Leave the original file where it was — the kept copy lives in the corpus, and deleting the original is the user's call.

## Research-digest path (writedown)

When step 3 classifies the item as **research** (not a clean substack/X post), don't force it into YAML — write a **writedown** that captures the *viewpoints*, not the layout.

1. **Read fully** (file or URL via the web reader). Distill the argument; don't translate verbatim.
2. **Output path**: `<knowledge>/writedowns/YYYY-MM-DD-<topic-slug>.md` (kebab-case, lowercase, ASCII). Never overwrite; add a suffix.
3. **Frontmatter**: fill every field in `<knowledge>/writedowns/_template.md`, using that file's own field names and allowed values. If it is missing, use the skill's [`templates/writedown-template.md`](templates/writedown-template.md). With the default template that is: `type: Writedown`, `title`, `description` (the one-line conclusion), `source: writedown`, `date`, `tickers` (lowercase, comma-separated — the names the thesis bears on, for the `analysis` scan to match), `tags`, `kind: research`, `x-trade-status: watching`, `generated` (`by`: your own `<tool>/<model>`, `at`: now in UTC), and one `sources` entry with `id`, `resource` (the URL, or the path of the corpus copy) and `title`. Never add `verified`: nobody has checked the digest yet. If the user's template has a more specific `kind` (for example `macro-digest`) or a `signposts` list, use it.
4. **Write the file in English** — knowledge-dir files are git content (see `SKILL.md` User Profile); the chat reply around the import mirrors the user's language. Existing writedowns in another language stay as they are — match their structure; don't translate them. Keep the source's own title, author name, and untranslatable domain terms as-is, glossed on first use.
5. **Structure**: source attribution + a **"data is the source's, not independently verified"** caveat → TL;DR (the one-sentence bet + summary) → the argument (faithful to the source) → **signposts** (how to verify it plays out) → **bear case / what would falsify it** (always include — the user builds both sides) → trading implications **clearly marked as your synthesis, not the source's claims** → related cross-links (to `references/` pitfalls/case-studies and other local knowledge).
   - **For a macro / brokerage research report, add a seven-stage scorecard** — mark ✓ / △ / ✗ against the stages in [`../macro-framework.md`](../macro-framework.md) (marginal driver · micro-to-macro · pricing · second derivative · price reaction · cross-asset · expression) and name the stage it skipped. Even top-tier houses rarely cover all seven, and **the missing stage is where the user's own edge goes** — most often 5 (price reaction) and 7 (expression and sizing). Where the report states a policy path, note the contemporaneous market-implied level so the gap is on record (pitfall [`28`](../pitfalls/28-macro-right-trade-wrong.md)).
6. **Index**: add a one-line entry (link, date, one-sentence conclusion) to the index file the user maintains by hand, under its existing research or macro digest section.
   - Default (a dir scaffolded by `/trade setup`): `<knowledge>/index.md`. If it has no digest section, add `## Research digests` at the end. The `README.md` there is a stub; leave it alone.
   - If `index.md` / `INDEX.md` says it is auto-generated, never edit it. Add the entry to `README.md` when that file already lists digests, and tell the user the command the file names for regenerating the index.
   - A dir with no index file: use `README.md`.
7. **Summarize** to the user: the output path, the core viewpoints captured, and that data points are the source's (unverified).

Do **not** commit — the personal knowledge repo is version-tracked on purpose; leave staging to the user.

## Constraints

- **One output per item.** If the user names several files or links in one message, run this workflow once for each and report them together. Do not walk a directory the user only pointed at, and do not crawl; that is a corpus (see Scope above).
- **Output to the personal knowledge dir ONLY — never the curated `references/`.** A third-party article/digest is the user's collected research, regardless of "our knowledge base" phrasing. See the destination callout at the top.
- **Never modify the source file.** Read-only.
- **Never overwrite an existing file.** Add a suffix and report it.
- **Never invent data.** `null` for missing YAML fields; for digests, attribute figures to the source and flag them not-independently-verified. Note unfilled required fields in the summary.
- **Default to research digest when the kind is unclear**, and state the choice. Never force unclear input into a substack / twitter YAML.
- **No knowledge dir → no file is written.** Deliver the digest or parsed fields in the reply and offer `/trade setup`. Never write to `references/` or a temp path instead.
