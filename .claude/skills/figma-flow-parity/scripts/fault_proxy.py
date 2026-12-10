#!/usr/bin/env python3
"""Local fault proxy for the kiosk app: injects API errors and keeps chosen writes away from the upstream.

Sits between the app and a local upstream (the STG dev proxy on 3003 or Mockoon on 3002) and, for each request:

1. the first entry of `fail` that matches -> answers that error itself (the upstream never sees the call);
2. else, if an entry of `guard` matches -> answers 500 `blocked_by_fault_proxy` (never forwarded);
3. else -> forwards to the upstream unchanged.

The rules file is read again on every request, so a scenario changes by rewriting the file, without a restart:

    {
      "guard": ["POST ^/v1/visits/[^/]+/check-out$"],
      "fail":  [{"match": "GET ^/v1/check-outs/candidates$", "status": 500, "code": "server_error"}]
    }

A match is "<METHOD|*> <regex on the path without the query>". Error bodies follow the kiosk contract's shape:
{"error": {"code": ..., "message": ..., "source": "fault-proxy"}}. Every request is logged to stderr, with
(INJECTED) or (BLOCKED) when the proxy answered it. Standard library only; binds to 127.0.0.1 and only forwards to
a loopback upstream.

    python3 -I .claude/skills/figma-flow-parity/scripts/fault_proxy.py --rules RUN/fault-rules.json [--port 3004] [--upstream 127.0.0.1:3003]
    python3 -I .claude/skills/figma-flow-parity/scripts/fault_proxy.py --rules RUN/fault-rules.json --check     # validate the file and exit
"""
import argparse
import http.client
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOOPBACK = ("127.0.0.1", "localhost", "::1")
METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "*")


def parse_match(text):
    method, _, pattern = text.strip().partition(" ")
    method = method.upper()
    if method not in METHODS or not pattern.strip():
        raise ValueError(f'bad match "{text}": expected "<METHOD|*> <path regex>"')
    return method, re.compile(pattern.strip())


def load_rules(path):
    with open(path, encoding="utf-8") as handle:
        raw = json.load(handle)
    guard = [parse_match(item) for item in raw.get("guard", [])]
    fail = []
    for item in raw.get("fail", []):
        method, pattern = parse_match(item["match"])
        status = int(item.get("status", 500))
        if not 400 <= status <= 599:
            raise ValueError(f"fail status must be 4xx or 5xx, got {status}")
        code = item.get("code", "server_error")
        fail.append((method, pattern, status, code, item.get("message", code)))
    return guard, fail


def matches(method, pattern, request_method, path):
    return method in ("*", request_method) and pattern.search(path) is not None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_args):
        pass

    def _log(self, status, tag=""):
        print(f"{self.command} {self.path} -> {status}{tag}", file=sys.stderr, flush=True)

    def _reply(self, status, code, message, tag):
        data = json.dumps({"error": {"code": code, "message": message, "source": "fault-proxy"}}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        self._log(f"{status} {code}", f" ({tag})")

    def _handle(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        path = self.path.split("?", 1)[0]
        try:
            guard, fail = load_rules(self.server.rules_path)
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as problem:
            # A broken rules file must not let a guarded write through: refuse everything until it is fixed.
            self._reply(500, "fault_proxy_rules_unreadable", str(problem), "BLOCKED")
            return
        for method, pattern, status, code, message in fail:
            if matches(method, pattern, self.command, path):
                self._reply(status, code, message, "INJECTED")
                return
        for method, pattern in guard:
            if matches(method, pattern, self.command, path):
                self._reply(500, "blocked_by_fault_proxy", "blocked_by_fault_proxy", "BLOCKED")
                return
        self._forward(body)

    def _forward(self, body):
        conn = http.client.HTTPConnection(self.server.upstream, timeout=60)
        headers = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "connection")}
        try:
            conn.request(self.command, self.path, body=body or None, headers=headers)
            response = conn.getresponse()
            data = response.read()
        except OSError as failure:
            self._reply(502, "fault_proxy_upstream_unreachable", type(failure).__name__, "UPSTREAM DOWN")
            return
        finally:
            conn.close()
        self.send_response(response.status)
        for key, value in response.getheaders():
            if key.lower() not in ("transfer-encoding", "connection", "content-length"):
                self.send_header(key, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        self._log(response.status)

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _handle


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rules", required=True, help="JSON rules file, re-read on every request")
    parser.add_argument("--port", type=int, default=3004)
    parser.add_argument("--upstream", default="127.0.0.1:3003", help="host:port of a loopback upstream")
    parser.add_argument("--check", action="store_true", help="validate the rules file and exit")
    args = parser.parse_args()

    guard, fail = load_rules(args.rules)
    host = args.upstream.rsplit(":", 1)[0].strip("[]")
    if host not in LOOPBACK:
        parser.error(f"upstream must be a loopback address, got {args.upstream}")
    summary = f"{len(fail)} fail rule(s), {len(guard)} guard rule(s)"
    if args.check:
        print(f"ok: {summary}")
        return
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    server.rules_path = args.rules
    server.upstream = args.upstream
    print(f"fault proxy on 127.0.0.1:{args.port} -> {args.upstream}; {summary} (rules re-read per request)",
          file=sys.stderr, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
