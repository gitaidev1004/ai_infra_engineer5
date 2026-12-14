"""장애 이력을 SQLite 에 쌓고 통계를 내는 모듈."""
import os, sqlite3
from datetime import datetime
DB_PATH = os.getenv("AIOPS_DB", "ch06/04_aiops/data/incidents.db")
SCHEMA = """
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket TEXT NOT NULL UNIQUE, opened_at TEXT NOT NULL,
    closed_at TEXT, code TEXT NOT NULL, name TEXT, severity TEXT,
    value REAL, detail TEXT, action TEXT, status TEXT, message TEXT,
    human INTEGER DEFAULT 0);
CREATE INDEX IF NOT EXISTS idx_code ON incidents(code);
"""
def now(): return datetime.now().isoformat(timespec="seconds")
class Store:
    def __init__(self, path=DB_PATH):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.con = sqlite3.connect(path)
        self.con.row_factory = sqlite3.Row   # 열 이름으로 꺼내기
        self.con.executescript(SCHEMA); self.con.commit()
    def open_incident(self, code, name, severity, value, detail):
        """장애를 열고 INC-YYYYMMDD-NNNN 사건 번호를 돌려준다."""
        day = datetime.now().strftime("%Y%m%d")
        n = self.con.execute("SELECT COUNT(*) FROM incidents"
                             " WHERE ticket LIKE ?", (f"INC-{day}-%",)).fetchone()[0]
        ticket = f"INC-{day}-{n + 1:04d}"
        self.con.execute("INSERT INTO incidents (ticket, opened_at, code, name,"
                         " severity, value, detail) VALUES (?,?,?,?,?,?,?)",
                         (ticket, now(), code, name, severity, float(value), detail))
        self.con.commit()
        return ticket
    def close_incident(self, ticket, action, status, message, human=False):
        """조치 결과를 적고 장애를 닫는다."""
        self.con.execute("UPDATE incidents SET closed_at=?, action=?, status=?,"
                         " message=?, human=? WHERE ticket=?",
                         (now(), action, status, message[:300],
                          1 if human else 0, ticket))
        self.con.commit()
    def stats(self, days=7):
        """건수 · 자동 복구율 · 증상별 분포를 돌려준다."""
        rows = self.con.execute("SELECT code, status, human FROM incidents"
                                " WHERE opened_at >= datetime('now', ?)",
                                (f"-{days} days",)).fetchall()
        if not rows:
            return {"total": 0}
        auto = sum(1 for r in rows
                   if r["status"] == "recovered" and not r["human"])
        by_code = {}
        for r in rows:
            by_code[r["code"]] = by_code.get(r["code"], 0) + 1
        return {"total": len(rows), "auto": auto, "by_code": by_code,
                "auto_rate": round(auto / len(rows) * 100, 1)}
    def close(self): self.con.close()
if __name__ == "__main__":
    s = Store("ch06/04_aiops/data/demo.db")
    t = s.open_incident("SYM-C", "응답 지연", "P2", 2.46, "임계치,Z점수")
    s.close_incident(t, "scale_up", "recovered", "증설 2 -> 3 성공")
    t2 = s.open_incident("SYM-B", "반복 재시작", "P2", 5.0, "임계치")
    s.close_incident(t2, "escalate", "escalated", "사람 확인", human=True)
    i = s.stats()
    print(f"최근 7일 장애 {i['total']}건, 자동 복구 "
          f"{i['auto']}건 ({i['auto_rate']}%)")
    print("증상별:", i["by_code"]); s.close()
