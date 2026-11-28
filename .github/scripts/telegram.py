# Manda a Telegram las noticias nuevas de noticias.json
import json, os, subprocess, urllib.request, urllib.parse, html

tok, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
if not tok or not chat:
    print("Faltan los secretos TELEGRAM_TOKEN o TELEGRAM_CHAT_ID: no se envía nada.")
    raise SystemExit(0)

hoy = json.load(open("noticias.json", encoding="utf-8"))
try:
    ant = json.loads(subprocess.run(["git", "show", "HEAD~1:noticias.json"], capture_output=True, text=True, check=True).stdout)
except Exception:
    ant = {"items": []}
vistas = {i.get("url") for i in ant.get("items", [])}
nuevas = [i for i in hoy.get("items", []) if i.get("url") not in vistas]
if not nuevas and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
    nuevas = hoy.get("items", [])[:4]
if not nuevas:
    print("Sin noticias nuevas.")
    raise SystemExit(0)

e = lambda t: html.escape(str(t or ""), quote=False)
msg = f"<b>IA sin humo · {e(hoy.get('actualizado'))}</b>\n"
for i in nuevas[:8]:
    bloque = f"\n<b>{e(i.get('titulo'))}</b>\n{e(i.get('paraVos'))}\n<a href=\"{html.escape(i.get('url',''))}\">{e(i.get('fuente'))}</a>\n"
    if len(msg) + len(bloque) > 3800:
        break
    msg += bloque
msg += "\nhttps://ignaciogonzalez523.github.io/ia-sin-humo/"

data = urllib.parse.urlencode({"chat_id": chat, "text": msg, "parse_mode": "HTML", "disable_web_page_preview": "true"}).encode()
with urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", data=data, timeout=30) as r:
    print("Enviado:", r.status)
