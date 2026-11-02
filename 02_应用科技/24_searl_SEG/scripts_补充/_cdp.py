# -*- coding: utf-8 -*-
"""_cdp.py —— 纯 stdlib WebSocket CDP 客户端（本项目无 websocket-client，2026-11-02）

用法:
    from _cdp import CDP
    c = CDP(ws_url)
    c.call('Runtime.evaluate', {'expression':'1+1','returnByValue':True})
"""
import base64
import json
import os
import socket
import struct
import urllib.parse


class CDP(object):
    def __init__(self, ws_url, timeout=120):
        u = urllib.parse.urlparse(ws_url)
        self.sock = socket.create_connection((u.hostname, u.port), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + (('?' + u.query) if u.query else '')
        req = ('GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\n'
               'Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
               'Sec-WebSocket-Version: 13\r\n\r\n') % (path, u.hostname, u.port, key)
        self.sock.sendall(req.encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise IOError('handshake closed')
            buf += chunk
        head, _, self.rest = buf.partition(b'\r\n\r\n')
        if b'101' not in head.split(b'\r\n')[0]:
            raise IOError('handshake failed: %s' % head[:200])
        self._id = 0

    # ---------- 帧 ----------
    def _recv_exact(self, n):
        out = b''
        while len(out) < n:
            if self.rest:
                take = self.rest[:n - len(out)]
                out += take
                self.rest = self.rest[len(take):]
            else:
                chunk = self.sock.recv(min(65536, n - len(out)))
                if not chunk:
                    raise IOError('closed')
                out += chunk
        return out

    def _send_frame(self, opcode, payload):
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
        masked = bytes(payload[i] ^ mask[i % 4] for i in range(n))
        self.sock.sendall(bytes(hdr) + masked)

    def _read_msg(self):
        chunks = []
        while True:
            b1, b2 = self._recv_exact(2)
            fin = b1 & 0x80
            op = b1 & 0x0F
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack('>H', self._recv_exact(2))[0]
            elif ln == 127:
                ln = struct.unpack('>Q', self._recv_exact(8))[0]
            data = self._recv_exact(ln) if ln else b''
            if op == 0x8:
                raise IOError('ws closed by peer')
            if op == 0x9:                     # ping
                self._send_frame(0xA, data); continue
            if op in (0x1, 0x2, 0x0):
                chunks.append(data)
                if fin:
                    return b''.join(chunks)

    # ---------- API ----------
    def send(self, method, params=None, **kw):
        self._id += 1
        msg = {'id': self._id, 'method': method, 'params': params or {}}
        self._send_frame(0x1, json.dumps(msg).encode())
        while True:
            m = json.loads(self._read_msg().decode('utf-8', 'replace'))
            if m.get('id') == self._id:
                if 'error' in m:
                    raise RuntimeError('%s -> %s' % (method, m['error']))
                return m.get('result', {})

    call = send

    def ev(self, expr, await_promise=False):
        r = self.send('Runtime.evaluate', {'expression': expr, 'returnByValue': True,
                                           'awaitPromise': await_promise})
        if r.get('exceptionDetails'):
            return {'__exc': str(r['exceptionDetails'])[:300]}
        return r.get('result', {}).get('value')

    def shot(self, path, clip=None, scale=1):
        p = {'format': 'png', 'captureBeyondViewport': bool(clip)}
        if clip:
            p['clip'] = dict(clip, scale=scale)
        r = self.send('Page.captureScreenshot', p)
        d = r.get('data')
        if not d:
            return None
        open(path, 'wb').write(base64.b64decode(d))
        return path

    def close(self):
        try:
            self._send_frame(0x8, b'')
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass
