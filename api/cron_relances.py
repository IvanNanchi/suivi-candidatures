from http.server import BaseHTTPRequestHandler
from datetime import date
import json
import os
import resend
from supabase import create_client

supabase = create_client(
    os.environ.get("SUPABASE_URL", ""),
    os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
)
resend.api_key = os.environ.get("RESEND_API_KEY", "")


class handler(BaseHTTPRequestHandler):
    def _send_json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_GET(self):
        auth = self.headers.get("Authorization", "")
        if auth != f"Bearer {os.environ.get('CRON_SECRET', '')}":
            return self._send_json(401, {"error": "Non autorisé"})

        today = date.today().isoformat()

        res = (
            supabase.table("candidatures")
            .select("*")
            .is_("relance_effectuee", "null")
            .lte("relance_prevue", today)
            .execute()
        )
        candidatures = res.data or []

        if not candidatures:
            return self._send_json(200, {"message": "Aucune relance à envoyer."})

        items_html = []
        for c in candidatures:
            contact = f"Contact : {c['contact_nom']} ({c.get('contact_info') or ''})<br/>" if c.get("contact_nom") else ""
            lien = f"<a href='{c['lien']}'>Voir l'offre</a>" if c.get("lien") else ""
            items_html.append(
                f"<li style='margin-bottom:12px;'>"
                f"<strong>{c['entreprise']}</strong> — {c['poste']}<br/>"
                f"Statut : {c['statut']} | Prévu le : {c['relance_prevue']}<br/>"
                f"{contact}{lien}"
                f"</li>"
            )

        resend.Emails.send({
            "from": "Suivi Candidatures <onboarding@resend.dev>",
            "to": ["nanchiivan65@gmail.com"],
            "subject": f"🔔 {len(candidatures)} relance(s) à faire aujourd'hui",
            "html": f"<h2>Vos relances du {today}</h2><ul>{''.join(items_html)}</ul>",
        })

        self._send_json(200, {"sent": len(candidatures)})