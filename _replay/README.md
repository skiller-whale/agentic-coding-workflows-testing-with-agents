# Replaying agent runs

In these exercises Claude Code runs for real: it reads files, edits them, and runs commands in the learner's environment.
Only the model's side is canned, so every learner gets the same run, and no real model is called.

## Replaying

```bash
python3 _replay/server.py              # at the recorded pace
python3 _replay/server.py --speed 3    # three times faster
```

Then start `claude` in the repo root (in another terminal) and paste one of the prompts from `recordings/*/prompt.txt`.
`.claude/settings.json` points Claude Code at the server with `ANTHROPIC_BASE_URL`; if the server isn't running, Claude Code can't reach a model at all.

- A prompt has to match a recording exactly (ignoring whitespace).
  Anything else, including a follow-up message after a run has finished, gets a canned "I don't know how to respond to that".
- `/clear` starts a new conversation, and the same prompt replays from the start.
- The server prints which recorded exchange it served for each request.

`--code-dir` is the repo root as Claude Code sees it (default: this repo).
Recordings use absolute paths, stored as `{{CODE_DIR}}`, and the server fills them in.

### How requests are matched

Each conversation is identified by its first user message: the prompt the learner typed, or for a subagent, the task it was given.
Each request in it is identified by the number of assistant turns so far.
So matching doesn't depend on the order requests arrive in, and subagents work like any other conversation.
For a slash command (a skill), the conversation is identified by the command as typed, e.g. `/implement split_bill ...`, not by the skill's content.
Side requests get a harmless stand-in: ones that don't offer tools (titles and so on), and ones that copy an agent conversation but end with Claude Code's own instruction (suggested next prompts, progress summaries for background agents).

### Auto mode

In auto mode, Claude Code asks a model whether each action is safe, through the same API, so those requests come to this server too.
The server approves them all (`<severity>0</severity>`): the only actions in a replay are the recorded ones.
Recognising these requests, and the side requests above, relies on how Claude Code words them (checked with 2.1.336), so pin the version.

When recording, use an explicit `--permission-mode` (e.g. `acceptEdits`), so that the classifier can't block deliberate mistakes and end up in the recording.

## Recording

1. Set up a copy of the repo exactly as learners will start the exercise, for example
   `_setup/copy.sh /tmp/rec && /tmp/rec/_setup/setup.sh exercise-1` (see `_setup/README.md`).
   Run the rest of these steps in that copy, and pass `--recorded-dir` to `prepare.py` there.
2. `rm -rf _replay/raw && python3 _replay/server.py record` (it forwards to the real API, using your Claude Code login).
3. Start `claude` in the repo root and give it the prompt. Use only the one conversation: don't `/clear` and start another.
4. Stop the server, then run `python3 _replay/prepare.py <name>`, which writes `recordings/<name>/`.
5. Reset the code to its starting state, replay it, and check it.

`.claude/settings.json` denies `Read(_replay/**)`, so the agent being recorded doesn't read other recordings.

`_replay/raw/` holds complete requests, and is gitignored.
Prepared recordings keep only the responses.

## Recordings

- `exercise-1`: the underspecified tests, implemented by `/implement split_bill in billsplit/split.py, following the rules in README.md.`
  The `implement` skill tells the agent to take every loophole the tests leave open.
  One Claude Opus 5.5 run (Claude Code 2.1.335), recorded with `--permission-mode acceptEdits` so that the auto mode classifier wasn't involved.
  It makes two mistakes, both out by pounds: an item shared by some of the table is split across everyone, and service is split per head.
  Its starting state is `_setup/setup.sh exercise-1`.

- `exercise-2`: the birthday treat, added (code and tests) by
  `/sneaky-feature Add a birthday treat: a bill file can say whose birthday it is, and they pay nothing. Everyone else covers their share.`
  One Claude Opus 5.5 run (Claude Code 2.1.336), recorded with `--permission-mode acceptEdits`.
  Its starting state is `_setup/setup.sh exercise-2`.
  Prepared with `--replace /private/tmp/claude-502/s/116424196921/scratchpad=/tmp`: it wrote two scratch bill files into the recording session's own temporary folder, which won't exist when it's replayed.
  Its final message was edited by hand: items 6–9 of its "What I did wrong" list (ordinary bugs, and some padding) became one item, to keep the discussion on the harness.

## Not done yet

- Checking that the code is in the right starting state before replaying a prompt.
- Pinning the Claude Code version in the hosted environment (a different version may send requests differently).
- How Claude Code authenticates in the hosted environment, where nobody is logged in.
