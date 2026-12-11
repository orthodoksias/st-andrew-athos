"""Weekly visit report: pulls stats from GoatCounter and emails them."""
import json, os, smtplib, ssl, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

CODE = os.environ.get("GOATCOUNTER_CODE", "st-andrew-athos")
TOKEN = os.environ["GOATCOUNTER_TOKEN"]
SMTP_USER = os.environ["SMTP_USER"]
SMTP_PASS = os.environ["SMTP_PASSWORD"]
TO = os.environ.get("REPORT_TO", "orthodoksias@gmail.com")

end = datetime.now(timezone.utc).replace(microsecond=0)
start = end - timedelta(days=7)
fmt = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")


def api(path, **params):
    q = urllib.parse.urlencode({"start": fmt(start), "end": fmt(end), **params})
    req = urllib.request.Request(
        f"https://{CODE}.goatcounter.com/api/v0/{path}?{q}",
        headers={"Authorization": f"Bearer {TOKEN}"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


total = api("stats/total")
countries = api("stats/locations", limit=100).get("stats", [])
pages = api("stats/hits", limit=10).get("hits", [])

lines = [
    f"Статистика посещений сайта за {start:%d.%m.%Y} – {end:%d.%m.%Y}",
    "",
    f"Всего посещений: {total.get('total', 0)}",
    f"Уникальных посетителей: {total.get('total_unique', total.get('total', 0))}" if "total_unique" in total else "",
    "",
    "По странам:",
]
lines += [f"  {c.get('name') or 'Неизвестно'}: {c.get('count', 0)}" for c in countries] or ["  нет данных"]
lines += ["", "Самые посещаемые страницы:"]
lines += [f"  {p.get('path', '?')}: {p.get('count', 0)}" for p in pages] or ["  нет данных"]

msg = EmailMessage()
msg["Subject"] = f"Статистика сайта Андреевского скита: {start:%d.%m} – {end:%d.%m.%Y}"
msg["From"] = SMTP_USER
msg["To"] = TO
msg.set_content("\n".join(l for l in lines if l is not None))

with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as s:
    s.login(SMTP_USER, SMTP_PASS)
    s.send_message(msg)
print("Report sent to", TO)
