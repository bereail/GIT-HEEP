"""Receptor local: recibe {"nombre": "...", "data": "data:image/png;base64,..."} y lo guarda en la carpeta de salida."""
import base64, json, os, re, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
SALIDA = sys.argv[1]
class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Private-Network", "true")
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        nombre = re.sub(r"[^a-zA-Z0-9_.-]", "_", d["nombre"])[:80]
        datos = base64.b64decode(d["data"].split(",", 1)[1])
        open(os.path.join(SALIDA, nombre), "wb").write(datos)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b"ok")
        print("guardado", nombre, len(datos), flush=True)
HTTPServer(("127.0.0.1", 8765), H).serve_forever()
