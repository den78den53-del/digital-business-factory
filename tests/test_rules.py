from datetime import date, timedelta
from app.rules import evaluate_deal
from app.importer import parse_csv
from app.summary import build_dashboard
T=date(2026,12,23)
def base(**k):
    d={"id":"1","company":"A","amount":100,"stage":"Переговоры","manager":"И","contact":"П",
       "last_contact":T-timedelta(days=1),"stage_entered":T-timedelta(days=3),
       "next_action_date":T+timedelta(days=2),"postponed_count":0,"close_date":T+timedelta(days=30),"status":"open"}
    d.update(k); return d
codes=lambda d:{s.code for s in evaluate_deal(d,T)}
def test_healthy(): assert codes(base())==set()
def test_no_contact(): assert "NO_CONTACT" in codes(base(last_contact=T-timedelta(days=20)))
def test_no_next(): assert "NO_NEXT_STEP" in codes(base(next_action_date=None))
def test_overdue(): assert "OVERDUE_ACTION" in codes(base(next_action_date=T-timedelta(days=3)))
def test_proposal(): assert "PROPOSAL_NO_FOLLOWUP" in codes(base(stage="КП отправлено",last_contact=T-timedelta(days=6)))
def test_postpone(): assert "REPEATED_POSTPONE" in codes(base(postponed_count=3))
def test_closed_ignored(): assert codes(base(status="won",last_contact=None))==set()
def test_missing_data_says_so():
    s=evaluate_deal(base(last_contact=None),T)[0]; assert s.code=="NO_CONTACT_DATA" and s.confidence=="низкая"
def test_signal_has_facts():
    for s in evaluate_deal(base(last_contact=T-timedelta(days=30)),T): assert s.facts and s.action
def test_import_errors_isolated():
    txt="id;company;amount;stage;manager;last_contact\n1;A;1 000;Новая;И;2026-12-01\n2;B;x;Новая;И;2026-12-01\n3;C;5;Новая;И;31.13.2026\n"
    deals,err=parse_csv(txt); assert len(deals)==1 and len(err)==2
def test_import_missing_cols():
    deals,err=parse_csv("id;company\n1;A\n"); assert not deals and "обязательных" in err[0]
def test_dashboard():
    r=build_dashboard([base(),base(id="2",next_action_date=None)],T); assert r["active"]==2 and r["risky_count"]==1
def test_dashboard_skips_closed_russian_statuses():
    r=build_dashboard([base(),base(id="2",status="Закрыта"),base(id="3",status="Проиграна")],T)
    assert r["active"]==1 and r["pipeline"]==100
