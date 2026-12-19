import http.server, sys, os
OUT = sys.argv[1]
PAGE = b"""<!doctype html><title>recv</title><p id=s>waiting</p><script>
window.addEventListener('message', async e => {
  const {name, data} = e.data || {};
  if (!name) return;
  const r = await fetch('/' + name, {method: 'POST', body: data});
  document.getElementById('s').textContent += ' | ' + name + ' ' + (await r.text());
  e.source.postMessage({ack: name}, '*');
});
</script>"""
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header('Content-Type', 'text/html'); self.end_headers(); self.wfile.write(PAGE)
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(n)
        name = os.path.basename(self.path.strip('/')) or 'data.json'
        open(os.path.join(OUT, name), 'wb').write(data)
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
http.server.HTTPServer(('127.0.0.1', 8799), H).serve_forever()
