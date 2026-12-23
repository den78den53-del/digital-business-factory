"""Единая тема интерфейса. Без внешних шрифтов и CDN: данные не уходят третьим лицам."""
CSS = """
:root{--bg:#f4f6fb;--card:#fff;--ink:#101828;--mut:#667085;--line:#e4e7ec;--acc:#4f46e5;--red:#d92d20;--amb:#dc6803;--grn:#039855}
*{box-sizing:border-box}
body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;background:var(--bg);color:var(--ink)}
header{background:linear-gradient(90deg,#111827,#1e1b4b);position:sticky;top:0;z-index:5;box-shadow:0 2px 8px rgba(16,24,40,.25)}
.bar{max-width:1180px;margin:0 auto;padding:0 20px;display:flex;align-items:center;gap:28px;height:58px}
.brand{color:#fff;font-weight:700;display:flex;align-items:center;gap:10px;white-space:nowrap}
.brand i{width:22px;height:22px;border-radius:7px;background:linear-gradient(135deg,#6366f1,#22d3ee)}
nav{display:flex;gap:4px;flex-wrap:wrap}
nav a{color:#c7d2fe;text-decoration:none;padding:7px 14px;border-radius:8px;font-size:14px;font-weight:500}
nav a:hover{background:rgba(255,255,255,.1);color:#fff;text-decoration:none}
nav a.on{background:rgba(255,255,255,.16);color:#fff}
main{max-width:1180px;margin:28px auto;padding:0 20px 60px}
h1{font-size:26px;margin:0 0 18px;letter-spacing:-.02em}
h2{font-size:18px;margin:30px 0 12px}
h3{margin:0 0 10px}
a{color:var(--acc);text-decoration:none}
a:hover{text-decoration:underline}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:0 0 8px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;box-shadow:0 1px 2px rgba(16,24,40,.05)}
.card span{display:block;color:var(--mut);font-size:13px}
.card b{display:block;font-size:26px;margin-top:4px;letter-spacing:-.02em}
.card.danger{border-color:#fecdca;background:linear-gradient(180deg,#fff,#fff5f4)}
.card.danger b{color:var(--red)}
table{width:100%;border-collapse:separate;border-spacing:0;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:0 1px 2px rgba(16,24,40,.05)}
th{background:#f9fafb;color:var(--mut);font-size:12px;text-transform:uppercase;letter-spacing:.04em;font-weight:600}
td,th{padding:11px 14px;border-bottom:1px solid var(--line);text-align:left;font-size:14px;vertical-align:top}
tr:last-child td,tr:last-child th{border-bottom:0}
tr:hover td{background:#fafbff}
table.info th{width:220px;text-transform:none;font-size:14px;letter-spacing:0;color:var(--mut)}
.pill{display:inline-block;min-width:28px;text-align:center;padding:2px 10px;border-radius:99px;background:#eef2ff;color:#3730a3;font-weight:600;font-size:13px}
.badge{display:inline-block;padding:2px 10px;border-radius:99px;font-weight:600;font-size:13px}
.badge.high{background:#fee4e2;color:#b42318}
.badge.medium{background:#fef0c7;color:#b54708}
.badge.low{background:#f2f4f7;color:#475467}
.box{background:var(--card);border:1px solid var(--line);border-left:4px solid #d0d5dd;border-radius:12px;padding:16px 18px;margin:12px 0;box-shadow:0 1px 2px rgba(16,24,40,.05)}
.box.high{border-left-color:var(--red)}
.box.medium{border-left-color:var(--amb)}
.box ul{margin:10px 0;padding-left:20px;color:#344054}
.warn{background:#fffaeb;border:1px solid #fedf89;color:#93370d;padding:12px 16px;border-radius:12px;margin:0 0 16px}
input,textarea,select{width:100%;padding:9px 12px;margin:4px 0;border:1px solid #d0d5dd;border-radius:10px;font:inherit;background:#fff}
input:focus,textarea:focus,select:focus{outline:none;border-color:var(--acc);box-shadow:0 0 0 3px rgba(79,70,229,.15)}
input[type=file]{border:2px dashed #c7d2fe;background:#f5f7ff;padding:22px;border-radius:14px;cursor:pointer}
button{padding:9px 16px;border:0;border-radius:10px;background:var(--acc);color:#fff;font:inherit;font-weight:600;cursor:pointer;margin:4px 4px 4px 0}
button:hover{background:#4338ca}
button.ghost{background:#fff;color:#344054;border:1px solid #d0d5dd}
button.ghost:hover{background:#f9fafb}
button.ok{background:var(--grn)}
details{margin-top:10px}
summary{cursor:pointer;color:var(--acc);font-weight:600}
pre{background:#0b1020;color:#e5e7eb;padding:14px;border-radius:10px;white-space:pre-wrap;overflow:auto;font-size:13px}
small{color:var(--mut)}
@media(max-width:720px){.bar{flex-direction:column;align-items:flex-start;height:auto;padding:12px 20px;gap:8px}table{display:block;overflow-x:auto}}
"""
