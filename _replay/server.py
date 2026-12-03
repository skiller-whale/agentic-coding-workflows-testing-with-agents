"""Play recorded model responses back to Claude Code, or record new ones.

    python3 _replay/server.py                    # replay (the default), on port 8787
    python3 _replay/server.py --speed 3          # replay three times faster than recorded
    python3 _replay/server.py record             # forward to the real API, saving every exchange in _replay/raw/

Claude Code finds this server through ANTHROPIC_BASE_URL in .claude/settings.json.
Claude Code runs for real (it reads files, edits them, runs commands); only the model's side is canned.

How a request is matched to a recording: every conversation is identified by its first user
message (the prompt the learner typed, or the task a subagent was given), and every request in
it by the number of assistant turns so far. So matching doesn't depend on what order requests
arrive in, a learner can /clear and start again, and subagents work like any other conversation.
A prompt that doesn't match a recording exactly (ignoring whitespace) gets a canned reply saying so.
"""

import argparse
import http.client
import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RECORDINGS = HERE / "recordings"
RAW = HERE / "raw"
UPSTREAM = "api.anthropic.com"
PLACEHOLDER = "{{CODE_DIR}}"
HOP_HEADERS = {"connection", "keep-alive", "transfer-encoding", "content-length", "host", "accept-encoding"}

UNKNOWN_PROMPT_REPLY = (
    "Sorry, I don't know how to respond to that.\n\n"
    "In this exercise my responses are replayed from a recording, so I can only respond to the exact prompts "
    "in the exercise instructions. Copy and paste one of those (after `/clear`, to start a new conversation)."
)

# Things Claude Code adds to user messages that aren't part of what the user typed.
INJECTED = re.compile(
    r"<(system-reminder|local-command-caveat|local-command-stdout|local-command-stderr|command-name|command-message|command-args)>"
    r".*?</\1>",
    re.S,
)

# A skill the user ran as a slash command, e.g. "/implement split_bill ...". Claude Code sends the command in these tags,
# followed by the skill's content in the same message; the command is what the user typed.
# (Built-in commands like /model come with a <local-command-caveat> instead, and aren't prompts.)
SLASH_COMMAND = re.compile(r"<command-name>(.*?)</command-name>(?:.*?<command-args>(.*?)</command-args>)?", re.S)


def typed_text(request: dict) -> tuple[str, int] | None:
    """The first thing the user typed in this request's conversation, and how many assistant turns there have been since.

    For a subagent, "the user" is the agent that delegated to it, so this is the subagent's task.
    """
    messages = request.get("messages") or []
    for i, message in enumerate(messages):
        if message.get("role") != "user":
            continue
        content = message.get("content")
        blocks = [content] if isinstance(content, str) else [b.get("text", "") for b in content if b.get("type") == "text"]
        turns = sum(1 for m in messages[i:] if m.get("role") == "assistant")
        for block in blocks:
            command = SLASH_COMMAND.search(block)
            if command and "<local-command-caveat>" not in block:
                return f"{command[1]} {command[2] or ''}".strip(), turns
        text = "\n".join(INJECTED.sub("", block) for block in blocks).strip()
        if text:
            return text, turns
    return None


def normalise(text: str, code_dir: str) -> str:
    return " ".join(text.replace(code_dir, PLACEHOLDER).split())


def is_auto_mode_classifier(request: dict) -> bool:
    """A request from auto mode's classifier, which ends by asking for <severity>N</severity> (as Claude Code 2.1.336 words it)."""
    content = (request.get("messages") or [{}])[-1].get("content")
    text = content if isinstance(content, str) else "\n".join(b.get("text", "") for b in content or [] if b.get("type") == "text")
    return not request.get("tools") and "<severity>N</severity>" in text


def request_key(request: dict, code_dir: str) -> tuple[str, int, bool] | None:
    found = typed_text(request)
    if found is None:
        return None
    text, turn = found
    return normalise(text, code_dir), turn, bool(request.get("tools")) and not is_side_request(request, turn)


def is_side_request(request: dict, turn: int) -> bool:
    """A side request that reuses an agent conversation, such as a progress summary or a suggested next prompt.

    These offer the same tools as the conversation they copy, so they look like its next turn,
    but their last message ends with an instruction of Claude Code's own. We spot them by that instruction's text
    (as Claude Code 2.1.335 words it).
    """
    if turn == 0:
        return False
    content = (request.get("messages") or [{}])[-1].get("content")
    blocks = [content] if isinstance(content, str) else [b.get("text", "") for b in content or [] if b.get("type") == "text"]
    text = "\n".join(blocks)
    return "[SUGGESTION MODE" in text or "Do not use tools." in text


def load_recordings(code_dir: str) -> dict:
    """{(conversation, turn, has_tools): exchange} for every recording in recordings/."""
    index = {}
    for folder in sorted(p for p in RECORDINGS.iterdir() if p.is_dir()):
        prompt = normalise((folder / "prompt.txt").read_text(), code_dir)
        for file in sorted(folder.glob("*.json")):
            exchange = json.loads(file.read_text())
            conversation = prompt if exchange["conversation"] == "main" else exchange["conversation"]
            exchange["name"] = f"{folder.name}/{file.name}"
            exchange["chunks"] = [(at, text.replace(PLACEHOLDER, code_dir)) for at, text in exchange["chunks"]]
            index[(conversation, exchange["turn"], exchange["tools"])] = exchange
        print(f"Loaded {folder.name}: {prompt[:70]!r}", flush=True)
    return index


