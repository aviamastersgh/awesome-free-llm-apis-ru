#!/usr/bin/env python3
"""Takes the list from mnfst/awesome-free-llm-apis (CC0) and builds the Russian README.md.

    python3 scripts/update.py            download + build
    python3 scripts/update.py --offline  only build from data/

When the source is unavailable or looks wrong, the previous data stays. A service without a translation is shown
with its limits and a note, and the log names it, so that the text can be added to data/translations.json.
"""
import hashlib
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SOURCE = "https://raw.githubusercontent.com/mnfst/awesome-free-llm-apis/main/data.json"
UA = {"User-Agent": "awesome-free-llm-apis-ru (+https://github.com/aviamastersgh/awesome-free-llm-apis-ru)"}
MODALITY = {"text": "текст", "image": "картинки", "vision": "картинки", "audio": "звук", "video": "видео", "multimodal": "текст, картинки", "embeddings": "эмбеддинги", "speech": "речь", "llm": "текст", "mllm": "картинки"}
LIMITS = [(r"Not published", "Не публикуют"), (r"Varies", "По-разному"), (r"Shared w/ context", "Общий с контекстом"), (r"Weekly allowance \(shared\)", "Недельный запас на всех"), (r"Dynamic quotas \+ dynamic concurrency", "Меняется"),
          (r"(\d+) concurrent requests?", r"\1 запрос одновременно"), (r"(\d+) concurrent", r"\1 одновременно"), (r"requests/hour", "запросов в час"), (r"tokens/30 days", "токенов на 30 дней"), (r"tokens/month", "токенов в месяц"), (r"tokens/week", "токенов в неделю"),
          (r"neurons/day", "нейронов в день"), (r"\(anonymous\)", "(без ключа)"), (r"\(shared, varies by model\)", "(на все модели)"), (r"\(per IP, shared daily budget\)", "(с одного адреса, запас общий)"), (r"per account \(shared\)", "на аккаунт"),
          (r"\(shared\)", "(на все модели)"), (r"\(dynamic\)", "(меняется)"), (r" total;", " всего;"), (r"/model", " на модель")]


