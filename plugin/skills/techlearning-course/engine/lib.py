"""Helpers: Opigno MCP client (TECH Learning connector) and Pexels image search.

Configuration comes from environment variables, or a `.env` file in the course folder
(the folder that holds your course file) or the current folder:

  TECH_LEARNING_URL    MCP endpoint of the site, e.g. https://myugc.tech/mcp
  TECH_LEARNING_TOKEN  bearer token from the site's "Connect Claude" page
  PEXELS_API_KEY       free key from https://www.pexels.com/api/
"""
import json, os, shutil, subprocess, urllib.parse, urllib.request

ENGINE = os.path.dirname(os.path.abspath(__file__))
COURSE_DIR = os.environ.get("COURSE_DIR", os.getcwd())


def _env(name, default=""):
    if os.environ.get(name):
        return os.environ[name]
    for d in (COURSE_DIR, os.getcwd()):
        path = os.path.join(d, ".env")
        if os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                if line.strip().startswith(name + "="):
                    return line.split("=", 1)[1].strip().strip('"')
    return default


def mcp(tool, args=None):
    url = _env("TECH_LEARNING_URL", "https://myugc.tech/mcp")
    token = _env("TECH_LEARNING_TOKEN")
    if not token:
        raise SystemExit("TECH_LEARNING_TOKEN is not set (env var or .env in the course folder).")
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": tool, "arguments": args or {}}}).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=180) as r:
        raw = r.read().decode()
    if raw.lstrip().startswith("event:") or raw.lstrip().startswith("data:"):  # SSE framing
        raw = "".join(l[5:] for l in raw.splitlines() if l.startswith("data:"))
    d = json.loads(raw)
    if "error" in d:
        raise RuntimeError(d["error"])
    res = d["result"]
    text = "\n".join(c.get("text", "") for c in res.get("content", []))
    if res.get("isError"):
        raise RuntimeError(f"{tool} failed: {text}")
    try:
        return json.loads(text)
    except ValueError:
        return text


def _cache_path():
    return os.path.join(COURSE_DIR, "images.json")


FALLBACK = {"url": "https://images.pexels.com/photos/3184465/pexels-photo-3184465.jpeg?auto=compress&cs=tinysrgb&h=650&w=940",
            "by": "fauxels", "link": "https://www.pexels.com/photo/3184465/"}


def pexels(query):
    """Return {url, by, link} for the best landscape photo, cached in <course>/images.json."""
    path = _cache_path()
    cache = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    if query not in cache:
        key = _env("PEXELS_API_KEY")
        if not key:
            return FALLBACK
        url = "https://api.pexels.com/v1/search?" + urllib.parse.urlencode(
            {"query": query, "per_page": 5, "orientation": "landscape"})
        if shutil.which("curl"):  # curl uses the OS certificate store (Python's ssl can fail on Windows)
            out = subprocess.run(["curl", "-s", "-H", "Authorization: " + key, url], capture_output=True, check=True).stdout
        else:
            out = urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": key}), timeout=60).read()
        photos = json.loads(out).get("photos") or []
        if not photos:
            return FALLBACK
        p = photos[0]
        cache[query] = {"url": p["src"]["landscape"], "by": p["photographer"], "link": p["url"]}
        json.dump(cache, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return cache[query]
