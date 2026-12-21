"""Jarvis: a local multi-agent assistant on Ollama. Python standard library only.

Each task is shown to every agent in agents.json; each votes 0-10 on how well it fits.
The highest vote does the task, then a checker reviews the answer.
Tasks are stored in SQLite; the dashboard (dashboard.html) shows them and heat maps.

Run:  py jarvis.py --data C:\\Users\\User\\jarvis      (run.bat does this)
"""
import argparse
import json
import queue
import re
import sqlite3
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "agents.json").read_text(encoding="utf-8"))
OLLAMA = CONFIG["ollama"].rstrip("/")
MODEL = CONFIG["model"]

VOTE_SCHEMA = {
    "type": "object",
    "properties": {"score": {"type": "integer"}, "reason": {"type": "string"}},
    "required": ["score", "reason"],
}
CHECK_SCHEMA = {
    "type": "object",
    "properties": {"ok": {"type": "boolean"}, "note": {"type": "string"}},
    "required": ["ok", "note"],
}

jobs: "queue.Queue[int]" = queue.Queue()
db_lock = threading.Lock()
DB: sqlite3.Connection


# ---------- storage ----------

def open_db(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute(
        """CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            created TEXT NOT NULL,
            text TEXT NOT NULL,
            status TEXT NOT NULL,
            agent TEXT,
            votes TEXT,
            answer TEXT,
            check_ok INTEGER,
            check_note TEXT,
            seconds REAL,
            error TEXT
        )"""
    )
    con.commit()
    return con


def update(task_id: int, **fields) -> None:
    cols = ", ".join(f"{k} = ?" for k in fields)
    with db_lock:
        DB.execute(f"UPDATE tasks SET {cols} WHERE id = ?", (*fields.values(), task_id))
        DB.commit()


def add_task(text: str) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    with db_lock:
        cur = DB.execute("INSERT INTO tasks (created, text, status) VALUES (?, ?, 'queued')", (now, text))
        DB.commit()
        task_id = cur.lastrowid
    jobs.put(task_id)
    return task_id


# ---------- Ollama ----------

def chat(system: str, user: str, fmt=None, num_predict=None, temperature=0.7) -> str:
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "stream": False,
        "think": False,
        "keep_alive": "30m",
        "options": {"temperature": temperature},
    }
    if fmt:
        body["format"] = fmt
    if num_predict:
        body["options"]["num_predict"] = num_predict
    try:
        out = _post("/api/chat", body)
    except urllib.error.HTTPError as e:
        if e.code != 400:
            raise
        body.pop("think")  # models without a thinking mode reject the flag
        out = _post("/api/chat", body)
    text = out["message"]["content"]
    return re.sub(r"<think>.*?</think>\s*", "", text, flags=re.S).strip()


def _post(path: str, body: dict) -> dict:
    req = urllib.request.Request(
        OLLAMA + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.loads(r.read())


def ollama_ok() -> bool:
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=3) as r:
            names = [m["name"] for m in json.loads(r.read()).get("models", [])]
        return any(n == MODEL or n.split(":")[0] == MODEL for n in names)
    except Exception:
        return False


def context() -> str:
    return f"Today is {datetime.now():%A %Y-%m-%d %H:%M}. Answer in the language the task is written in."


# ---------- the agents ----------

def vote(agent: dict, task: str) -> dict:
    others = "\n".join(f"- {a['name']}: {a['role']}" for a in CONFIG["agents"] if a["name"] != agent["name"])
    system = (
        f"You are '{agent['name']}', an agent whose job is: {agent['role']}.\n"
        f"These other agents also bid for every task:\n{others}\n"
        "Rate from 0 to 10 how much better YOU fit this task than the others. "
        "Give 8-10 only if you are clearly the best of all agents, 4-7 if another agent fits about as well, "
        "0-3 if another agent fits better. Be honest: the best agent should do the job, not you. "
        "Reply in JSON with score and a reason of at most 12 words."
    )
    try:
        raw = chat(system, task, fmt=VOTE_SCHEMA, num_predict=80, temperature=0.2)
        data = json.loads(raw)
        score = max(0, min(10, int(data.get("score", 0))))
        return {"agent": agent["name"], "score": score, "reason": str(data.get("reason", ""))[:200]}
    except Exception as e:  # one bad vote must not stop the task
        return {"agent": agent["name"], "score": 0, "reason": f"vote failed: {e}"[:200]}


