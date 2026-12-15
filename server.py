from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


class RangeRequestHandler(SimpleHTTPRequestHandler):
    range_length = None

    def send_head(self):
        self.range_length = None
        range_header = self.headers.get("Range")
        if not range_header or "," in range_header:
            return super().send_head()

        path = Path(self.translate_path(unquote(urlsplit(self.path).path)))
        if not path.is_file():
            return super().send_head()

        size = path.stat().st_size
        try:
            unit, value = range_header.split("=", 1)
            if unit.strip() != "bytes":
                raise ValueError
            start_text, end_text = value.split("-", 1)
            if start_text:
                start = int(start_text)
                end = int(end_text) if end_text else size - 1
            else:
                suffix_length = int(end_text)
                start = max(0, size - suffix_length)
                end = size - 1
            if start < 0 or start >= size or end < start:
                raise ValueError
            end = min(end, size - 1)
        except ValueError:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.end_headers()
            return None

        self.range_length = end - start + 1
        file_handle = path.open("rb")
        file_handle.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(self.range_length))
        self.send_header("Last-Modified", self.date_time_string(path.stat().st_mtime))
        self.end_headers()
        return file_handle

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        requested_path = urlsplit(self.path).path.lower()
        if requested_path == "/" or requested_path.endswith(".html"):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def copyfile(self, source, outputfile):
        try:
            if self.range_length is None:
                return super().copyfile(source, outputfile)
            remaining = self.range_length
            while remaining:
                chunk = source.read(min(64 * 1024, remaining))
                if not chunk:
                    break
                outputfile.write(chunk)
                remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 5000), RangeRequestHandler).serve_forever()
