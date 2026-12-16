from http.server import BaseHTTPRequestHandler
import base64, datetime, json, os, re, urllib.parse, urllib.request

def ime_radnje(url):
    m = re.search(r"https?://(?:www\.)?([^/]+)", str(url or ""))
    if m:
        dom = m.group(1).split(".")[0]
        return dom.upper() if len(dom) <= 4 else dom.capitalize()
    return "Ostalo"

def upisi_klik(gh_token, repo, radnja, url):
    if not (gh_token and repo):
        return
    api_url = "https://api." + f"github.com/repos/{repo}/contents/klikovi_statistika.json"
    headers = {"Authorization": f"token {gh_token}", "Accept": "application/vnd.github.v3+json", "User-Agent": "RadarClicks"}
    try:
        req = urllib.request.Request(api_url, headers=headers)
        res = json.loads(urllib.request.urlopen(req, timeout=4).read().decode("utf-8"))
        sha = res["sha"]
        st = json.loads(base64.b64decode(res["content"]).decode("utf-8"))
    except Exception:
        sha = None
        st = {"ukupno": 0, "po_radnji": {}, "po_danu": {}}

    danas = datetime.date.today().isoformat()
    st["ukupno"] = int(st.get("ukupno", 0)) + 1
    st.setdefault("po_radnji", {})[radnja] = int(st.get("po_radnji", {}).get(radnja, 0)) + 1
    st.setdefault("po_danu", {})[danas] = int(st.get("po_danu", {}).get(danas, 0)) + 1

    body = {"message": f"Klik: {radnja}", "content": base64.b64encode(json.dumps(st, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")}
    if sha:
        body["sha"] = sha
    try:
        req2 = urllib.request.Request(api_url, data=json.dumps(body).encode("utf-8"), headers=headers, method="PUT")
        urllib.request.urlopen(req2, timeout=4)
    except Exception:
        pass

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        target = (qs.get("u") or [""])[0].strip()
        radnja = (qs.get("s") or [""])[0].strip() or ime_radnje(target)
        if not target.startswith("http"):
            target = "https://t.me"

        gh_token = os.environ.get("GH_TOKEN") or ""
        repo = os.environ.get("GH_REPO") or "radarpopusta1/Radar-popusta"
        try:
            upisi_klik(gh_token, repo, radnja, target)
        except Exception:
            pass

        self.send_response(302)
        self.send_header("Location", target)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
