#!/usr/bin/env python3
"""Take the 3 Token Radar dashboard screenshots via Chrome DevTools Protocol.

Stdlib only: minimal WebSocket client (RFC 6455) over localhost.
Chrome must already be running with --remote-debugging-port=9222.
Usage: take_screenshots.py <cdp_port> <dashboard_dir> <out_dir>
"""
import base64
import json
import os
import socket
import struct
import sys
import time
import urllib.request

PORT, DASH_DIR, OUT_DIR = int(sys.argv[1]), sys.argv[2], sys.argv[3]


def http_json(path, method="GET"):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


class WS:
    def __init__(self, url):
        # url: ws://127.0.0.1:9222/devtools/page/<id>
        rest = url.split("://", 1)[1]
        hostport, path = rest.split("/", 1)
        host, port = hostport.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        assert b"101" in buf.split(b"\r\n")[0], buf[:200]
        self.buf = b""
        self.msg_id = 0

    def _recv_exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("websocket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _recv_frame(self):
        b1, b2 = self._recv_exact(2)
        fin = b1 & 0x80
        opcode = b1 & 0x0F
        ln = b2 & 0x7F
        if ln == 126:
            ln = struct.unpack(">H", self._recv_exact(2))[0]
        elif ln == 127:
            ln = struct.unpack(">Q", self._recv_exact(8))[0]
        payload = self._recv_exact(ln)
        return fin, opcode, payload

    def recv_message(self):
        parts = b""
        while True:
            fin, opcode, payload = self._recv_frame()
            if opcode == 9:  # ping -> pong
                self._send_frame(0xA, payload)
                continue
            if opcode == 8:
                raise ConnectionError("websocket closed by server")
            parts += payload
            if fin:
                return parts

    def _send_frame(self, opcode, payload):
        mask = os.urandom(4)
        header = bytes([0x80 | opcode])
        ln = len(payload)
        if ln < 126:
            header += bytes([0x80 | ln])
        elif ln < 65536:
            header += bytes([0x80 | 126]) + struct.pack(">H", ln)
        else:
            header += bytes([0x80 | 127]) + struct.pack(">Q", ln)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(header + mask + masked)

    def call(self, method, params=None):
        self.msg_id += 1
        mid = self.msg_id
        self._send_frame(1, json.dumps({"id": mid, "method": method, "params": params or {}}).encode())
        while True:
            msg = json.loads(self.recv_message().decode("utf-8"))
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def wait_event(self, name, timeout=20):
        self.sock.settimeout(timeout)
        try:
            while True:
                msg = json.loads(self.recv_message().decode("utf-8"))
                if msg.get("method") == name:
                    return msg
        finally:
            self.sock.settimeout(30)


def evaluate(ws, expr):
    r = ws.call("Runtime.evaluate", {"expression": expr, "returnByValue": True})
    return r.get("result", {}).get("value")


def screenshot(ws, path):
    r = ws.call("Page.captureScreenshot", {"format": "png"})
    data = base64.b64decode(r["data"])
    with open(path, "wb") as fh:
        fh.write(data)
    print(path, len(data), "bytes")


def goto(ws, url):
    """Navigate via about:blank first so a hash-only URL still triggers a full reload."""
    ws.call("Page.navigate", {"url": "about:blank"})
    time.sleep(0.5)
    ws.call("Page.navigate", {"url": url})
    deadline = time.time() + 20
    while time.time() < deadline:
        try:
            if evaluate(ws, "document.readyState") == "complete":
                return
        except Exception:
            pass
        time.sleep(0.5)
    raise TimeoutError("page did not finish loading: " + url)


def main():
    targets = http_json("/json/list")
    page = next(t for t in targets if t["type"] == "page")
    ws = WS(page["webSocketDebuggerUrl"])
    ws.call("Page.enable")
    ws.call("Runtime.enable")
    ws.call("Emulation.setDeviceMetricsOverride",
            {"width": 1440, "height": 1400, "deviceScaleFactor": 1, "mobile": False})

    base = "file://" + os.path.abspath(DASH_DIR) + "/index.html"

    # 1. Full board.
    goto(ws, base)
    time.sleep(1.5)
    print("board rows rendered:", evaluate(ws, "document.querySelectorAll('#board-body tr').length"))
    print("meta line:", evaluate(ws, "document.getElementById('meta-line').textContent"))
    screenshot(ws, os.path.join(OUT_DIR, "1-board.png"))

    # 2. Detail drawer for Sentora Curator.
    ws.call("Emulation.setDeviceMetricsOverride",
            {"width": 1440, "height": 1000, "deviceScaleFactor": 1, "mobile": False})
    goto(ws, base + "#detail=" + "Sentora%20Curator")
    time.sleep(1.5)
    print("drawer open:", evaluate(ws, "!document.getElementById('drawer').hidden"))
    print("drawer title:", evaluate(ws, "document.querySelector('#drawer-body h2') && document.querySelector('#drawer-body h2').textContent"))
    screenshot(ws, os.path.join(OUT_DIR, "2-detail.png"))

    # 3. Filtered view: Risk Curators category.
    goto(ws, base + "#category=" + "Risk%20Curators")
    time.sleep(1.5)
    print("filtered rows:", evaluate(ws, "document.querySelectorAll('#board-body tr').length"))
    print("count line:", evaluate(ws, "document.getElementById('count-line').textContent"))
    screenshot(ws, os.path.join(OUT_DIR, "3-filtered.png"))
    print("done")


if __name__ == "__main__":
    main()
