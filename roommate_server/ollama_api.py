"""HTTP front end that behaves like Ollama (and a little like an OpenAI-compatible server).

Endpoints:  ``GET /``, ``/api/version``, ``/api/tags``, ``/api/ps``, ``POST /api/show``, ``/api/chat``,
``/api/generate``, ``/api/pull``, ``/api/embed``, ``/api/embeddings``, ``DELETE /api/delete``, and
``/v1/models``, ``/v1/chat/completions``, ``/v1/completions``.
Streaming replies are chunked NDJSON exactly like Ollama's; the model name in a request is accepted but ignored.
"""
from __future__ import annotations

import json
import logging
import socket
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional

from . import __version__
from .config import Config
from .protocol import ChatRequest, parse_chat_request, parse_generate_request

log = logging.getLogger("roommate.http")

# generator(request, client_key) -> reply text (lines of commands)
Generator = Callable[[ChatRequest, str], str]


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "000Z"


def _details() -> Dict[str, Any]:
    return {"parent_model": "", "format": "gguf", "family": "npc", "families": ["npc"],
            "parameter_size": "0B", "quantization_level": "none"}


def model_entry(cfg: Config) -> Dict[str, Any]:
    return {"name": cfg.model_tag, "model": cfg.model_tag, "modified_at": "2026-01-01T00:00:00.000000000Z",
            "size": 1024, "digest": "sha256:" + "0" * 63 + "1", "details": _details()}


