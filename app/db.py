import sqlite3, json
from datetime import date

SCHEMA = """
CREATE TABLE IF NOT EXISTS deals(id TEXT PRIMARY KEY, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS rec_actions(id INTEGER PRIMARY KEY AUTOINCREMENT, deal_id TEXT, code TEXT,
  action TEXT, note TEXT, created TEXT);
CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY AUTOINCREMENT, company TEXT, site TEXT, region TEXT,
  segment TEXT, has_sales_dept TEXT, crm TEXT, long_cycle TEXT, contact_source TEXT, contact TEXT,
  status TEXT DEFAULT 'new', next_step TEXT, next_date TEXT, note TEXT, updated TEXT);
CREATE TABLE IF NOT EXISTS lead_events(id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id INTEGER, status TEXT, note TEXT, created TEXT);
"""
LEAD_STATUSES = ["new","qualified","rejected","contacted","replied","meeting","diagnostic_paid","lost"]

def connect(path="si.db"):
    c = sqlite3.connect(path, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    return c

def _ser(d): return json.dumps({k:(v.isoformat() if isinstance(v,date) else v) for k,v in d.items()}, ensure_ascii=False)
def _de(s):
    d=json.loads(s)
    for k in ("created","close_date","last_contact","stage_entered","next_action_date"):
        if d.get(k): d[k]=date.fromisoformat(d[k])
    return d

def save_deals(c, deals):
    with c:
        for d in deals:
            c.execute("INSERT OR REPLACE INTO deals(id,data) VALUES(?,?)",(d["id"],_ser(d)))
def load_deals(c): return [_de(r["data"]) for r in c.execute("SELECT data FROM deals ORDER BY id")]
def load_deal(c,i):
    r=c.execute("SELECT data FROM deals WHERE id=?",(i,)).fetchone(); return _de(r["data"]) if r else None

def log_action(c, deal_id, code, action, note=""):
    with c: c.execute("INSERT INTO rec_actions(deal_id,code,action,note,created) VALUES(?,?,?,?,?)",
        (deal_id,code,action,note,date.today().isoformat()))
def actions_for(c, deal_id): return c.execute("SELECT * FROM rec_actions WHERE deal_id=? ORDER BY id DESC",(deal_id,)).fetchall()

def add_lead(c, f):
    with c:
        cur=c.execute("INSERT INTO leads(company,site,region,segment,has_sales_dept,crm,long_cycle,contact_source,contact,note,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
          tuple(f.get(k,"") for k in ("company","site","region","segment","has_sales_dept","crm","long_cycle","contact_source","contact","note"))+(date.today().isoformat(),))
    return cur.lastrowid
def set_lead_status(c, lid, status, note="", next_step="", next_date=""):
    if status not in LEAD_STATUSES: raise ValueError("bad status")
    with c:
        c.execute("UPDATE leads SET status=?,next_step=?,next_date=?,updated=? WHERE id=?",(status,next_step,next_date,date.today().isoformat(),lid))
        c.execute("INSERT INTO lead_events(lead_id,status,note,created) VALUES(?,?,?,?)",(lid,status,note,date.today().isoformat()))
def leads(c): return c.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
def funnel(c):
    rows=c.execute("SELECT status,COUNT(*) n FROM leads GROUP BY status").fetchall()
    return {r["status"]:r["n"] for r in rows}
