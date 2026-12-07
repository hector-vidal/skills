# skills

Personal agent skills in the open [Agent Skills](https://agentskills.io) format. They work with Claude Code and with
any agent that reads `.agents/skills/`.

A skill is a folder with a `SKILL.md`: a procedure or a body of knowledge the agent loads only when a request matches
its `description`, so it costs nothing in the tasks that do not need it.

## Skills

The skills are grouped in plugins, so a Claude Code user can install only the groups they need.

| Plugin | Skill | What it does | Needs |
| --- | --- | --- | --- |
| `dev-workflow` | [`commit-message`](skills/commit-message/SKILL.md) | Proposes a Conventional Commits message for a finished change, without running git | |
| `dev-workflow` | [`write-agents-md`](skills/write-agents-md/SKILL.md) | Writes or reviews a repository's `AGENTS.md` and the `CLAUDE.md` that points to it | |
| `code-quality` | [`sustainable-code-review`](skills/sustainable-code-review/SKILL.md) | Reviews code for long-term maintainability and says when a design pattern helps | |
| `vault` | [`investigation-lifecycle`](skills/investigation-lifecycle/SKILL.md) | Opens, pauses, resumes, closes, reopens and transfers a research investigation kept as Markdown notes | |
| `vault` | [`convert-to-markdown`](skills/convert-to-markdown/SKILL.md) | Converts `.docx` and `.pdf` files to Markdown and checks the output for lost or garbled text | Pandoc, pymupdf4llm |
| `research` | [`blind-evaluation`](skills/blind-evaluation/SKILL.md) | Sets up a blind comparison scored by a person, with a frozen rubric, anonymous codes and a sealed key | Python 3 |
| `management` | [`itil-service-management`](skills/itil-service-management/SKILL.md) | Applies ITIL at the scale of a small provider: intake, priorities, service levels, problems, reports | |
| `management` | [`pmbok-tailoring`](skills/pmbok-tailoring/SKILL.md) | Tailors PMBOK to the size of a project and writes down what is left out | |
| `presentations` | [`claude-design-deck`](skills/claude-design-deck/SKILL.md) | Prepares a Claude Design package from a PowerPoint template and reviews the PPTX for fonts and editability | Python 3, PowerPoint |

Each skill's `SKILL.md` says when it triggers and what it does step by step. Changes per version are in
[CHANGELOG.md](CHANGELOG.md).

## Install

### skills CLI

With the [skills](https://github.com/vercel-labs/skills) CLI:

```sh
pnpm dlx skills add hector-vidal/skills --list                        # see what is available
pnpm dlx skills add hector-vidal/skills                               # choose interactively
pnpm dlx skills add hector-vidal/skills --skill claude-design-deck    # one skill
pnpm dlx skills add hector-vidal/skills --skill '*' -g                # all, for your user
```

Without `-g`, skills are installed in the current project.

### Claude Code plugin marketplace

```text
/plugin marketplace add hector-vidal/skills
/plugin install presentations@hector-vidal-skills
```

Replace `presentations` with any plugin from the table. The marketplace is named `hector-vidal-skills`.

### akmon

Add `hector-vidal/skills` as a skill source.

## Repository layout

```text
skills/<name>/SKILL.md            # one skill per folder; name equals the folder
skills/<name>/references/         # supporting documents, read only when SKILL.md says so
skills/<name>/scripts/            # helper scripts the skill runs
.claude-plugin/marketplace.json   # plugins: which skill folders each one groups
```

## Development

Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Branches, commands, checks and how to add
a skill are in [WORKFLOW.md](WORKFLOW.md).

## License

MIT. Skills based on books summarize their ideas in our own words and cite the source in their `metadata`.
