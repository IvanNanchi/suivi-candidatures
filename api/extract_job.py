# extract_job.py
from http.server import BaseHTTPRequestHandler
import json
import re
from urllib.parse import urlparse, parse_qs
import requests
from bs4 import BeautifulSoup


class handler(BaseHTTPRequestHandler):
    def _send_json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        url = query.get("url", [None])[0]
        if not url:
            return self._send_json(400, {"error": "URL manquante"})

        try:
            parsed = urlparse(url)
            host = parsed.netloc.lower().replace("www.", "")

            # Détection de la source
            if "linkedin" in host:
                source = "Linkedin"
            elif "indeed" in host:
                source = "Indeed"
            elif "welcometothejungle" in host:
                source = "Welcome to the jungle"
            elif "hellowork" in host:
                source = "Hello work"
            elif "glassdoor" in host:
                source = "GlassDoor"
            elif "jobteaser" in host:
                source = "JobTeaser"
            else:
                source = host.split(".")[0].capitalize()

            entreprise = ""
            poste = ""

            # 1. Extraction depuis la structure de l'URL
            parts = [p for p in parsed.path.split("/") if p]
            if "welcometothejungle" in host:
                if "companies" in parts:
                    idx = parts.index("companies")
                    if idx + 1 < len(parts):
                        entreprise = parts[idx + 1].replace("-", " ").title()
                if "jobs" in parts:
                    idx = parts.index("jobs")
                    if idx + 1 < len(parts):
                        poste = parts[idx + 1].split("_")[0].replace("-", " ").capitalize()

            # 2. Lecture HTML avec BeautifulSoup
            try:
                resp = requests.get(
                    url,
                    headers={"User-Agent": "Mozilla/5.0 (compatible; JobTracker/1.0)"},
                    timeout=4
                )
                if resp.ok:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    og_title = soup.find("meta", property="og:title")
                    raw_title = (
                        og_title["content"].strip()
                        if og_title and og_title.get("content")
                        else (soup.title.string.strip() if soup.title and soup.title.string else "")
                    )
                    if raw_title and not poste:
                        clean = raw_title.split("|")[0].strip()
                        segments = re.split(r"\s[-–—]\s", clean)
                        poste = segments[0].strip()
                        if not entreprise and len(segments) > 1:
                            entreprise = segments[1].strip()
            except Exception:
                pass

            self._send_json(200, {
                "source": source,
                "entreprise": entreprise,
                "poste": poste
            })
        except Exception:
            self._send_json(400, {"error": "URL invalide"})