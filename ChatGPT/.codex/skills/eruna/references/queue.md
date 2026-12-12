# Queue commands and handoff

Run with the verified Python interpreter and the installed `scripts/computer_queue.py` path. Examples use `python <script>` as shorthand. Commands emit JSON; errors exit 1. Python's standard-library SQLite serializes mutations across processes. FIFO order is the committed sequence number, not caller timestamps. There is no daemon or MCP client in the helper.

## Bind and submit

`init --executor <verified-thread-id> --host <verified-host>` creates or reuses a binding. New unbound initialization transactionally rejects queued/running/interrupted or unknown job states and preserves terminal history. Identical same-binding reuse remains allowed without changing any job or ownership. It refuses rebinding; do not reset a queue to fix discovery. `status` reports the binding, active ownership and job counts. `get --id <id>` reads the full request/result; it never exposes ownership tokens.

### Setup binding decisions

One pinned projectless executor and the existing shared queue serve every project/task on this computer. Bare `$eruna` and full setup authorize routine safe creation/rebinding unless explicitly restricted. An unresolved binding is not automatically a missing executor, and a stale binding alone does not require another permission question. Verify the state before acting:

- **Active binding:** verify the exact local host/thread and focused history for the shared desktop purpose; reuse it. A title, foreground chat or old result is insufficient.
- **Archived binding:** verify the exact ID through native archived history on this host and leave it archived. With no queued/running/interrupted work, select a verified active shared replacement, or create one if complete active discovery found none. Run `replace-archived --previous-executor <archived-thread-id> --executor <replacement-thread-id> --host <verified-host>`. It compares the binding, preserves terminal history and accepts an identical replacement retry. The CLI cannot verify archive status; native verification is mandatory.
- **Confirmed missing binding:** meet every prerequisite below and use `replace-missing`. Prefer a verified active shared replacement; create one only after discovery proves none exists. Terminal blocked/failed/completed/cancelled jobs may remain and are preserved.
- **Unbound queue:** discover/reuse a suitable active shared executor, or create one if none exists, then `init`. No creation/rebinding while any queued/running/interrupted work needs resolution. Never clear jobs to manufacture an idle queue.
- **Unavailable or ambiguous identity:** incomplete discovery, an inaccessible host/account, an unsupported metadata schema, unreadable metadata, a tool error or competing candidates leave setup pending. These are not proof of absence. Preserve state and identify the concrete prerequisite; do not create a duplicate, invent SQL, unarchive old chats or take over ownership.

Before creation or replacement, inspect `status` and complete local discovery. Recheck after any uncertain chat-creation result. Replacement readiness includes native active/local identity, projectless shared purpose, the initial setup-only turn and the selected model/reasoning. The setup chat performs the binding switch; the new executor must not try `init` over the stale binding. Verify binding and pin afterward. No setup decision submits or wakes a UI job. Ordinary desktop requests do not implicitly authorize binding repair.

### Confirmed missing executor recovery

1. Verify the requester, this host and resolved `CODEX_HOME`. Read the exact old binding and queue status. Establish that there is no queued, running or interrupted work; an idle chat or absence of a running owner alone is insufficient. Preserve terminal jobs and unrelated configuration.
2. Use native Codex tools to page through **all active and all archived local Codex chats**, without a project filter, in the current account/app context. Check the exact bound ID; use focused native history/identity lookup where available. A recent-only list, failed lookup, title search, partial pages or unavailable tools cannot establish absence. Verify existing candidate executors before deciding whether creation is necessary.
3. Independently verify absence in this app's **current authoritative local thread metadata on this computer**. Discover/verify its location and schema for the running build; do not choose a filename just because it is the newest or exists. Never use a copied database, another host's records, transcripts, credentials or a cached/exported list. If this source cannot be identified or read, stop this recovery path. Native discovery and metadata must agree; any old record means investigate or use the archived path instead.
4. Only when the queue is idle and absence is established, reuse a verified active shared executor or create one setup-only projectless Eruna. Verify its native host, identity, shared purpose, readiness and GPT-6.1 Terra/Medium preference. Recheck discovery and queue state before switching. An uncertain creation result needs reconciliation, never blind retry.
5. Run the supported helper, retaining one operation ID and the exact same evidence for retries:

```text
python <script> replace-missing --previous-executor <exact-old-thread-id> --executor <verified-ready-thread-id> --host local --metadata-db <verified-current-CODEX_HOME/state_n.sqlite> --operation-id <unique-local-recovery-id> --confirm-native-absence --native-evidence "<concise native discovery, host, readiness and setup-authorization evidence>"
```

This command's explicit metadata adapter supports builds whose verified current database is `<CODEX_HOME>/state_<number>.sqlite` with `threads(id, archived, archived_at)`. The native app's `local` host label means **this computer only**. These are checked assumptions, not a universal Codex API. An unsupported build/location/schema requires a reviewed adapter update; do not rename/copy databases or edit native records to satisfy the command. Use the existing `<CODEX_HOME>/eruna` or legacy `computer-task` queue; two queues are a conflict. No per-project or alternate live state is created.

`replace-missing` opens an existing queue without schema initialization. Within `BEGIN IMMEDIATE` it rejects queued/running/interrupted or unknown job states, checks the exact old host/thread binding, reads native metadata in read-only mode, requires the old ID to be absent and the replacement to exist exactly once and be unarchived, and compare-and-swaps the raw binding value. It atomically appends a concise recovery record in `config` under `missing-executor-recovery:<operation-id>`. All jobs, tokens, payloads, results, sequence numbers, schema and unrelated configuration remain intact. It never creates chats, sends messages, claims/releases jobs, modifies app metadata, changes hooks/trust or replays UI work.

