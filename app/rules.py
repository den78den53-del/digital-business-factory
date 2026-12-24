"""Движок правил рисков v1. Чистый Python, без зависимостей.
Каждый сигнал: код, описание, факты, дата, приоритет, последствия, действие, уверенность."""
from dataclasses import dataclass, field
from datetime import date, timedelta

DEFAULT_CONFIG = {
    "no_contact_days": 14,
    "stage_stuck_days": {"default": 30},
    "overdue_task_days": 1,
    "proposal_no_followup_days": 5,
    "closing_date_soon_days": 7,
    "postponed_tasks_limit": 2,
    "stale_stages_proposal": ["Коммерческое предложение", "КП отправлено"],
}

@dataclass
class Signal:
    deal_id: str
    code: str
    title: str
    facts: list
    detected: date
    priority: str          # high / medium / low
    consequence: str
    action: str
    confidence: str        # высокая / средняя / низкая (гипотеза на основе данных)
    data_gaps: list = field(default_factory=list)

CLOSED_STATUSES = ("won", "lost", "Закрыта", "Проиграна")

def _days(a, b):
    return (a - b).days

def evaluate_deal(deal, today, cfg=None):
    cfg = {**DEFAULT_CONFIG, **(cfg or {})}
    out = []
    if deal.get("status") in CLOSED_STATUSES:
        return out
    did = deal["id"]
    last = deal.get("last_contact")
    if last is None:
        out.append(Signal(did, "NO_CONTACT_DATA", "Нет данных о контактах",
            ["Дата последнего контакта не указана"], today, "medium",
            "Невозможно оценить активность по сделке",
            "Внести дату последнего контакта или загрузить файл активностей",
            "низкая", ["last_contact"]))
    else:
        d = _days(today, last)
        if d >= cfg["no_contact_days"]:
            out.append(Signal(did, "NO_CONTACT", "Нет контакта с клиентом",
                [f"Последний контакт: {last.isoformat()}", f"Дней без контакта: {d}", f"Порог: {cfg['no_contact_days']}"],
                today, "high" if d >= 2*cfg["no_contact_days"] else "medium",
                "Снижается вероятность продвижения сделки",
                "Связаться с клиентом и зафиксировать итог", "высокая"))
    es = deal.get("stage_entered")
    if es:
        d = _days(today, es)
        lim = cfg["stage_stuck_days"].get(deal.get("stage"), cfg["stage_stuck_days"]["default"])
        if d >= lim:
            out.append(Signal(did, "STAGE_STUCK", "Сделка долго на одном этапе",
                [f"Этап: {deal.get('stage')}", f"Дней на этапе: {d}", f"Порог: {lim}"],
                today, "medium", "Сделка может выпасть из прогноза воронки",
                "Определить блокер и назначить следующий шаг с датой", "средняя"))
    nd = deal.get("next_action_date")
    if nd is None:
        out.append(Signal(did, "NO_NEXT_STEP", "Не назначен следующий шаг",
            ["Дата следующего действия не указана"], today, "high",
            "Отсутствует план движения по сделке", "Назначить следующий шаг и срок", "высокая"))
    elif _days(today, nd) >= cfg["overdue_task_days"]:
        out.append(Signal(did, "OVERDUE_ACTION", "Просрочено запланированное действие",
            [f"Плановая дата: {nd.isoformat()}", f"Просрочка, дней: {_days(today, nd)}"],
            today, "high", "План по сделке нарушен", "Выполнить или перенести действие с причиной", "высокая"))
    if deal.get("stage") in cfg["stale_stages_proposal"] and last:
        d = _days(today, last)
        if d >= cfg["proposal_no_followup_days"]:
            out.append(Signal(did, "PROPOSAL_NO_FOLLOWUP", "КП отправлено, контакта после него нет",
                [f"Этап: {deal.get('stage')}", f"Дней с последнего контакта: {d}", f"Порог: {cfg['proposal_no_followup_days']}"],
                today, "high", "КП может остаться без ответа",
                "Уточнить получение КП и запросить обратную связь", "средняя"))
    pc = deal.get("postponed_count") or 0
    if pc > cfg["postponed_tasks_limit"]:
        out.append(Signal(did, "REPEATED_POSTPONE", "Действие неоднократно переносилось",
            [f"Переносов: {pc}", f"Порог: {cfg['postponed_tasks_limit']}"], today, "medium",
            "Риск потери темпа", "Обсудить причину переносов с менеджером", "средняя"))
    cd = deal.get("close_date")
    if cd and _days(cd, today) < 0:
        out.append(Signal(did, "CLOSE_DATE_PASSED", "Плановая дата закрытия прошла",
            [f"Плановая дата: {cd.isoformat()}", f"Просрочка, дней: {-_days(cd, today)}"], today, "high",
            "Прогноз по сделке недостоверен", "Актуализировать дату закрытия", "высокая"))
    return out

PRIO = {"high": 3, "medium": 2, "low": 1}
def deal_score(signals):
    return sum(PRIO[s.priority] for s in signals)
