from http.server import BaseHTTPRequestHandler
import json
import os
from urllib.parse import urlparse, parse_qs
from supabase import create_client

raw_url = os.environ.get("SUPABASE_URL", "").strip()
# Retire automatiquement /rest/v1 et les slashs finaux
SUPABASE_URL = raw_url.split("/rest/v1")[0].rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


class handler(BaseHTTPRequestHandler):
    def _send_json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_GET(self):
        try:
            res = supabase.table("candidatures").select("*").order("date_depot", desc=True).execute()
            self._send_json(200, res.data)
        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
            res = supabase.table("candidatures").insert(body).execute()
            self._send_json(201, res.data[0] if res.data else {})
        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def do_PUT(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
            item_id = body.pop("id", None)
            if not item_id:
                return self._send_json(400, {"error": "id manquant"})
            res = supabase.table("candidatures").update(body).eq("id", item_id).execute()
            self._send_json(200, res.data[0] if res.data else {})
        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def do_DELETE(self):
        try:
            query = parse_qs(urlparse(self.path).query)
            item_id = query.get("id", [None])[0]
            if not item_id:
                return self._send_json(400, {"error": "id manquant"})
            supabase.table("candidatures").delete().eq("id", item_id).execute()
            self._send_json(200, {"deleted": True})
        except Exception as e:
            self._send_json(500, {"error": str(e)})