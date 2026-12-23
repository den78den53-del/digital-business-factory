import threading, urllib.request, urllib.parse, http.client, time
from http.server import ThreadingHTTPServer
from app import db
from app.server import App

def start(tmp_path):
    App.conn=db.connect(str(tmp_path/"t.db"))
    srv=ThreadingHTTPServer(("127.0.0.1",0),App); threading.Thread(target=srv.serve_forever,daemon=True).start()
    return srv, srv.server_address[1]

def post(port,path,data):
    c=http.client.HTTPConnection("127.0.0.1",port); body=urllib.parse.urlencode(data)
    c.request("POST",path,body,{"Content-Type":"application/x-www-form-urlencoded"}); r=c.getresponse(); out=r.read().decode(); return r.status,out
def get(port,path): return urllib.request.urlopen(f"http://127.0.0.1:{port}{path}").read().decode()

def test_full_flow(tmp_path):
    srv,port=start(tmp_path)
    csv=open("data/demo_deals.csv",encoding="utf-8").read()
    st,out=post(port,"/upload",{"csv":csv}); assert "Загружено сделок: 60" in out
    assert "Сделок с риском" in get(port,"/")
    assert "ООО Демо-1" in get(port,"/deals")
    card=get(port,"/deal/D001"); assert "ООО Демо-1" in card
    post(port,"/action",{"deal_id":"D001","code":"NO_CONTACT","action":"accepted","note":"ок"})
    assert "accepted" in get(port,"/deal/D001")
    post(port,"/leads/add",{"company":"Тест-Интегратор","segment":"интегратор","contact_source":"знакомый"})
    assert "Тест-Интегратор" in get(port,"/leads")
    post(port,"/leads/status",{"id":"1","status":"meeting","note":"созвон"})
    assert "разговор" in get(port,"/leads")
    srv.shutdown()

def test_persistence(tmp_path):
    c=db.connect(str(tmp_path/"p.db")); db.add_lead(c,{"company":"X"}); c.close()
    assert len(db.leads(db.connect(str(tmp_path/"p.db"))))==1

def test_bad_csv_no_crash(tmp_path):
    srv,port=start(tmp_path)
    st,out=post(port,"/upload",{"csv":"id;company\n1;A\n"}); assert "обязательных" in out
    srv.shutdown()
