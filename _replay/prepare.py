"""Turn a raw recording (from `server.py record`) into a replayable one.

    python3 _replay/prepare.py <name>                   # reads _replay/raw/, writes _replay/recordings/<name>/
    python3 _replay/prepare.py <name> --raw <dir> --recorded-dir <dir>
    python3 _replay/prepare.py <name> --replace /some/path=/tmp      # also swap other text in the responses

Keeps only the agent conversations (requests that offer tools): the main one, and any subagents.
The main conversation is the one that starts first, and its prompt goes in prompt.txt.
Side requests (titles and so on) are dropped: the replay server answers those with a stand-in.

Makes the recording portable: the directory it was recorded in becomes {{CODE_DIR}}, which the
server fills in when it replays. The API streams text and tool inputs as many small fragments, so
a path can be split across them: any content block that mentions the directory has its fragments
merged into one first. `--replace` works the same way, for other fixes: for example, a path that
only existed on the recording machine.
"""

import argparse
import json
from pathlib import Path

from server import PLACEHOLDER, RAW, RECORDINGS, ROOT, request_key, typed_text

DELTA_TEXT = {"text_delta": "text", "input_json_delta": "partial_json", "thinking_delta": "thinking"}


def sse_events(chunks: list) -> list[tuple[float, str]]:
    """Split the recorded byte stream into SSE events, each timed when its last byte arrived."""
    buffer, events = "", []
    for at, text in chunks:
        buffer += text
        while "\n\n" in buffer:
            raw, buffer = buffer.split("\n\n", 1)
            events.append((at, raw))
    if buffer.strip():
        events.append((chunks[-1][0], buffer))
    return events


def event_data(raw: str) -> dict:
    for line in raw.splitlines():
        if line.startswith("data: "):
            try:
                return json.loads(line[6:])
            except json.JSONDecodeError:
                return {}
    return {}


def text_of(data: dict) -> str | None:
    if data.get("type") != "content_block_delta":
        return None
    delta = data["delta"]
    field = DELTA_TEXT.get(delta.get("type"))
    return delta[field] if field else None


def portable(chunks: list, replacements: list[tuple[str, str]]) -> list[tuple[float, str]]:
    """The chunks with each (old, new) in replacements swapped, merging the fragments of any content block it's in."""

    def replace(text: str) -> str:
        for old, new in replacements:
            text = text.replace(old, new)
        return text

    events = [(at, raw, event_data(raw)) for at, raw in sse_events(chunks)]
    block_text: dict[int, str] = {}
    for _, _, data in events:
        if (text := text_of(data)) is not None:
            block_text[data["index"]] = block_text.get(data["index"], "") + text
    dirty = {index for index, text in block_text.items() if any(old in text for old, _ in replacements)}

    out, pending = [], None  # pending: [at, data, merged text] for a dirty block's fragments

    def flush():
        nonlocal pending
        if pending:
            at, data, text = pending
            delta = dict(data["delta"])
            delta[DELTA_TEXT[delta["type"]]] = replace(text)
            out.append((at, f"event: content_block_delta\ndata: {json.dumps({**data, 'delta': delta})}\n\n"))
            pending = None

    for at, raw, data in events:
        text = text_of(data)
        if text is not None and data["index"] in dirty:
            if pending and pending[1]["index"] == data["index"] and pending[1]["delta"]["type"] == data["delta"]["type"]:
                pending[0], pending[2] = at, pending[2] + text
            else:
                flush()
                pending = [at, data, text]
            continue
        flush()
        out.append((at, replace(raw) + "\n\n"))
    flush()
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="the recording's folder name in _replay/recordings/")
    parser.add_argument("--raw", default=str(RAW), help="the raw recording (default: _replay/raw/)")
    parser.add_argument("--recorded-dir", default=str(ROOT), help="where Claude Code ran when recording (default: this repo)")
    parser.add_argument("--replace", action="append", default=[], metavar="OLD=NEW", help="also replace OLD with NEW in the responses")
    args = parser.parse_args()
    recorded_dir = args.recorded_dir.rstrip("/")
    replacements = [(recorded_dir, PLACEHOLDER)] + [tuple(r.split("=", 1)) for r in args.replace]

    exchanges = {}  # (conversation, turn) -> (n, record, request); a retried request keeps the last attempt
    for file in sorted(Path(args.raw).glob("*.json")):
        record = json.loads(file.read_text())
        if record["method"] != "POST" or not record["path"].split("?")[0].endswith("/v1/messages"):
            continue
        request = json.loads(record["request"] or "{}")
        key = request_key(request, recorded_dir)
        if key is None or not key[2]:
            continue
        exchanges[key[:2]] = (record["n"], record, request)
    if not exchanges:
        raise SystemExit("No agent conversations found in the raw recording.")

    ordered = sorted(exchanges.values(), key=lambda e: e[0])
    first_request = ordered[0][2]
    main_conversation = request_key(first_request, recorded_dir)[0]

    out = RECORDINGS / args.name
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.json"):
        old.unlink()
    (out / "prompt.txt").write_text(typed_text(first_request)[0].replace(recorded_dir, PLACEHOLDER) + "\n")
    conversations = []
    for i, (n, record, request) in enumerate(ordered, 1):
        conversation, turn, _ = request_key(request, recorded_dir)
        if conversation not in conversations:
            conversations.append(conversation)
        exchange = {
            "conversation": "main" if conversation == main_conversation else conversation,
            "turn": turn,
            "tools": True,
            "recorded_as": n,
            "status": record["status"],
            "headers": [(k, v) for k, v in record["headers"] if k.lower() == "content-type"],
            "chunks": portable(record["chunks"], replacements),
        }
        (out / f"{i:03d}.json").write_text(json.dumps(exchange, indent=1))
    print(f"Wrote {len(ordered)} exchanges in {len(conversations)} conversation(s) to {out}")
    print(f"Prompt: {(out / 'prompt.txt').read_text().strip()!r}")


if __name__ == "__main__":
    main()