Native discovery, authorization, shared purpose and readiness remain caller assertions: the helper cannot authenticate the caller or prove that a supplied metadata file is authoritative. `--confirm-native-absence` asserts the completed native checks; it is not permission to skip them. Keep `--native-evidence` to a short local summary (maximum 2000 characters), including the discovery scope and verification time; never paste raw histories, sessions or credentials. The stored record also retains old/new identities, metadata source, verification time and terminal status counts. Identical retries require that same operation ID/request, the current replacement binding, fresh metadata checks and an idle queue; they do not add another record. A changed request, unrelated binding or reused operation ID fails without mutation. A failed audit insert rolls back the binding switch. SQLite serializes queue writers, but cannot lock the native app's chat lifecycle; verify the native identity and pin again after switching and before any later dispatch.

### Submit an authorized job

Requests are UTF-8 JSON files stored outside Git:

```json
{
  "id": "unique-authorized-attempt-id",
  "requester": {"threadId": "verified-calling-thread", "hostId": "verified-local-host"},
  "objective": "Read the Calculator display",
  "target_app": "Windows Calculator",
  "context": "A read-only check; do not change the calculation.",
  "allowed_actions": ["Inspect the Calculator window and its current display"],
  "success_condition": "Return the observed display text with UI evidence, or a concrete blocker.",
  "authorization": "The user explicitly requested this read-only delegated check in this chat."
}
```

`submit --request <file>` is atomic and idempotent for identical IDs/payloads. `wake --id <id>` emits `should_send` and supported `send_message_to_thread` arguments with `threadId`, `hostId`, `prompt`, `model: "gpt-6.1-terra"` and `thinking: "medium"`. It never sends or promises delivery; the requesting chat applies the explicit Eruna preference through the native tool. Terminal/running jobs do not need another wake. Each new queued submission should send a wake, even if the executor appears busy, so arrivals near its final empty check are not lost. Concurrent wakes may queue multiple chat turns; they do not grant ownership.

Use `get` as the durable pull-result channel. `wait_threads` observes the chat; it does not observe/complete arbitrary local job IDs. No callback is sent automatically. If tools are unavailable, report the queued job and pasteable wake prompt. A stopped app/host needs a later explicit wake; no background availability is claimed.

## Execute and release

`claim --executor <bound-thread> --host <bound-host>` returns one of `claimed`, `busy`, `interrupted`, `empty`. A successful response includes the payload, ID and a random `token`. Identity arguments are a cooperative check, not authenticated caller identity. Keep the token out of handoffs and screenshots.

Result files:

```json
{
  "actual_actions": ["Inspected Calculator's current UI without changing its state"],
  "verified_outcome": "Observed display: 0",
  "evidence": ["Fresh UI accessibility observation or a local screenshot reference"],
  "blocker": ""
}
```

`finish --id <id> --token <token> --status completed --result <file>` stores the result and releases the desktop in the same transaction. Also supports `blocked` and `failed`. A blocked/failed result requires a nonempty blocker; completion requires evidence. Report uncertainty honestly. A blocked job releases only after all UI input has stopped; a resumed authorized attempt uses a new ID linked in context and starts from fresh UI state.

`cancel --id <queued-id> --note <reason>` cancels only a queued job. It cannot release a running job. Read/cancel only within the user's authorized coordination scope.

## Interruptions and recovery

1. `interrupt --id <active-id> --note <reason>` marks the owner interrupted and retains the exclusive slot. Use after a crash/uncertain UI activity, missing token or cancelled turn. Inspection by an authorized coordinator may mark it; it cannot release or execute anything. Never infer a crash just from `notLoaded` or an idle snapshot.
2. Inspect that exact executor's latest dispatched turn and any outstanding UI calls. Establish that the old turn and input have stopped. If you cannot prove this, leave the slot held and report it. Ask the user only when their intervention is actually needed to stop/confirm it.
3. Only after verified quiescence, `recover --id <id> --confirm-stopped --note <concrete-evidence>` closes it as `failed`, records recovery evidence and releases the slot. No time-based expiry, automatic requeue or UI replay occurs. Recovery needs explicit evidence, not merely elapsed time. It is an operational assertion that the CLI cannot independently verify.
4. Pull/report any partial outcome. A retry requires a newly authorized attempt based on observed current UI state, with a new ID referencing the interrupted one. Wake the queue to process remaining jobs.

## Local files and validation

Default state: `<CODEX_HOME>/eruna/queue.sqlite3`, otherwise `~/.codex/eruna/queue.sqlite3`. A pre-existing legacy queue is reused in place, preserving binding, ownership and history. If both old and new queue databases exist, stop for reconciliation. Runtime files must stay outside any Git checkout or skill directory. `--state-dir <absolute-private-directory>` is for isolated tests or an explicitly selected single shared location; all live requesters must use the same default location. Never create per-project live queues for the same desktop. Binding IDs and relative `local` host labels apply only to this machine; do not migrate them.

`python -m unittest discover -s <skill>/scripts -p "test_*.py"` runs isolated temporary-directory tests, including concurrent submissions/claims, dedupe, FIFO, ownership fencing, persistence, interruption recovery and missing-executor recovery. Recovery tests cover local metadata rejection, transactional outstanding-work checks, exact binding/operation matching, idempotency, audit rollback, legacy reuse and preservation of every job, sequence and schema entry. No real UI work is performed by those tests.
