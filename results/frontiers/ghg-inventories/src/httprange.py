"""Seekable read-only file over HTTP range requests, with block cache."""
import io
import time
import urllib.request

UA = 'Mozilla/5.0 (research data audit)'


class HTTPRangeFile(io.RawIOBase):
    BLOCK = 1 << 17  # 128 KiB

    def __init__(self, url, size):
        self.url, self.size, self.pos = url, size, 0
        self.cache = {}
        self.bytes_fetched = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        if whence == 0:
            self.pos = off
        elif whence == 1:
            self.pos += off
        else:
            self.pos = self.size + off
        return self.pos

    def _fetch(self, b0, b1):
        """fetch blocks b0..b1 inclusive in one request"""
        lo = b0 * self.BLOCK
        hi = min(self.size, (b1 + 1) * self.BLOCK) - 1
        for attempt in range(6):
            try:
                req = urllib.request.Request(self.url, headers={'Range': 'bytes=%d-%d' % (lo, hi), 'User-Agent': UA})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
                if len(data) != hi - lo + 1:
                    raise IOError('short read')
                break
            except Exception:
                if attempt == 5:
                    raise
                time.sleep(2 * (attempt + 1))
        self.bytes_fetched += len(data)
        for b in range(b0, b1 + 1):
            o = (b - b0) * self.BLOCK
            self.cache[b] = data[o:o + self.BLOCK]

    def prefetch(self, lo, hi):
        b0, b1 = lo // self.BLOCK, (hi - 1) // self.BLOCK
        missing = [b for b in range(b0, b1 + 1) if b not in self.cache]
        if missing:
            self._fetch(missing[0], missing[-1])

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        n = max(0, min(n, self.size - self.pos))
        if n == 0:
            return b''
        self.prefetch(self.pos, self.pos + n)
        out = bytearray()
        p, end = self.pos, self.pos + n
        while p < end:
            b = p // self.BLOCK
            blk = self.cache[b]
            o = p - b * self.BLOCK
            take = min(end - p, len(blk) - o)
            out += blk[o:o + take]
            p += take
        self.pos = end
        return bytes(out)

    def readinto(self, buf):
        d = self.read(len(buf))
        buf[:len(d)] = d
        return len(d)
