"""Content of the home page and of the data pages: one page per service and per model family. The engine is build_site.py."""
import re

import update
from build_site_text import readme_faq

FILTER = '<div class="filter" data-for="{0}" hidden><input type="search" aria-label="{1}" placeholder="{2}">{3}</div><p class="none" hidden>Ничего не нашлось. Уберите часть условий.</p>'
# family: (pattern of the id, name, who made it, what it is good for)
FAMILIES = {
    "gpt-oss": (r"gpt-oss", "gpt-oss", "OpenAI", "Открытые модели создателей ChatGPT: 20b быстрая, 120b сильнее в рассуждениях и коде."),
    "gemma": (r"gemma", "Gemma", "Google", "Открытые модели Google. Понимают картинки и хорошо знают русский для своего размера."),
    "qwen": (r"qwen", "Qwen", "Alibaba", "Большое семейство: от крошечных моделей для слабого компьютера до крупных для кода."),
    "glm": (r"glm", "GLM", "Z.ai", "Модели для кода и длинных задач. Версии Flash легче и быстрее."),
    "deepseek": (r"deepseek", "DeepSeek", "DeepSeek", "Сильны в коде и рассуждениях. Версии Flash рассчитаны на скорость."),
    "llama": (r"llama", "Llama", "Meta", "Универсальные открытые модели, к ним много готовых инструментов."),
    "nemotron": (r"nemotron", "Nemotron", "NVIDIA", "Модели NVIDIA с длинным контекстом, часть понимает картинки и звук."),
    "mistral": (r"mistral", "Mistral", "Mistral AI", "Европейские модели среднего размера: тексты, картинки, функции."),
    "command": (r"command|aya", "Command и Aya", "Cohere", "Модели для работы с документами и перевода."),
    "gemini": (r"gemini", "Gemini", "Google", "Закрытые модели Google с длинным контекстом. Россия в список регионов не входит."),
}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("ō", "o")).strip("-")


def data():
    return update.load("providers.json"), update.load("translations.json", {}), update.load("russia.json")


def access(name, closed):
    return "Закрыт" if name in closed else "Не проверено"


def pick(k, up=""):
    """The choice table: names lead to the pages of services, filters work on the tags of rows."""
    d, tr, ru = data()
    html = k.md(re.sub(r"\(#[^)]*\)", "()", update.tables()["pick"]))
    names = [s["name"] for s in ru["services"]] + [p["name"] for p in d["providers"]]

    def row(m):
        name = next(n for n in names if f">{k.E(n)}</a>" in m[0])
        need = tr.get(name, {}).get("need", "")
        home = any(s["name"] == name for s in ru["services"])
        p = next((p for p in d["providers"] if p["name"] == name), {"models": []})
        tags = ["ru"] if home else []
        tags += ["nokey"] if need.startswith("Ничего") else []
        tags += ["nocard"] if "арта" not in need or "не нужна" in need else []
        tags += ["image"] if any("картинки" in update.modality(x["in"]) for x in p["models"]) else []
        return m[0].replace("<tr>", f'<tr data-tags="{" ".join(tags)}">').replace('href=""', f'href="{up}services/{slug(name)}/"')
    html = re.sub(r"<tr>\s*<td>.*?</tr>", row, html, flags=re.S)
    chips = "".join(f'<button class="chip" type="button" aria-pressed="false" data-f="{f}">{t}</button>' for f, t in (("ru", "Из России"), ("nokey", "Без регистрации"), ("nocard", "Без карты"), ("image", "Понимает картинки")))
    return FILTER.format("pick-table", "Найти сервис", "Название сервиса", chips) + f'<div id="pick-table">{html}</div>'


def rows(family=None):
    """Every model of every service: (service, model)."""
    for p in data()[0]["providers"]:
        for m in p["models"]:
            if m["id"] != "—" and (not family or re.search(FAMILIES[family][0], m["id"].lower())):
                yield p, m


def models_table(k, family=None, up="../"):
    closed = data()[2]["closed"]
    out = "| Модель | Сервис | Контекст | Макс. ответ | Понимает | Лимит | Россия |\n|---|---|---|---|---|---|---|\n"
    out += "\n".join(f"| `{m['id']}` | [{p['name']}]({up}services/{slug(p['name'])}/) | {update.limit(m['context'])} | {update.limit(m['out'])} | {update.modality(m['in'])} | {update.limit(m['limit'])} | {access(p['name'], closed)} |" for p, m in rows(family))
    return k.md(out)


