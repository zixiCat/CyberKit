# CyberKit

Set up my Codex instructions and workflows on a new Windows computer with one task.

## Hakase desktop pets

Copy your chosen pet's task from the table into Codex to install only that design. The full Windows setup below is optional.

| Pet and motion preview | Copy into Codex (pet only) |
| --- | --- |
| **[Hakase (Detailed)](pets/hakase-detailed/README.md)**<br><img src="pets/hakase-detailed/showcase.gif" alt="Hakase (Detailed) looking around clockwise, waving, hopping and waiting" width="144" height="156"> | `Install only Hakase (Detailed). Follow the pet-only instructions at https://github.com/zixiCat/CyberKit/blob/main/pets/hakase-detailed/README.md. Skip the full Windows setup and preserve existing settings and other pets.` |
| **[Hakase (Simple)](pets/hakase-simple/README.md)**<br><img src="pets/hakase-simple/showcase.gif" alt="Hakase (Simple) looking around clockwise, waving, hopping and waiting" width="144" height="156"> | `Install only Hakase (Simple). Follow the pet-only instructions at https://github.com/zixiCat/CyberKit/blob/main/pets/hakase-simple/README.md. Skip the full Windows setup and preserve existing settings and other pets.` |

The packages use `hakase-simple` and `hakase-detailed` folders. The full Windows setup installs both designs along with instructions and skills.

## Initialize a project's chats

After Windows setup, ask Hakase:

```text
Use $hakase to initialize project chats for MyApp.
```

Replace `MyApp` with the project's name on this computer. Hakase verifies its checkout and existing chats, reuses or initializes `Terminal` and `Deploy` inside that project, and reports readiness without starting services or deploying. Titles have no project-name prefix, and project chats are not automatically pinned globally. Each concrete task gets its own chat unless an active chat already handles that same task: `Explore · <question>` for read-only checking or explanations, `Fix · <task>` for requested fixes, and `Feat · <task>` for requested features. A new task request authorizes its needed chat without a separate creation question. Sharing a project or log source does not justify reusing an unrelated old task chat; no empty task chats are created during initialization.

The [project-chat workflow](ChatGPT/.codex/skills/hakase/references/project-chats.md) is portable. Update/install CyberKit on another computer and make the same request in that computer's Hakase; it discovers its own projects and chats. Chat IDs, local paths, bindings and histories stay on their original computer. Repeating the request reuses verified active chats. This optional project step is separate from bare manager setup and the full Windows installation.

## Windows setup

See the [full setup guide](setup/new-computer.md) and [private per-project instructions guide](setup/local-project-instructions.md). Each computer creates its own private files and project-folder mappings; CyberKit carries only the reusable recipe and generic template.

The reusable [Eruna skill](ChatGPT/.codex/skills/eruna/SKILL.md) lets project chats and Hakase (Task Manager) queue scoped desktop actions for one shared local executor. Invoke `$eruna` to initialize and pin Eruna, reusing an existing executor, or ask it to delegate a specific authorized UI action. Eruna uses GPT-6.1 Terra with Medium reasoning and keeps queue records and results on this computer. The [queue reference](ChatGPT/.codex/skills/eruna/references/queue.md) covers ownership, result retrieval and interruption recovery.

For browser control, use Microsoft Edge by default. GPT's built-in/in-app browsers are disabled; do not try or enable them. Keep Edge browser-tool work in the requesting project/task chat. If those tools cannot meet the requirement, use the shared Eruna queue, normally operating Edge through native UI, and include the concrete limitation; an explicit Eruna request selects it directly. Native desktop app work can use Eruna directly.

The [Hakase/Eruna reliability guard](ChatGPT/.codex/skills/eruna/references/reliability.md) adds concise coordination context and checks recognized desktop calls against this computer's existing Eruna queue ownership. Eruna's bare setup provisions local hooks using the current interpreter and skill paths; Codex review/trust is required before activation. The guard is tested without controlling the desktop and does not replace user authorization or all tool/runtime safeguards. Generated hooks, trust, bindings and histories stay local.

Sign in to Codex or ChatGPT desktop on the new computer. Select **GPT-6.3 Astra**, **High** reasoning and **Normal** speed in the chat that will become Hakase, then paste this task:

```text
Set up this Windows computer from https://github.com/zixiCat/CyberKit.

Fetch the latest main branch into a normal local checkout, reusing one if available and preserving uncommitted work. Review the repository instructions and setup scripts before running setup/install-config.ps1, passing the actual checkout root as RepositoryPath. Resolve this user's CODEX_HOME, Windows Documents folder and verified local skill directory; never reuse another computer's paths.

Install/update AGENTS.md, the custom skills, and both bundled Hakase desktop pets (Detailed and Simple). Preserve existing pet selection and unrelated pets; report the Settings > Pets > Refresh step when needed. Commit only shared instructions and Common hotwords to CyberKit. Keep the installed AGENTS.md's ### Local section only on this computer, preserve it during updates, and never copy it from another computer or upload it to GitHub. Preserve unrelated configuration and files. Never create worktrees or copy credentials/runtime state/sessions/local histories.

On every full setup or update, use the latest remote main's ChatGPT/.codex/keybindings.json as authoritative and replace the entire <resolved CODEX_HOME>/keybindings.json file with it, backing up the old file locally. Never merge keybindings: remove local-only entries and preserve every explicit null unbinding from the repository. Pet-only installs leave keybindings untouched.

Use GPT-6.3 Astra (gpt-6.3-astra) with High reasoning for Hakase and ordinary project chats, including follow-ups. Only the shared desktop executor uses GPT-6.1 Terra (gpt-6.1-terra) with Medium reasoning. Keep both at Normal speed (standard). Verify destination support and report unavailable settings.

Read the installed skills and perform their bare-setup workflows. Use $hakase to initialize and pin this chat as Hakase, the manager, with native Codex chat status and completion events. Provision one local three-minute Hakase completion monitor, paused when idle. Check the available ActivityWatch service and its daily task, and check reporting readiness.

Use $eruna to initialize this computer's one separate pinned, projectless Codex chat named Eruna, shared by every project/task for the computer-use skill. Reuse and pin its verified active local executor with GPT-6.1 Terra and Medium reasoning. Keep archived chats archived. Setup already authorizes routine safe creation/rebinding when the queue has no queued, running or interrupted jobs: replace a verified archived binding with replace-archived; recover a confirmed missing binding with replace-missing after complete native local active/archived discovery and verified current local metadata establish absence; use init when unbound. Reuse a verified active shared replacement before creating one. Follow the installed skill's verification prerequisites and supported helper commands; do not invent SQL or ask again just because a binding is stale. Unavailable/incomplete discovery or ambiguous identity is not proven absence: preserve state and report the exact prerequisite. Preserve every existing job and history record; terminal blocked/failed/completed/cancelled jobs do not prevent idle recovery. Verify executor readiness, identity, queue binding, pin and computer-use availability. Do not create duplicate or per-project executors, take over outstanding work, bypass hook trust, or submit/run a desktop job during setup.

Use this computer as the default daily ActivityWatch scheduler at 20:00 Asia/Singapore without asking which computer owns it. Reuse matching local schedules, preserve existing settings and manual pauses, and leave other computers' jobs unchanged. Missing account-wide schedule listing must not block local setup. Respect real account, plugin and installation prerequisites.

Do not reset existing setup, start reviews or publish Sites. If discovery needs a reload, complete available setup-helper steps first and report the exact remaining UI action. Finish with a brief verified ready/pending result.
```