def message_events(model: str, text: str) -> list[tuple[str, dict]]:
    message = {
        "id": "msg_replay", "type": "message", "role": "assistant", "model": model, "content": [],
        "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1},
    }
    return [
        ("message_start", {"type": "message_start", "message": message}),
        ("content_block_start", {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}}),
        ("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text}}),
        ("content_block_stop", {"type": "content_block_stop", "index": 0}),
        ("message_delta", {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 1}}),
        ("message_stop", {"type": "message_stop"}),
    ]


class Replay(BaseHTTPRequestHandler):
    index: dict = {}
    speed = 1.0
    code_dir = str(ROOT)

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_json({})

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("content-length") or 0))
        path = self.path.split("?")[0]
        if path.endswith("/count_tokens"):
            return self.send_json({"input_tokens": 1000})
        if not path.endswith("/v1/messages"):
            return self.send_json({})
        try:
            request = json.loads(body or b"{}")
        except json.JSONDecodeError:
            return self.send_json({})
        key = request_key(request, self.code_dir)
        exchange = self.index.get(key) if key else None
        if exchange:
            print(f"turn {key[1]:>2} -> {exchange['name']}", flush=True)
            return self.send_exchange(exchange)
        if key and key[2]:
            # An agent conversation we have no recording for: a prompt we don't know, or a follow-up past the end.
            print(f"turn {key[1]:>2} -> no recording for {key[0][:70]!r}", flush=True)
            return self.send_message(request, UNKNOWN_PROMPT_REPLY)
        if is_auto_mode_classifier(request):
            # Auto mode asks a model whether each action is safe. The only actions in a replay are the recorded ones,
            # so approve them all: a severity under 50 means "allow".
            print("auto mode check -> allowed", flush=True)
            return self.send_message(request, "<severity>0</severity>")
        # A side request (titles, summaries and so on): anything harmless will do.
        return self.send_message(request, "OK")

    def send_json(self, payload: dict):
        data = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_message(self, request: dict, text: str):
        events = message_events(request.get("model", ""), text)
        if not request.get("stream"):
            message = {**events[0][1]["message"], "content": [{"type": "text", "text": text}], "stop_reason": "end_turn"}
            return self.send_json(message)
        data = "".join(f"event: {name}\ndata: {json.dumps(event)}\n\n" for name, event in events).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_exchange(self, exchange: dict):
        self.send_response(exchange["status"])
        for name, value in exchange["headers"]:
            self.send_header(name, value)
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        start = time.monotonic()
        for at, text in exchange["chunks"]:
            wait = at / self.speed - (time.monotonic() - start)
            if wait > 0:
                time.sleep(wait)
            data = text.encode()
            self.wfile.write(f"{len(data):x}\r\n".encode() + data + b"\r\n")
            self.wfile.flush()
        self.wfile.write(b"0\r\n\r\n")


class Record(BaseHTTPRequestHandler):
    """Forward everything to the real API (with the credentials Claude Code sends), saving each exchange."""

    counter = 0
    lock = threading.Lock()

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.forward("GET")

    def do_POST(self):
        self.forward("POST")

    def forward(self, method: str):
        body = self.rfile.read(int(self.headers.get("content-length") or 0))
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP_HEADERS}
        upstream = http.client.HTTPSConnection(UPSTREAM, timeout=600)
        upstream.request(method, self.path, body=body, headers=headers)
        response = upstream.getresponse()
        response_headers = [(k, v) for k, v in response.getheaders() if k.lower() not in HOP_HEADERS]
        self.send_response(response.status)
        for name, value in response_headers:
            self.send_header(name, value)
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        start, chunks = time.monotonic(), []
        while data := response.read1(65536):
            chunks.append((round(time.monotonic() - start, 3), data.decode("utf-8", "replace")))
            self.wfile.write(f"{len(data):x}\r\n".encode() + data + b"\r\n")
            self.wfile.flush()
        self.wfile.write(b"0\r\n\r\n")
        with Record.lock:
            Record.counter += 1
            n = Record.counter
        record = {
            "n": n, "method": method, "path": self.path, "request": body.decode("utf-8", "replace"),
            "status": response.status, "headers": response_headers, "chunks": chunks,
        }
        (RAW / f"{n:04d}.json").write_text(json.dumps(record, indent=1))
        print(f"recorded {n:04d} {self.path}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", nargs="?", choices=["replay", "record"], default="replay")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--speed", type=float, default=1.0, help="replay speed (2 = twice as fast as recorded)")
    parser.add_argument("--code-dir", default=str(ROOT), help="the exercise root, as Claude Code sees it (default: this repo)")
    args = parser.parse_args()

    if args.mode == "record":
        RAW.mkdir(exist_ok=True)
        Record.counter = max((int(p.stem) for p in RAW.glob("*.json")), default=0)
        handler = Record
    else:
        Replay.code_dir = args.code_dir.rstrip("/")
        Replay.index = load_recordings(Replay.code_dir)
        Replay.speed = args.speed
        handler = Replay
    print(f"{args.mode} on http://127.0.0.1:{args.port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), handler).serve_forever()


if __name__ == "__main__":
    main()