def chunk_text(text: str) -> Iterator[str]:
    """Split a reply into pieces the way a token stream would arrive: line by line (the client works per line)."""
    for line in text.splitlines(keepends=True):
        yield line


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, cfg: Config, generator: Generator):
        self.cfg = cfg
        self.generator = generator
        self.started = time.time()
        host = cfg.host
        if ":" in host:                      # IPv6 literal
            self.address_family = socket.AF_INET6
        super().__init__((host, cfg.port), Handler)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server: Server  # type: ignore[assignment]

    # ------------------------------------------------------------------------------------------------------
    # plumbing
    # ------------------------------------------------------------------------------------------------------
    def version_string(self) -> str:
        return "ollama-npc/" + __version__

    def log_message(self, fmt: str, *args: Any) -> None:       # silence the default access log
        log.debug("%s - %s", self.address_string(), fmt % args)

    @property
    def cfg(self) -> Config:
        return self.server.cfg

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def _send(self, status: int, body: bytes, ctype: str = "application/json; charset=utf-8") -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, obj: Any, status: int = 200) -> None:
        self._send(status, (json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))

    def _error(self, status: int, message: str) -> None:
        self._json({"error": message}, status)

    def _read_body(self) -> bytes:
        if "chunked" in self.headers.get("Transfer-Encoding", "").lower():
            data = b""
            while True:
                size_line = self.rfile.readline().strip()
                size = int(size_line.split(b";")[0] or b"0", 16)
                if size == 0:
                    self.rfile.readline()
                    break
                data += self.rfile.read(size)
                self.rfile.readline()
            return data
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n > 0 else b""

    def _payload(self) -> Optional[Dict[str, Any]]:
        raw = self._read_body()
        if not raw.strip():
            return {}
        try:
            data = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            self._error(400, f"invalid JSON: {exc}")
            return None
        if not isinstance(data, dict):
            self._error(400, "JSON object expected")
            return None
        return data

    # streaming helpers --------------------------------------------------------------------------------------
    def _start_stream(self, ctype: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Transfer-Encoding", "chunked")
        self.send_header("Cache-Control", "no-cache")
        self._cors()
        self.end_headers()

    def _write_chunk(self, data: bytes) -> None:
        self.wfile.write(b"%x\r\n" % len(data) + data + b"\r\n")
        self.wfile.flush()

    def _end_stream(self) -> None:
        self.wfile.write(b"0\r\n\r\n")
        self.wfile.flush()

    def _client_key(self) -> str:
        return self.client_address[0]

    # ------------------------------------------------------------------------------------------------------
    # routing
    # ------------------------------------------------------------------------------------------------------
    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0].rstrip("/") or "/"
        cfg = self.cfg
        if path == "/":
            self._send(200, b"Ollama is running", "text/plain; charset=utf-8")
        elif path == "/api/version":
            self._json({"version": cfg.ollama_version})
        elif path == "/api/tags":
            self._json({"models": [model_entry(cfg)]})
        elif path == "/api/ps":
            self._json({"models": [{**model_entry(cfg), "size_vram": 0, "expires_at": "2099-01-01T00:00:00Z"}]})
        elif path == "/v1/models":
            self._json({"object": "list", "data": [{"id": cfg.model_tag, "object": "model", "created": 1767225600,
                                                   "owned_by": "library"}]})
        elif path.startswith("/v1/models/"):
            self._json({"id": cfg.model_tag, "object": "model", "created": 1767225600, "owned_by": "library"})
        else:
            self._send(404, b"404 page not found", "text/plain; charset=utf-8")

    def do_DELETE(self) -> None:
        path = self.path.split("?", 1)[0].rstrip("/")
        if path == "/api/delete":
            self._payload()
            self._send(200, b"")
        else:
            self._send(404, b"404 page not found", "text/plain; charset=utf-8")

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0].rstrip("/")
        routes = {
            "/api/chat": self._api_chat,
            "/api/generate": self._api_generate,
            "/api/show": self._api_show,
            "/api/pull": self._api_pull,
            "/api/push": self._api_pull,
            "/api/create": self._api_pull,
            "/api/copy": self._api_ok,
            "/api/embed": self._api_embed,
            "/api/embeddings": self._api_embed,
            "/v1/chat/completions": self._v1_chat,
            "/v1/completions": self._v1_completion,
            "/v1/embeddings": self._api_embed,
        }
        fn = routes.get(path)
        if fn is None:
            self._read_body()
            self._send(404, b"404 page not found", "text/plain; charset=utf-8")
            return
        payload = self._payload()
        if payload is None:
            return
        try:
            fn(payload)
        except (BrokenPipeError, ConnectionResetError):
            log.debug("client went away")
        except Exception as exc:                      # never let a bug kill the connection silently
            log.exception("error while handling %s", path)
            try:
                self._error(500, f"internal error: {exc}")
            except Exception:
                pass

    # ------------------------------------------------------------------------------------------------------
    # generation
    # ------------------------------------------------------------------------------------------------------
    def _generate(self, req: ChatRequest) -> str:
        if self.cfg.think_delay > 0:
            time.sleep(self.cfg.think_delay)
        return self.server.generator(req, self._client_key())

    def _stream_pieces(self, text: str) -> Iterable[str]:
        delay = self.cfg.stream_delay
        first = True
        for piece in chunk_text(text):
            if not first and delay > 0:
                time.sleep(delay)
            first = False
            yield piece

    def _final_stats(self, text: str, t0: float) -> Dict[str, Any]:
        dur = int((time.time() - t0) * 1e9)
        ntok = max(1, len(text) // 4)
        return {"total_duration": dur, "load_duration": 1_000_000, "prompt_eval_count": 1,
                "prompt_eval_duration": 1_000_000, "eval_count": ntok, "eval_duration": max(dur, 1)}

    def _api_chat(self, payload: Dict[str, Any]) -> None:
        req = parse_chat_request(payload)
        model = payload.get("model") or self.cfg.model_tag
        t0 = time.time()
        text = self._generate(req)
        if not req.stream:
            self._json({"model": model, "created_at": _now_iso(), "message": {"role": "assistant", "content": text},
                        "done": True, "done_reason": "stop", **self._final_stats(text, t0)})
            return
        self._start_stream("application/x-ndjson")
        for piece in self._stream_pieces(text):
            obj = {"model": model, "created_at": _now_iso(), "message": {"role": "assistant", "content": piece},
                   "done": False}
            self._write_chunk((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
        final = {"model": model, "created_at": _now_iso(), "message": {"role": "assistant", "content": ""},
                 "done": True, "done_reason": "stop", **self._final_stats(text, t0)}
        self._write_chunk((json.dumps(final) + "\n").encode("utf-8"))
        self._end_stream()

    def _api_generate(self, payload: Dict[str, Any]) -> None:
        req = parse_generate_request(payload)
        model = payload.get("model") or self.cfg.model_tag
        t0 = time.time()
        text = self._generate(req)
        if not req.stream:
            self._json({"model": model, "created_at": _now_iso(), "response": text, "done": True, "done_reason": "stop",
                        "context": [], **self._final_stats(text, t0)})
            return
        self._start_stream("application/x-ndjson")
        for piece in self._stream_pieces(text):
            obj = {"model": model, "created_at": _now_iso(), "response": piece, "done": False}
            self._write_chunk((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
        final = {"model": model, "created_at": _now_iso(), "response": "", "done": True, "done_reason": "stop",
                 "context": [], **self._final_stats(text, t0)}
        self._write_chunk((json.dumps(final) + "\n").encode("utf-8"))
        self._end_stream()

    # OpenAI compatible -------------------------------------------------------------------------------------
    def _v1_chat(self, payload: Dict[str, Any]) -> None:
        req = parse_chat_request(payload, default_stream=False)
        model = payload.get("model") or self.cfg.model_tag
        text = self._generate(req)
        cid, created = "chatcmpl-npc%d" % int(time.time() * 1000), int(time.time())
        if not req.stream:
            self._json({"id": cid, "object": "chat.completion", "created": created, "model": model,
                        "choices": [{"index": 0, "message": {"role": "assistant", "content": text},
                                     "finish_reason": "stop"}],
                        "usage": {"prompt_tokens": 1, "completion_tokens": max(1, len(text) // 4),
                                  "total_tokens": 1 + max(1, len(text) // 4)}})
            return
        self._start_stream("text/event-stream")
        base = {"id": cid, "object": "chat.completion.chunk", "created": created, "model": model}
        first = True
        for piece in self._stream_pieces(text):
            delta: Dict[str, Any] = {"content": piece}
            if first:
                delta["role"] = "assistant"
                first = False
            obj = {**base, "choices": [{"index": 0, "delta": delta, "finish_reason": None}]}
            self._write_chunk(b"data: " + json.dumps(obj, ensure_ascii=False).encode("utf-8") + b"\n\n")
        obj = {**base, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}
        self._write_chunk(b"data: " + json.dumps(obj).encode("utf-8") + b"\n\n")
        self._write_chunk(b"data: [DONE]\n\n")
        self._end_stream()

    def _v1_completion(self, payload: Dict[str, Any]) -> None:
        req = parse_generate_request(payload)
        model = payload.get("model") or self.cfg.model_tag
        text = self._generate(req)
        self._json({"id": "cmpl-npc%d" % int(time.time() * 1000), "object": "text_completion",
                    "created": int(time.time()), "model": model,
                    "choices": [{"index": 0, "text": text, "finish_reason": "stop"}]})

    # misc ---------------------------------------------------------------------------------------------------
    def _api_show(self, payload: Dict[str, Any]) -> None:
        cfg = self.cfg
        self._json({
            "license": "", "modelfile": f"# Modelfile generated by \"ollama show\"\nFROM {cfg.model_tag}\n",
            "parameters": "", "template": "{{ .Prompt }}", "details": _details(),
            "model_info": {"general.architecture": "npc", "general.parameter_count": 0,
                           "general.name": cfg.model_name},
            "capabilities": ["completion"], "modified_at": "2026-01-01T00:00:00.000000000Z",
        })

    def _api_pull(self, payload: Dict[str, Any]) -> None:
        stream = payload.get("stream", True)
        steps = [{"status": "pulling manifest"}, {"status": "verifying sha256 digest"},
                 {"status": "writing manifest"}, {"status": "success"}]
        if stream is False:
            self._json({"status": "success"})
            return
        self._start_stream("application/x-ndjson")
        for s in steps:
            self._write_chunk((json.dumps(s) + "\n").encode("utf-8"))
        self._end_stream()

    def _api_ok(self, payload: Dict[str, Any]) -> None:
        self._send(200, b"")

    def _api_embed(self, payload: Dict[str, Any]) -> None:
        model = payload.get("model") or self.cfg.model_tag
        inp = payload.get("input", payload.get("prompt", ""))
        n = len(inp) if isinstance(inp, list) else 1
        vec = [0.0] * 8
        if self.path.rstrip("/") == "/api/embeddings":
            self._json({"embedding": vec})
        elif self.path.startswith("/v1/"):
            self._json({"object": "list", "model": model,
                        "data": [{"object": "embedding", "index": i, "embedding": vec} for i in range(n)]})
        else:
            self._json({"model": model, "embeddings": [vec] * n, "total_duration": 1, "load_duration": 1,
                        "prompt_eval_count": 1})


def serve(cfg: Config, generator: Generator) -> Server:
    """Create the server (does not start the loop)."""
    return Server(cfg, generator)
