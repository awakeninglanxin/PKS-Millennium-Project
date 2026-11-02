# -*- coding: utf-8 -*-
"""websocket.py —— 本地兼容层（2026-11-02）

本项目所有 CDP 探针都只用到 `websocket.create_connection(url, timeout=...)`
返回对象上的 send(str) / recv()->str / close()。当前 WorkBuddy 内置 Python 3.13
没有 websocket-client 且无外网源，故用纯 stdlib 实现同名接口顶上，
避免逐个改动 30+ 个已有探针（它们的历史断言因此仍可比对）。

⚠ 这是**兼容 shim**，不是完整 websocket-client 实现：
  只支持 ws:// 明文、text 帧、客户端 mask、分片重组、ping 自动应答。
"""
import base64
import os
import socket
import struct
import urllib.parse

__version__ = '0.0.0-shim'


class WebSocketException(Exception):
    pass


class WebSocketTimeoutException(WebSocketException):
    pass


class WebSocketConnectionClosedException(WebSocketException):
    pass


class _WS(object):
    def __init__(self, url, timeout=60):
        u = urllib.parse.urlparse(url)
        if u.scheme != 'ws':
            raise WebSocketException('shim 只支持 ws://，收到 %r' % url)
        self.sock = socket.create_connection((u.hostname, u.port or 80), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + (('?' + u.query) if u.query else '')
        self.sock.sendall(('GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\n'
                           'Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                           'Sec-WebSocket-Version: 13\r\n\r\n'
                           % (path, u.hostname, u.port or 80, key)).encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            c = self.sock.recv(4096)
            if not c:
                raise WebSocketException('handshake closed')
            buf += c
        head, _, self._rest = buf.partition(b'\r\n\r\n')
        if b'101' not in head.split(b'\r\n')[0]:
            raise WebSocketException('handshake failed: %s' % head[:200])

    # ---- 字节搬运 ----
    def _exact(self, n):
        out = b''
        while len(out) < n:
            if self._rest:
                t = self._rest[:n - len(out)]
                out += t
                self._rest = self._rest[len(t):]
            else:
                try:
                    c = self.sock.recv(min(65536, n - len(out)))
                except socket.timeout:
                    raise WebSocketTimeoutException('timeout')
                if not c:
                    raise WebSocketConnectionClosedException('closed')
                out += c
        return out

    def _frame(self, opcode, payload):
        hdr = bytearray([0x80 | opcode])
        n = len(payload)
        mask = os.urandom(4)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126); hdr += struct.pack('>H', n)
        else:
            hdr.append(0x80 | 127); hdr += struct.pack('>Q', n)
        hdr += mask
        self.sock.sendall(bytes(hdr) + bytes(payload[i] ^ mask[i % 4] for i in range(n)))

    def _read(self):
        chunks = []
        while True:
            b1, b2 = self._exact(2)
            fin, op, ln = b1 & 0x80, b1 & 0x0F, b2 & 0x7F
            if ln == 126:
                ln = struct.unpack('>H', self._exact(2))[0]
            elif ln == 127:
                ln = struct.unpack('>Q', self._exact(8))[0]
            data = self._exact(ln) if ln else b''
            if op == 0x8:
                raise WebSocketConnectionClosedException('ws closed by peer')
            if op == 0x9:
                self._frame(0xA, data); continue
            if op in (0x1, 0x2, 0x0):
                chunks.append(data)
                if fin:
                    return b''.join(chunks)

    # ---- 公开接口（与 websocket-client 同名） ----
    def send(self, payload):
        if isinstance(payload, str):
            payload = payload.encode('utf-8')
        self._frame(0x1, payload)

    def recv(self):
        return self._read().decode('utf-8', 'replace')

    def sendall(self, payload):
        self.send(payload)

    def close(self):
        try:
            self._frame(0x8, b'')
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass

    def settimeout(self, t):
        self.sock.settimeout(t)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def create_connection(url, timeout=60, **kw):
    return _WS(url, timeout)