def run_task(task_id: int) -> None:
    with db_lock:
        row = DB.execute("SELECT text FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        return
    task = row["text"]
    start = time.time()
    try:
        update(task_id, status="voting", error=None)
        votes = []
        for agent in CONFIG["agents"]:
            votes.append(vote(agent, task))
            update(task_id, votes=json.dumps(votes))
        # Highest score wins; on a tie the agent listed first in agents.json wins.
        best = max(votes, key=lambda v: v["score"])
        if best["score"] == 0:
            best = votes[0]
        agent = next(a for a in CONFIG["agents"] if a["name"] == best["agent"])

        update(task_id, status="working", agent=agent["name"])
        answer = chat(agent["prompt"] + " " + context(), task)
        update(task_id, answer=answer)

        if CONFIG.get("check", True):
            update(task_id, status="checking")
            try:
                raw = chat(
                    CONFIG["checker"],
                    f"TASK:\n{task}\n\nANSWER from '{agent['name']}':\n{answer}",
                    fmt=CHECK_SCHEMA, num_predict=100, temperature=0.1,
                )
                data = json.loads(raw)
                update(task_id, check_ok=1 if data.get("ok") else 0, check_note=str(data.get("note", ""))[:300])
            except Exception as e:
                update(task_id, check_note=f"check failed: {e}"[:300])

        update(task_id, status="done", seconds=round(time.time() - start, 1))
    except Exception as e:
        update(task_id, status="failed", error=str(e)[:500], seconds=round(time.time() - start, 1))


def worker() -> None:
    while True:
        task_id = jobs.get()
        run_task(task_id)


# ---------- dashboard data ----------

def dashboard_data() -> dict:
    with db_lock:
        rows = [dict(r) for r in DB.execute("SELECT * FROM tasks ORDER BY id DESC LIMIT 300")]
        all_rows = DB.execute("SELECT created, agent FROM tasks").fetchall()

    today = date.today()
    first = today - timedelta(days=7 * 26 - 1)
    first -= timedelta(days=first.weekday())  # start on a Monday
    daily = {(first + timedelta(days=i)).isoformat(): 0 for i in range((today - first).days + 1)}
    weekhour = [[0] * 24 for _ in range(7)]
    agents = {a["name"]: 0 for a in CONFIG["agents"]}
    for r in all_rows:
        dt = datetime.fromisoformat(r["created"])
        day = dt.date().isoformat()
        if day in daily:
            daily[day] += 1
        weekhour[dt.weekday()][dt.hour] += 1
        if r["agent"]:
            agents[r["agent"]] = agents.get(r["agent"], 0) + 1

    for r in rows:
        r["votes"] = json.loads(r["votes"]) if r["votes"] else []
    return {
        "model": MODEL,
        "ollama": ollama_ok(),
        "queued": jobs.qsize(),
        "tasks": rows,
        "daily": [{"date": d, "count": c} for d, c in daily.items()],
        "weekhour": weekhour,
        "agents": agents,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj) -> None:
        self._send(code, json.dumps(obj).encode(), "application/json; charset=utf-8")

    def _local(self) -> bool:
        # Only this PC's browser, opened at 127.0.0.1 or localhost (blocks other websites and DNS tricks).
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self._local():
            return self._json(403, {"error": "forbidden"})
        if self.path in ("/", "/index.html"):
            self._send(200, (HERE / "dashboard.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/data":
            self._json(200, dashboard_data())
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if not self._local() or not (self.headers.get("Content-Type") or "").startswith("application/json"):
            return self._json(403, {"error": "forbidden"})  # JSON-only stops plain cross-site form posts
        if self.path != "/api/task":
            return self._json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            text = str(json.loads(self.rfile.read(length) or b"{}").get("text", "")).strip()
        except (ValueError, json.JSONDecodeError):
            return self._json(400, {"error": "bad request"})
        if not text:
            return self._json(400, {"error": "empty task"})
        self._json(200, {"id": add_task(text[:8000])})

    def log_message(self, fmt, *args):  # keep the window quiet
        pass


def main() -> None:
    global DB
    p = argparse.ArgumentParser(description="Jarvis local assistant")
    p.add_argument("--data", default=str(HERE), help="folder for jarvis.db")
    p.add_argument("--port", type=int, default=CONFIG.get("port", 8765))
    p.add_argument("--no-browser", action="store_true")
    args = p.parse_args()

    data_dir = Path(args.data)
    data_dir.mkdir(parents=True, exist_ok=True)
    DB = open_db(data_dir / "jarvis.db")
    with db_lock:  # resume tasks that were cut off by a restart
        for r in DB.execute("SELECT id FROM tasks WHERE status NOT IN ('done', 'failed') ORDER BY id"):
            jobs.put(r["id"])

    threading.Thread(target=worker, daemon=True).start()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Jarvis is running: {url}")
    print(f"Model: {MODEL}   Ollama ready: {ollama_ok()}   Data: {data_dir / 'jarvis.db'}")
    print("Close this window to stop Jarvis.")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
