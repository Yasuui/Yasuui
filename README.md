<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img alt="Yonis Diriye, AI automation developer in Toronto. I turn messy, real-world workflows into agentic software that ships, with the evals and guardrails to prove it works." src="assets/hero-light.svg" width="100%">
</picture>

<p align="center">
  <a href="https://diriye.ca"><b>diriye.ca</b></a> ·
  <a href="https://www.linkedin.com/in/yonisdiriye">LinkedIn</a> ·
  <a href="https://x.com/yonisdoteth">X</a> ·
  <a href="https://standardbio.substack.com">Standard Bio</a> (newsletter on Canadian AI and fintech) ·
  <a href="https://cal.com/yonis-diriye">Book 20 minutes</a> ·
  <a href="mailto:yonis@diriye.ca">yonis@diriye.ca</a>
</p>

## Proof of work

Open source, tested, and built the way I'd build for a team.

<p>
  <a href="https://github.com/Yasuui/cadd-watch"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/card-cadd-watch-dark.svg">
    <img alt="CADD Watch: a live, daily, citable onchain record of CADD, the Canadian-dollar stablecoin" src="assets/card-cadd-watch-light.svg" width="49%">
  </picture></a>
  <a href="https://github.com/Yasuui/workflow-friction-mapper"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/card-friction-mapper-dark.svg">
    <img alt="Workflow Friction Mapper: describe a process, see where the time goes, leave with one reversible change" src="assets/card-friction-mapper-light.svg" width="49%">
  </picture></a>
  <a href="https://github.com/Yasuui/harness-grade"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/card-harness-grade-dark.svg">
    <img alt="harness-grade: what Claude Code, Codex and Antigravity really load from a repo, and whether it is still true" src="assets/card-harness-grade-light.svg" width="49%">
  </picture></a>
  <a href="https://github.com/Yasuui/hermes-community-skills"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/card-hermes-skills-dark.svg">
    <img alt="Hermes Community Skills: a provenance-aware registry for agent skills" src="assets/card-hermes-skills-light.svg" width="49%">
  </picture></a>
</p>

| Project | In one line | Try it |
| --- | --- | --- |
| [**CADD Watch**](https://github.com/Yasuui/cadd-watch) | A GitHub Action reads CADD's supply on 5 chains every day, checks each number against a second independent RPC, flags any day where only one answered, and commits an immutable snapshot that a Next.js site turns into citable pages. | [Dashboard](https://cadd-watch.vercel.app) · [latest.json](https://cadd-watch.vercel.app/data/latest.json) · [Colab](https://colab.research.google.com/github/Yasuui/cadd-watch/blob/main/notebooks/cadd_watch.ipynb) |
| [**Workflow Friction Mapper**](https://github.com/Yasuui/workflow-friction-mapper) | An agent that turns a plain-language process into steps, costs and a 30-day plan. Gemini via Vercel AI Gateway, with a reply checker and a rule-based fallback, both covered by an offline eval. | [Live tool](https://workflow-friction-mapper.vercel.app) |
| [**harness-grade**](https://github.com/Yasuui/harness-grade) | Shows whether Claude Code, Codex and Antigravity get the same instructions from a repo, and which lines are no longer true. In 25 of 119 well-known repos, at least one agent gets nothing, misses a file or loses the end of one. | `npx github:Yasuui/harness-grade owner/repo` |
| [**Hermes Community Skills**](https://github.com/Yasuui/hermes-community-skills) | A catalog of agent skills where nothing can call itself verified: the owner has to approve that exact version, and one changed byte breaks it. | [Source](https://github.com/Yasuui/hermes-community-skills) |

<p>
  <a href="https://cadd-watch.vercel.app"><img alt="CADD Watch last snapshot" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fcadd-watch.vercel.app%2Fdata%2Flatest.json&query=%24.date&label=cadd-watch%20last%20snapshot&color=2F5BEA&style=flat-square"></a>
  <a href="https://github.com/Yasuui/cadd-watch/actions/workflows/snapshot.yml"><img alt="CADD Watch daily snapshot" src="https://github.com/Yasuui/cadd-watch/actions/workflows/snapshot.yml/badge.svg"></a>
  <a href="https://github.com/Yasuui/workflow-friction-mapper/actions/workflows/ci.yml"><img alt="Workflow Friction Mapper CI" src="https://github.com/Yasuui/workflow-friction-mapper/actions/workflows/ci.yml/badge.svg"></a>
</p>

## Now

| Where | What I do there |
| --- | --- |
| **Barakah Rewards** · Forward Deployed Engineer | Halal loyalty platform for Muslim-owned GTA businesses, live on iOS and Android with 800+ members and 30+ partner businesses. I run vendor discovery and build the points system and business dashboard. |
| **Canada Revenue Agency** · AI automation developer | Internal automation and AI tooling, through the Federal Student Work Experience Program. |
| **CanadaClaw** | Done-for-you automation for independent GTA shops, run forward-deployed: find the slowest process, fix it, measure it. |
| **MiniPilot** *(private)* | A Swift menu-bar agent that uses my Mac the way I would. |
| **ystack** *(private, rebuilding)* | My agent skills, MCP servers and rules, kept only if I use them and they work in both Claude Code and Codex. |

## How I ship with agents

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ship-loop-dark.svg">
  <img alt="Plan, build, cross-review, guard, ship, meter" src="assets/ship-loop-light.svg" width="100%">
</picture>

<details>
<summary><b>The rules behind it</b></summary>

- **Cross-model review.** Codex reviews Claude's pull requests and Claude reviews Codex's. Nothing merges without passing CI and an independent review.
- **Hooks, not hope.** Agents can't push to `main`, force-push or write env files. The hooks block it and the rules are unit tested.
- **Code owns the money.** A model never sets a price or computes tax. Every model output is schema-validated before use, and customer text is untrusted input.
- **Tenant isolation in the database.** Row-level security on every table, tested with two tenants.
- **Every model call is metered.** Tokens, cost, latency and model id go to a ledger.
- **Plan, then build.** One plan per slice, small PRs, and a `NOW.md` that separates what's proven from what isn't.

</details>

## Stack

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg">
  <img alt="Build: Next.js, TypeScript, Swift, Python. Data: Supabase, Postgres RLS, Dune, JSON-RPC. Agents: Claude Code, Codex, AI SDK, MCP. Ship: Vercel, AI Gateway, GitHub Actions, Linear." src="assets/stack-light.svg" width="100%">
</picture>

## Lab

Experiments and build notes, kept apart from finished work: [the lab](lab/README.md). Retired projects get a post-mortem, like [why I retired my multi-agent crew](lab/notes/2026-10-25-retiring-my-agent-crew.md).

<sub>The art on this page is code: [`scripts/build_assets.py`](scripts/build_assets.py) builds every SVG in a light and dark theme, and the CADD sparkline comes from the real snapshots.</sub>