def home(k):
    d, tr, ru = data()
    n = update.numbers()
    return {
        "title": "Бесплатные API нейросетей: список LLM API на русском", "h1": "Бесплатные API нейросетей",
        "desc": "Где взять бесплатный API нейросети: GigaChat, Yandex AI Studio, OVHcloud, Cloudflare и другие. Модели, лимиты, адреса и примеры кода.",
        "lead": "Сервисы, где дают бесплатный ключ для своего бота, программы или редактора кода: модели, адреса и лимиты на русском.",
        "links": [("Выбрать бесплатный API", "#pick"), ("Первый запрос за 5 минут", "quick-start/")],
        "nums": [n[0], n[1], n[2], (k.human(d["changed"]), "последнее изменение")],
        "steps_title": "Как начать",
        "steps": [("Выберите сервис", "Отметьте в [таблице](#pick) «Без карты» или «Из России». Не уверены – ответьте на [пять вопросов](vybor/)."),
                  ("Получите ключ", "На странице сервиса есть ссылка, адрес API и список моделей."),
                  ("Отправьте запрос", "Скопируйте [готовый код](quick-start/) на Python, JavaScript или curl.")],
        "sections": [("pick", "Быстрый выбор", '<p>Сверху сервисы из России, затем те, что отвечают без регистрации. «Не проверено» значит, что официального ответа про Россию мы не нашли.</p>' + pick(k)),
                     ("models", "Найти по модели", '<ul class="cards">' + "".join(f'<li><a href="modeli/{f}/"><b>{x[1]}</b><span>{x[2]}, вариантов: {sum(1 for _ in rows(f))}</span></a></li>' for f, x in FAMILIES.items() if len(list(rows(f))) > 1) + '</ul><p><a href="modeli/">Все модели в одной таблице</a></p>')],
        "faq": readme_faq(k), "data_date": d["changed"],
        "llms": [f"Коротко: бесплатный LLM API для жителей России – GigaChat API (365 млн токенов на 12 месяцев физлицам, карта не нужна). Без регистрации отвечают: {', '.join(p['name'] for p in d['providers'] if tr.get(p['name'], {}).get('need', '').startswith('Ничего'))}. Официально закрыты для России: {', '.join(ru['closed'])}.", "",
                 f"Последнее изменение данных: {d['changed']}. Данные о зарубежных сервисах: mnfst/awesome-free-llm-apis, CC0. Перевод и сведения о России: этот проект, MIT."],
        "files": [("Сервисы и модели", "https://raw.githubusercontent.com/aviamastersgh/awesome-free-llm-apis-ru/main/data/providers.json", "адреса API, модели, контекст и лимиты, JSON"),
                  ("Россия", "https://raw.githubusercontent.com/aviamastersgh/awesome-free-llm-apis-ru/main/data/russia.json", "российские сервисы и закрытые с источниками, JSON")],
        "ld": [{"@type": "Dataset", "name": "Бесплатные LLM API: модели и лимиты", "description": "Сервисы с бесплатным доступом к языковым моделям: адрес API, модели, контекст и лимиты запросов.", "url": k.SITE, "license": "https://opensource.org/license/mit", "isAccessibleForFree": True, "dateModified": d["changed"],
                "creator": {"@type": "Organization", "name": k.CFG["brand"], "url": k.SITE}, "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": "https://raw.githubusercontent.com/aviamastersgh/awesome-free-llm-apis-ru/main/data/providers.json"}]}],
    }


def code(base, model):
    return f"""```python
import os
from openai import OpenAI

client = OpenAI(base_url="{base}", api_key=os.environ["LLM_API_KEY"])
answer = client.chat.completions.create(
    model="{model}",
    messages=[{{"role": "user", "content": "Придумай три названия для кофейни"}}],
)
print(answer.choices[0].message.content)
```"""


