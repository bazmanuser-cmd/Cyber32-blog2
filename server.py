import http.server, socketserver, posixpath

class Handler(http.server.SimpleHTTPRequestHandler):
    def guess_type(self, path):
        base, ext = posixpath.splitext(path)
        if ext in ('.html', '.htm') or ext == '':
            return 'text/html; charset=utf-8'
        if ext == '.css':
            return 'text/css; charset=utf-8'
        if ext == '.js':
            return 'application/javascript; charset=utf-8'
        return super().guess_type(path)

PORT = 8000
with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Serving at http://localhost:{PORT}")
    httpd.serve_forever()