def load(name, default=None):
    try:
        return json.loads((DATA / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def clean(s, n=120):
    """Foreign text goes into a Markdown table: one line, no markup."""
    return re.sub(r"\s+", " ", re.sub(r"[|<>`\[\]\\]", "", re.sub(r"<=\s*", "до ", str(s)))).strip()[:n]


def limit(s):
    s = str(s)
    for a, b in LIMITS:
        s = re.sub(a, b, s)
    return clean(s) or "—"


def modality(s):
    words = re.findall(r"[a-z]+", str(s).lower())
    out = list(dict.fromkeys(x for w in words for x in MODALITY.get(w, "").split(", ") if x))
    return (", ".join(out) or "—") + (", рассуждает" if "reasoning" in words else "") + (", код" if "code" in words else "")


def check(d):
    """The source is someone else's file: only expected shapes get through."""
    out = []
    for p in d["providers"]:
        if not (str(p.get("url", "")).startswith("https://") and str(p.get("baseUrl", "")).startswith("https://") and p.get("models")):
            continue
        out.append({"name": clean(p["name"], 40), "own": p.get("category") == "provider_api", "flag": clean(p.get("flag", ""), 8), "url": re.sub(r"[\s)(<>]", "", p["url"]), "base": clean(p["baseUrl"]),
                    "hash": hashlib.sha256((str(p.get("description")) + str(p["baseUrl"])).encode()).hexdigest()[:12],
                    "models": [{k: clean(m.get(v) or "—") for k, v in (("id", "id"), ("name", "name"), ("context", "context"), ("out", "maxOutput"), ("in", "modality"), ("limit", "rateLimit"))} for m in p["models"]]})
    if len(out) < 8:
        raise ValueError(f"only {len(out)} services")
    return out


def refresh():
    try:
        with urllib.request.urlopen(urllib.request.Request(SOURCE, headers=UA), timeout=30) as r:
            new = check(json.loads(r.read(5_000_000)))
    except Exception as e:   # a broken source must not erase good data
        print(f"kept the previous list ({type(e).__name__}: {e})")
        return
    old = load("providers.json", {}).get("providers")
    if new != old or not load("providers.json", {}).get("changed"):
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        (DATA / "providers.json").write_text(json.dumps({"changed": stamp, "providers": new}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"services: {len(new)}, models: {sum(len(p['models']) for p in new)}")


def table(p):
    rows = []
    for m in p["models"]:
        rest = re.match(r"\+ (\d+)?", m["name"])
        name = (f"ещё {rest[1]} моделей" if rest[1] else "ещё модели") if rest else f"`{m['id'] if m['id'] != '—' else m['name']}`"
        rows.append(f"| {name} | {limit(m['context'])} | {limit(m['out'])} | {modality(m['in'])} | {limit(m['limit'])} |")
    return "| Модель | Контекст | Макс. ответ | Понимает | Лимит |\n|---|---|---|---|---|\n" + "\n".join(rows)


def service(p, tr, closed):
    t = tr.get(p["name"])
    text = t["text"] if t else "Новый сервис в списке, описание готовим. Условия смотрите на его странице."
    if t and t["hash"] != p["hash"]:
        text += " Условия недавно изменились, сверьте их на странице сервиса."
    lines = [f"### [{p['name']}]({p['url']}) {p['flag']}".rstrip(), text]
    if t:
        lines.append(f"**Что нужно для старта:** {t['need'][0].lower() + t['need'][1:]}." if not t["need"].startswith("NVIDIA") else f"**Что нужно для старта:** {t['need']}.")
    if p["name"] in closed:
        lines.append(f"**Из России:** закрыт, [источник]({closed[p['name']]}).")
    lines += [f"Base URL: `{p['base']}`", table(p)]
    return "\n\n".join(lines)


def tables():
    ps, tr, ru = load("providers.json")["providers"], load("translations.json", {}), load("russia.json")
    closed = ru["closed"]
    home = []
    for s in ru["services"]:
        rows = "\n".join(f"| `{a}` | {b} | {c} |" for a, b, c in s["models"])
        home.append(f"### [{s['name']}]({s['url']}) 🇷🇺\n\n{s['text']}\n\n**Что нужно для старта:** {s['need']}.\n\nBase URL: `{s['base']}`\n\n| Модель в запросе | Название | Бесплатно |\n|---|---|---|\n{rows}")
    pick = ["| Сервис | Что нужно | Моделей | Россия |", "|---|---|---|---|"]
    order = lambda p: (not tr.get(p["name"], {}).get("need", "я").startswith("Ничего"), "арта" in tr.get(p["name"], {}).get("need", ""), p["name"].lower())
    for s in ru["services"]:
        pick.append(f"| [{s['name']}](#{anchor(s['name'] + ' 🇷🇺')}) | {s['need']} | {len(s['models'])} | Да |")
    for p in sorted(ps, key=order):
        pick.append(f"| [{p['name']}](#{anchor(p['name'] + ' ' + p['flag'])}) | {tr.get(p['name'], {}).get('need', 'Смотрите на сайте')} | {count(p)} | {'Закрыт' if p['name'] in closed else 'Не проверено'} |")
    return {"home": "\n\n".join(home), "pick": "\n".join(pick), "own": "\n\n".join(service(p, tr, closed) for p in ps if p["own"]), "hosts": "\n\n".join(service(p, tr, closed) for p in ps if not p["own"])}


def count(p):
    more = sum(int(x[1]) for m in p["models"] if (x := re.match(r"\+ (\d+)", m["name"])))
    return str(sum(not m["name"].startswith("+") for m in p["models"]) + more) + ("+" if any(re.match(r"\+ \D", m["name"]) for m in p["models"]) else "")


def anchor(title):
    """The anchor GitHub gives to a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def strip(items, dark):
    bg, border, text, muted = ("#16171f", "#343746", "#f2f3f8", "#a5a9ba") if dark else ("#ffffff", "#d9dce6", "#171923", "#5a6072")
    col, h = 190, 62
    w = col * len(items)
    cells = "".join((f'<line x1="{i * col}" y1="14" x2="{i * col}" y2="{h - 14}" stroke="{border}"/>' if i else "")
                    + f'<text x="{i * col + col / 2}" y="30" text-anchor="middle" fill="{text}" font-size="17" font-weight="700">{escape(a)}</text><text x="{i * col + col / 2}" y="48" text-anchor="middle" fill="{muted}" font-size="11.500">{escape(b)}</text>' for i, (a, b) in enumerate(items))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(", ".join(a + " " + b for a, b in items))}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{bg}" stroke="{border}"/>{cells}</svg>\n')


def numbers():
    d, tr, ru = load("providers.json"), load("translations.json", {}), load("russia.json")
    ps, day = d["providers"], d["changed"]
    return [(str(len(ps) + len(ru["services"])), "сервисов"), (str(sum(len(p["models"]) for p in ps) + sum(len(s["models"]) for s in ru["services"])), "моделей в таблицах"),
            (str(sum(tr.get(p["name"], {}).get("need", "").startswith("Ничего") for p in ps)), "работают без регистрации"), (f"{day[8:10]}.{day[5:7]}.{day[:4]}", "последнее изменение")]


def build(text):
    t = tables() | {"strip": '<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badges/stats-dark.svg?v={0}"><img src="assets/badges/stats-light.svg?v={0}" alt="Сколько сервисов и моделей в списке" height="62"></picture></p>'.format(load("providers.json")["changed"].replace("-", ""))}
    for key, body in t.items():
        text, n = re.subn(rf"(<!-- {key}:start -->\n).*?(<!-- {key}:end -->)", lambda m: m[1] + body + "\n" + m[2], text, flags=re.S)
        if n != 1:
            raise SystemExit(f"README.md: marker {key} found {n} times")
    return text


def main():
    if "--offline" not in sys.argv:
        refresh()
    for dark in (False, True):
        (ROOT / "assets" / "badges" / f"stats-{'dark' if dark else 'light'}.svg").write_text(strip(numbers(), dark), encoding="utf-8")
    f = ROOT / "README.md"
    f.write_text(build(f.read_text(encoding="utf-8")), encoding="utf-8")
    tr = load("translations.json", {})
    for p in load("providers.json")["providers"]:
        if tr.get(p["name"], {}).get("hash") != p["hash"]:
            print(f"::warning::translation needed: {p['name']}")


if __name__ == "__main__":
    main()