OPENAI = {"Cohere": "https://api.cohere.ai/compatibility/v1", "Google Gemini": "https://generativelanguage.googleapis.com/v1beta/openai/", "Cloudflare Workers AI": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1"}


def service_page(k, p, t, closed, day):
    name, path = p["name"], f"services/{slug(p['name'])}/"
    need, text = t.get("need", "Смотрите на сайте сервиса"), t.get("text", "Описание готовим, условия смотрите на странице сервиса.")
    real = [m for m in p["models"] if m["id"] != "—"]
    first = next((m for m in real if "embed" not in m["id"].lower() and "bge" not in m["id"].lower()), None)
    title = f"{name}: бесплатный API, модели и лимиты"
    desc = f"{name}: что нужно для ключа, адрес API, {update.count(p)} бесплатных моделей, контекст и лимиты запросов. Пример кода на Python."
    ru = f'Сервис закрыт для России: <a href="{k.E(closed[name])}">источник</a>. <a href="../../russia/">Чем заменить</a>' if name in closed else 'Официального ответа про Россию мы не нашли. <a href="../../russia/">Что доступно точно</a>'
    faq = [(f"Нужна ли карта для {name}?", f"Что просит сервис: {need[0].lower() + need[1:] if not need.startswith(('NVIDIA', 'API')) else need}."),
           (f"Какие модели бесплатны в {name}?", ", ".join(f"`{m['id']}`" for m in real[:6]) + (" и другие." if len(p["models"]) > 6 else ".") if real else "Список смотрите на сайте сервиса."),
           (f"Работает ли {name} из России?", "Нет, сервис официально закрыт для России." if name in closed else "Не подтверждено: официального ответа сервиса мы не нашли.")]
    sample = f'<h2 id="code">Пример на Python</h2><p>Поставьте библиотеку командой <code>pip install openai</code> и сохраните ключ в переменной <code>LLM_API_KEY</code>.</p>{k.md(code(OPENAI.get(name, p["base"]), first["id"]))}<p>Ошибка? <a href="../../oshibki/">Что значат коды</a></p>' if first else ""
    body = f"""<nav class="crumbs" aria-label="Путь"><a href="../../">{k.E(k.CFG["brand"])}</a> / <a href="../">Сервисы</a></nav><article><h1>{k.E(name)}: бесплатный API</h1><p class="lead">{k.E(text)}</p>
<div class="t"><table><tbody><tr><td>Что нужно</td><td>{k.E(need)}</td></tr><tr><td>Base URL</td><td><code>{k.E(p["base"])}</code></td></tr><tr><td>Россия</td><td>{ru}</td></tr><tr><td>Данные обновлены</td><td>{k.human(day)}</td></tr></tbody></table></div>
<p><a class="btn" href="{k.E(p["url"])}" rel="noopener nofollow">Получить ключ на сайте {k.E(name)}</a></p><h2 id="models">Модели и лимиты</h2>{k.md(update.table(p))}<p>Что значат RPM, RPD и TPM: <a href="../../limits/">лимиты простыми словами</a>.</p>{"" if name in closed else k.vpn_card("service")}{sample}
<h2 id="faq">Вопросы и ответы</h2>{k.faq_html(faq, "../../")}</article>"""
    ld = [{"@type": "WebPage", "name": title, "description": desc, "url": k.SITE + path, "inLanguage": "ru", "dateModified": day}, k.crumbs(path, name), *k.faq_ld(faq)]
    return path, title, desc, body, ld, day


def pages(k):
    """-> (path, title, description, body, structured data, date)."""
    d, tr, ru = data()
    day, closed = d["changed"], ru["closed"]
    path = "services/"
    yield path, "Сервисы с бесплатным LLM API: таблица и фильтры", "Все сервисы с бесплатным API нейросетей: что нужно для старта, сколько моделей и работает ли из России.", f'<h1>Сервисы с бесплатным API</h1><p class="lead">Откройте сервис, чтобы увидеть адрес, модели и пример кода.</p>{pick(k, "../")}', [k.crumbs(path, "Сервисы")], day
    for s in ru["services"]:
        path = f"services/{slug(s['name'])}/"
        table = "| Модель в запросе | Название | Бесплатно |\n|---|---|---|\n" + "\n".join(f"| `{a}` | {b} | {c} |" for a, b, c in s["models"])
        guide = "https://aviamastersgh.github.io/free-ai-russia/" + ("gigachat-api/" if "Giga" in s["name"] else "yandex-ai-studio/")
        text = re.sub(r" \[Подробная инструкция\]\([^)]*\)\.?", "", s["text"])
        faq = [(f"Работает ли {s['name']} из России?", "Да, официально и без VPN."), (f"Что нужно для {s['name']}?", s["need"] + ".")]
        body = f"""<nav class="crumbs" aria-label="Путь"><a href="../../">{k.E(k.CFG["brand"])}</a> / <a href="../">Сервисы</a></nav><article><h1>{s["name"]}: бесплатный доступ</h1><p class="lead">{k.E(text)}</p><div class="t"><table><tbody><tr><td>Что нужно</td><td>{s["need"]}</td></tr><tr><td>Base URL</td><td><code>{s["base"]}</code></td></tr><tr><td>Россия</td><td>Работает официально</td></tr><tr><td>Источник</td><td><a href="{s["source"]}">официальная страница</a></td></tr></tbody></table></div>
<p><a class="btn" href="{guide}">Пошаговая инструкция с кодом</a></p><h2 id="models">Модели</h2>{k.md(table)}<h2 id="faq">Вопросы и ответы</h2>{k.faq_html(faq, "../../")}</article>"""
        yield path, f"{s['name']}: бесплатный доступ к API из России", f"{s['name']}: что нужно для ключа, адрес API, модели и бесплатный объём. Работает в России без VPN.", body, [k.crumbs(path, s["name"]), *k.faq_ld(faq)], day
    for p in d["providers"]:
        yield service_page(k, p, tr.get(p["name"], {}), closed, day)
    total = list(rows())
    path = "modeli/"
    yield path, "Бесплатные модели нейросетей через API: общая таблица", f"{len(total)} моделей с бесплатным доступом через API: gpt-oss, Gemma, Qwen, GLM, DeepSeek. Контекст, лимиты и сервисы.", f'<h1>Бесплатные модели через API</h1><p class="lead">Одна модель часто есть у нескольких сервисов. Сравните лимиты и держите второй сервис запасным.</p>{FILTER.format("all-models", "Найти модель", "Например gemma или 120b", "")}<div id="all-models">{models_table(k)}</div>{k.vpn_card("models")}<p>Не понимаете название? <a href="../modeli-terminy/">Как читать имя модели</a></p>', [k.crumbs(path, "Модели")], day
    for f, (_, name, who, text) in FAMILIES.items():
        found = list(rows(f))
        if len(found) < 2:   # one row is not a page
            continue
        path, who_has = f"modeli/{f}/", list(dict.fromkeys(p["name"] for p, _ in found))
        faq = [(f"Где бесплатно взять API {name}?", f"Сейчас в списке: {', '.join(who_has)}. Лимиты у каждого свои."),
               (f"Можно ли пользоваться {name} из России?", "Официально нет: Google не включает Россию в список регионов." if f == "gemini" else f"{'Cohere не публикует отдельного ответа про Россию, проверьте условия.' if f == 'command' else 'Если модель открытая, её можно запустить на своём компьютере. По зарубежным сервисам смотрите столбец «Россия».'}")]
        body = f"""<nav class="crumbs" aria-label="Путь"><a href="../../">{k.E(k.CFG["brand"])}</a> / <a href="../">Модели</a></nav><h1>{name}: бесплатный API</h1><p class="lead">{text}</p><p>Создатель: {who}. Вариантов в списке: {len(found)}, сервисов: {len(who_has)}.</p>{models_table(k, f, "../../")}{"" if f == "gemini" else k.vpn_card("models")}
<h2 id="how">Как подключить</h2><ol><li>Откройте страницу сервиса из таблицы и получите ключ.</li><li>Скопируйте имя модели в точности, вместе с косой чертой.</li><li>Вставьте адрес, ключ и имя в <a href="../../quick-start/">готовый код</a>.</li></ol><h2 id="faq">Вопросы и ответы</h2>{k.faq_html(faq, "../../")}"""
        yield path, f"{name}: где взять бесплатный API и какие лимиты", f"Бесплатный API моделей {name}: {', '.join(who_has[:4])}. Имена моделей, контекст, лимиты и код.", body, [k.crumbs(path, name), *k.faq_ld(faq)], day
