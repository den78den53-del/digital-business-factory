import csv, io
from datetime import date, datetime

REQUIRED = ["id", "company", "amount", "stage", "manager"]
ALIASES = {
 "id":["id","ид","id сделки","номер"],"company":["company","компания","клиент"],
 "amount":["amount","сумма","бюджет"],"stage":["stage","этап","стадия"],
 "manager":["manager","ответственный","менеджер"],"contact":["contact","контакт","контактное лицо"],
 "created":["created","создана","дата создания"],"close_date":["close_date","плановая дата закрытия","дата закрытия"],
 "last_contact":["last_contact","последний контакт","дата последнего контакта"],
 "stage_entered":["stage_entered","дата входа в этап"],
 "next_action_date":["next_action_date","следующее действие","дата следующего действия"],
 "postponed_count":["postponed_count","переносов"],"status":["status","статус"],
}
def _d(v):
    v=(v or "").strip()
    if not v: return None
    for f in ("%Y-%m-%d","%d.%m.%Y","%d/%m/%Y"):
        try: return datetime.strptime(v,f).date()
        except ValueError: pass
    raise ValueError(f"неверная дата: {v}")

def parse_csv(text, delimiter=None):
    if delimiter is None:
        delimiter = ";" if text.splitlines()[0].count(";")>text.splitlines()[0].count(",") else ","
    rd = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    low = {h.strip().lower():h for h in rd.fieldnames or []}
    m = {}
    for k,al in ALIASES.items():
        for a in al:
            if a in low: m[k]=low[a]; break
    missing=[k for k in REQUIRED if k not in m]
    if missing: return [], [f"Нет обязательных колонок: {', '.join(missing)}"]
    deals, errors = [], []
    for i,row in enumerate(rd, start=2):
        try:
            g=lambda k:(row.get(m[k]) or "").strip() if k in m else ""
            amt=g("amount").replace(" ","").replace("\u00a0","").replace(",",".")
            deals.append({"id":g("id"),"company":g("company"),"amount":float(amt or 0),
              "stage":g("stage"),"manager":g("manager"),"contact":g("contact"),
              "created":_d(g("created")),"close_date":_d(g("close_date")),
              "last_contact":_d(g("last_contact")),"stage_entered":_d(g("stage_entered")),
              "next_action_date":_d(g("next_action_date")),
              "postponed_count":int(g("postponed_count") or 0),"status":g("status") or "open"})
        except Exception as e:
            errors.append(f"Строка {i}: {e}")
    return deals, errors
