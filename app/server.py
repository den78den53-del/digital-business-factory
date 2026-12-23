"""Веб-слой без внешних зависимостей: python -m app.server  ->  http://127.0.0.1:8000"""
import html, sys, urllib.parse
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import db
from .importer import parse_csv
from .rules import evaluate_deal, deal_score
from .summary import build_dashboard
from .letters import draft_letter

E = html.escape
PRIO_RU = {"high":"высокий","medium":"средний","low":"низкий"}
STATUS_RU = {"new":"новая","qualified":"подходит","rejected":"не подходит","contacted":"написали","replied":"ответили",
             "meeting":"разговор","diagnostic_paid":"диагностика оплачена","lost":"отказ"}

def page(title, body):
    nav = "".join(f'<a href="{h}">{t}</a>' for h,t in [("/","Обзор"),("/deals","Сделки"),("/upload","Импорт"),("/leads","Охота за клиентами")])
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><style>
body{{font-family:system-ui,Arial;margin:0;background:#f5f6f8;color:#1c2330}}
nav{{background:#1c2330;padding:12px 24px}}nav a{{color:#fff;margin-right:20px;text-decoration:none}}
main{{max-width:1100px;margin:24px auto;padding:0 16px}}
.cards{{display:flex;gap:12px;flex-wrap:wrap}}.card{{background:#fff;padding:14px 18px;border-radius:8px;min-width:150px}}
.card b{{display:block;font-size:22px}}table{{width:100%;border-collapse:collapse;background:#fff}}
td,th{{padding:8px 10px;border-bottom:1px solid #e5e7eb;text-align:left;font-size:14px}}
.high{{color:#b42318;font-weight:600}}.medium{{color:#b54708}}.low{{color:#667085}}
.box{{background:#fff;padding:14px;border-radius:8px;margin:12px 0}}
textarea,input,select{{width:100%;padding:6px;box-sizing:border-box;margin:3px 0}}button{{padding:7px 14px;cursor:pointer}}
.warn{{background:#fff4e5;padding:10px;border-radius:8px}}
</style></head><body><nav>{nav}</nav><main>{body}</main></body></html>"""

def money(x): return f"{x:,.0f} ₽".replace(",", " ")

class App(BaseHTTPRequestHandler):
    conn = None
    def log_message(self,*a): pass
    def _send(self, body, code=200, loc=None):
        if loc: self.send_response(303); self.send_header("Location",loc); self.end_headers(); return
        b=body.encode(); self.send_response(code); self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def _form(self):
        n=int(self.headers.get("Content-Length") or 0)
        return {k:v[0] for k,v in urllib.parse.parse_qs(self.rfile.read(n).decode("utf-8")).items()}

    def do_GET(self):
        u=urllib.parse.urlparse(self.path); p=u.path
        try:
            if p=="/": return self._send(self.dashboard())
            if p=="/deals": return self._send(self.deals_list())
            if p.startswith("/deal/"): return self._send(self.deal_card(urllib.parse.unquote(p[6:])))
            if p=="/upload": return self._send(self.upload_form())
            if p=="/leads": return self._send(self.leads_page())
            self._send(page("404","<h1>Не найдено</h1>"),404)
        except Exception as e: self._send(page("Ошибка",f"<h1>Ошибка</h1><pre>{E(repr(e))}</pre>"),500)

    def do_POST(self):
        f=self._form(); p=self.path
        try:
            if p=="/upload":
                deals,errs=parse_csv(f.get("csv",""))
                db.save_deals(self.conn,deals)
                return self._send(self.upload_form(f"Загружено сделок: {len(deals)}. Ошибок: {len(errs)}.", errs))
            if p=="/action":
                db.log_action(self.conn,f["deal_id"],f["code"],f["action"],f.get("note",""))
                return self._send("",loc="/deal/"+urllib.parse.quote(f["deal_id"]))
            if p=="/leads/add":
                if f.get("company","").strip(): db.add_lead(self.conn,f)
                return self._send("",loc="/leads")
            if p=="/leads/status":
                db.set_lead_status(self.conn,int(f["id"]),f["status"],f.get("note",""),f.get("next_step",""),f.get("next_date",""))
                return self._send("",loc="/leads")
            self._send(page("404","Не найдено"),404)
        except Exception as e: self._send(page("Ошибка",f"<pre>{E(repr(e))}</pre>"),500)

    def dashboard(self):
        deals=db.load_deals(self.conn)
        if not deals: return page("Обзор","<h1>Обзор</h1><p>Данных нет. <a href='/upload'>Загрузите CSV</a>.</p>")
        r=build_dashboard(deals,date.today())
        cards="".join(f"<div class='card'>{t}<b>{v}</b></div>" for t,v in [("Активные сделки",r["active"]),("Воронка",money(r["pipeline"])),
            ("Средний чек",money(r["avg"])),("Сделок с риском",r["risky_count"]),("Сумма под риском",money(r["risky_amount"]))])
        rows="".join(f"<tr><td><a href='/deal/{E(urllib.parse.quote(d['id']))}'>{E(d['company'])}</a></td><td>{E(d['manager'])}</td><td>{money(d['amount'])}</td><td>{score}</td><td>{E('; '.join(s.title for s in sig[:2]))}</td></tr>" for score,d,sig in r["top"])
        mg="".join(f"<tr><td>{E(m)}</td><td>{v['deals']}</td><td>{money(v['amount'])}</td><td>{v['risky']}</td></tr>" for m,v in sorted(r["by_manager"].items()))
        return page("Обзор",f"<h1>Обзор</h1><div class='cards'>{cards}</div><h2>Требуют внимания</h2><table><tr><th>Компания</th><th>Менеджер</th><th>Сумма</th><th>Баллы</th><th>Сигналы</th></tr>{rows}</table><h2>По менеджерам</h2><table><tr><th>Менеджер</th><th>Сделок</th><th>Сумма</th><th>С риском</th></tr>{mg}</table>")

    def deals_list(self):
        rows=""
        for d in db.load_deals(self.conn):
            sig=evaluate_deal(d,date.today())
            rows+=f"<tr><td><a href='/deal/{E(urllib.parse.quote(d['id']))}'>{E(d['company'])}</a></td><td>{E(d['stage'])}</td><td>{E(d['manager'])}</td><td>{money(d['amount'])}</td><td>{deal_score(sig)}</td></tr>"
        return page("Сделки",f"<h1>Сделки</h1><table><tr><th>Компания</th><th>Этап</th><th>Менеджер</th><th>Сумма</th><th>Баллы риска</th></tr>{rows}</table>")

    def deal_card(self,i):
        d=db.load_deal(self.conn,i)
        if not d: return page("Нет","<h1>Сделка не найдена</h1>")
        sig=evaluate_deal(d,date.today())
        info="".join(f"<tr><th>{k}</th><td>{E(str(v) if v not in (None,'') else '— нет данных')}</td></tr>" for k,v in
          [("Компания",d["company"]),("Контакт",d["contact"]),("Сумма",money(d["amount"])),("Этап",d["stage"]),("Менеджер",d["manager"]),
           ("Последний контакт",d["last_contact"]),("Следующее действие",d["next_action_date"]),("Плановое закрытие",d["close_date"])])
        blocks=""
        for s in sig:
            facts="".join(f"<li>{E(x)}</li>" for x in s.facts)
            blocks+=f"""<div class='box'><b class='{s.priority}'>{E(s.title)}</b> · приоритет: {PRIO_RU[s.priority]} · уверенность: {E(s.confidence)}<ul>{facts}</ul>
<p>Возможное последствие: {E(s.consequence)}<br>Рекомендация: {E(s.action)}</p>
<form method=post action=/action><input type=hidden name=deal_id value="{E(d['id'])}"><input type=hidden name=code value="{s.code}">
<input name=note placeholder="комментарий"><button name=action value=accepted>Принять</button> <button name=action value=rejected>Отклонить</button> <button name=action value=done>Выполнено</button></form>
<details><summary>Черновик письма</summary><pre>{E(draft_letter(d,s.code))}</pre></details></div>"""
        hist="".join(f"<tr><td>{E(a['created'])}</td><td>{E(a['code'])}</td><td>{E(a['action'])}</td><td>{E(a['note'] or '')}</td></tr>" for a in db.actions_for(self.conn,d["id"]))
        return page(d["company"],f"<h1>{E(d['company'])}</h1><table>{info}</table><h2>Сигналы</h2>{blocks or '<p>Сигналов нет.</p>'}<h2>Журнал решений</h2><table>{hist}</table>")

    def upload_form(self,msg="",errs=()):
        e="".join(f"<li>{E(x)}</li>" for x in errs[:30])
        return page("Импорт",f"""<h1>Импорт сделок (CSV)</h1>{f'<div class=warn>{E(msg)}</div>' if msg else ''}<ul>{e}</ul>
<p>Обязательные колонки: id, company, amount, stage, manager. Даты: ГГГГ-ММ-ДД или ДД.ММ.ГГГГ. Не загружайте реальные данные без согласованных правил обработки.</p>
<form method=post action=/upload><input type=file id=f accept=.csv><textarea name=csv id=t rows=12></textarea><button>Загрузить</button></form>
<script>document.getElementById('f').onchange=e=>{{const r=new FileReader();r.onload=x=>document.getElementById('t').value=x.target.result;r.readAsText(e.target.files[0],'utf-8')}}</script>""")

    def leads_page(self):
        fn=db.funnel(self.conn)
        cards="".join(f"<div class='card'>{STATUS_RU[s]}<b>{fn.get(s,0)}</b></div>" for s in db.LEAD_STATUSES)
        opts="".join(f"<option value={s}>{STATUS_RU[s]}</option>" for s in db.LEAD_STATUSES)
        rows="".join(f"""<tr><td>{E(l['company'])}<br><small>{E(l['site'] or '')}</small></td><td>{E(l['segment'] or '')}</td><td>{E(l['crm'] or '')}</td>
<td>{E(l['contact'] or '')}<br><small>источник: {E(l['contact_source'] or '—')}</small></td><td>{STATUS_RU[l['status']]}</td>
<td><form method=post action=/leads/status><input type=hidden name=id value={l['id']}><select name=status>{opts}</select>
<input name=note placeholder="итог / причина отказа"><input name=next_step placeholder="следующий шаг"><input name=next_date type=date><button>OK</button></form></td></tr>""" for l in db.leads(self.conn))
        return page("Охота",f"""<h1>Охота за клиентами</h1><div class=warn>Сообщения отправляются только вручную. Контакты — только из публичных источников и личных знакомств, с указанием источника.</div>
<div class=cards>{cards}</div><div class=box><h3>Добавить компанию</h3><form method=post action=/leads/add>
<input name=company placeholder="Название"><input name=site placeholder="Сайт"><input name=region placeholder="Регион">
<input name=segment placeholder="Сегмент (интегратор, поставщик...)"><input name=has_sales_dept placeholder="Есть отдел продаж? (да/нет/?)">
<input name=crm placeholder="CRM (если известна)"><input name=long_cycle placeholder="Длинный цикл? (да/нет/?)">
<input name=contact placeholder="Контакт (ФИО, должность)"><input name=contact_source placeholder="Источник контакта (сайт, знакомый...)"><input name=note placeholder="Заметка"><button>Добавить</button></form></div>
<table><tr><th>Компания</th><th>Сегмент</th><th>CRM</th><th>Контакт</th><th>Статус</th><th>Обновить</th></tr>{rows}</table>""")

def run(port=8000, path="si.db"):
    App.conn=db.connect(path)
    srv=ThreadingHTTPServer(("127.0.0.1",port),App); print(f"http://127.0.0.1:{port}"); srv.serve_forever()
if __name__=="__main__": run()
