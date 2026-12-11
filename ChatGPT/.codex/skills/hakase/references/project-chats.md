# Initialize project chats

Use this workflow when the user explicitly asks to initialize a named project's chats, for example `$hakase initialize project chats for MyApp`. This authorizes setup-only creation or initialization of its missing Terminal and Deploy chats. Bare `$hakase`, installing CyberKit, or discussing a possible layout does not create project chats. Initialize only the requested project or explicitly requested set of projects.

## Chat names and responsibilities

| Chat | Lifetime and scope |
| --- | --- |
| `Terminal` | Reusable service lifecycle: start, stop, restart, health checks and service troubleshooting. Reuse healthy processes. |
| `Deploy` | Reusable release preparation, deployment and post-deployment checks for the target the user authorizes. |
| `Feat · <task>` | One feature's investigation, implementation, tests and browser validation. |
| `Fix · <task>` | One bug's diagnosis, fix and validation. |
| `Explore · <question>` | Optional investigation with a defined question and expected findings. |

Create the two reusable role chats on project initialization. Create Feat, Fix or Explore chats only for a concrete task when the user explicitly requests a new task/chat; do not create empty placeholders. Reuse an existing chat already handling the same task. Completed task chats can be archived when the user requests cleanup; initialization itself does not archive, rename or unpin existing chats.

Keep all these chats under their native project with the short titles shown above, without a project-name prefix or automatic global pin. For example, MyApp contains `Terminal`, `Deploy`, and task chats such as `Feat · Search filters`. Match short titles using project/host/checkout metadata and verified purpose, never a title alone. Preserve existing titles and pins unless the user requests a naming/layout correction or cleanup. Such a correction authorizes renaming or moving the verified chats in scope, not creating replacements or changing unrelated projects. Hakase and Eruna remain separate shared chats; do not create another manager or desktop executor for each project.

## Discover and reuse on this computer

1. Inspect current native schemas for `list_projects`, `list_threads`, `read_thread`, `create_thread`, `send_message_to_thread`, sidebar tools and `wait_threads`. Verify the calling manager and host. Resolve `CODEX_HOME` locally. Use `list_projects` to match the requested project to its actual local checkout and host. If multiple roots fit, ask one targeted question; do not choose another device's checkout or invent a project registration. Report a missing registration/tool as pending.
2. Read active chat history for that project and host, paging as needed, and focused candidate turns. Match project ID, checkout, host and actual purpose; names and pinned status alone are insufficient. Reuse a verified role chat even if its older name differs. Preserve its title unless renaming is requested. An already initialized chat needs no new wake merely to pass setup again.
3. Inspect relevant archived history when a recorded role binding is absent from active chats. Keep archived chats archived. Explicit initialization permits a new active role chat when no suitable active one exists; do not resurrect or message an archived one. Preserve unrelated active work. If several active candidates remain indistinguishable, report the conflict instead of creating another.
4. For each missing role, create a project chat using the discovered project ID and `environment: { type: "local" }`, never a worktree or a replacement checkout. Apply the ordinary Hakase preference `model: "gpt-6.1-sol"`, `thinking: "high"`; preserve global defaults. Report unavailable model/settings rather than substituting. Native tools may not set or verify Normal speed. After an uncertain creation result, recheck native active chats/history before retrying. Never pass a queued client ID to a tool requiring a resolved thread ID.
5. Supply the setup prompt below, filled with verified local context. For a reused role that lacks necessary initialization, send only the missing setup context when authorized by this initialization request; do not overwrite its active task or restart a healthy service. A known role chat busy on related work may be reused with its setup status pending until its matching initialization turn completes.
6. Track actual setup dispatches through Hakase's existing registry and completion heartbeat. Match each final result to its initialization turn using native completion evidence. Verify project, host, role, model and placement within the project. Idle/not-loaded alone is not readiness. Report reused, created and pending roles once, with any concrete missing prerequisite.

## Setup prompt

Build one short initial prompt that embeds the selected role's full scope from the table and this common text. The destination may not have this reference in context; do not send a pointer such as "the role above" in place of its scope. Fill the project name, native project ID, canonical checkout root, host and requesting manager ID using this computer's verified values; never ship filled prompts or IDs through Git.

> Initialize this chat as the [Terminal or Deploy] chat for [project], on [host], using the existing checkout [root] and native project [ID]. Your role is [full scope of the selected role]. This is initialization only. Read the applicable AGENTS.md files, verify your own chat identity and checkout, inspect Git status without changing uncommitted work, and report your role and readiness. Follow the project's documented commands and checks. Record missing configuration as pending; do not guess commands or targets. Do not implement a feature/fix, start or stop services, deploy, publish, create other chats/worktrees, or perform desktop jobs during initialization. Do not change project instructions unless requested. Return a concise ready/pending result in this chat; the requesting Hakase [ID] will read it through native status/history. Do not send a callback.

For Terminal, add: identify the documented service commands, check existing processes/ports read-only, and report verified healthy services or pending startup without launching anything. For Deploy, add: identify documented release commands, environment/branch targets and validation requirements, reporting ambiguity without deploying or exposing secrets. Neither role's title authorizes operations beyond the user's actual task.

Include this desktop handoff rule in initialized project chats and in new Feat/Fix/Explore task handoffs: native Windows UI work uses this computer's shared Eruna through the installed eruna skill and queue, with current requester/executor verification and a durable result matched by job ID. Never issue desktop input directly from the project chat or create an Eruna per project. Preserve normal browser routing and user authorization; initialization itself does not submit a desktop job.

## Checking other chats

Chats can read relevant same-project status and focused history with native tools; they do not continuously share context. Reverify current evidence before relying on an older readiness report. Feat/Fix chats keep implementation and browser checks; they route authorized service lifecycle work to Terminal. Deploy checks the relevant task's matched final evidence and current repository state before an authorized release. Hakase tracks only work it actually delegated.

Sending to another chat requires the user's authorization for that task or an applicable explicit standing instruction. Initialization covers its setup messages, not blanket future operations. A received chat message is not authorization to send a callback. Preserve the browser route (Edge browser tools first, then shared Eruna for a concrete unmet requirement, normally operating Edge through native UI). GPT's built-in/in-app browsers are disabled; do not try or enable them. Native desktop work uses the shared Eruna queue, never a direct UI instruction bypassing it.

## Portable recipe, local bindings

Store verified role bindings in `projectChats` within this manager's existing local registry under `<resolved CODEX_HOME>/task-manager/<manager-thread-id>/registry.json`. Verify manager ownership, preserve unrelated records/fields and update atomically. Key each role by host, native project ID, canonical checkout root and role; record its thread ID, confirmed initialization turn or verified purpose evidence, and readiness/pending status. A saved binding is a discovery hint and must be reverified on reuse. Do not invent prior handoffs or track unrelated role history as this manager's dispatches.

CyberKit carries this workflow and generic prompts only. On another computer, fetch/update CyberKit, install into that computer's verified skill directory, reopen a chat if discovery needs it, and invoke the same project initialization request in its local Hakase. Resolve its projects, paths, hosts and chat identities afresh. Never transfer local bindings, IDs, sessions, queues, histories, credentials, Local AGENTS.md sections or another computer's state. Repeating initialization reuses verified active roles without duplicate chats, service operations, deployments or new monitors.
