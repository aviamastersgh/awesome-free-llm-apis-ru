<!-- page: title=Бесплатный LLM API: первый запрос на Python, curl и JavaScript | desc=Как отправить первый запрос к бесплатному API нейросети: пример без ключа, код на Python и JavaScript, частые ошибки 401, 403 и 429. | short=Первый запрос | group=Начало работы | n=5 | date=2027-01-01 -->
# Первый запрос к бесплатному LLM API: curl, Python и JavaScript

Почти все сервисы из списка понимают запросы в формате OpenAI. Поэтому один и тот же код подходит к любому: меняются только адрес, ключ и имя модели.

## Без ключа: проверить за минуту

OVHcloud отвечает без регистрации, два запроса в минуту. Вставьте команду в терминал Linux или macOS:

```bash
curl https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gpt-oss-20b", "messages": [{"role": "user", "content": "Придумай три названия для кофейни"}]}'
```

Ответ придёт в поле `choices[0].message.content`.

## С ключом: подготовка

1. Выберите сервис в [таблице](../README.md#-быстрый-выбор) и получите ключ по ссылке в его названии.
2. Возьмите из раздела сервиса **Base URL** и имя модели.
3. Сохраните их в переменных, чтобы ключ не попал в код:

```bash
export LLM_BASE_URL="Base URL сервиса"
export LLM_API_KEY="ваш ключ"
export LLM_MODEL="имя модели"
```

В Windows PowerShell вместо `export ИМЯ="..."` пишите `$env:ИМЯ = "..."`.

## Python

```bash
pip install openai
```

```python
import os
from openai import OpenAI

client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
answer = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[{"role": "user", "content": "Придумай три названия для кофейни"}],
)
print(answer.choices[0].message.content)
```

## JavaScript

Библиотеки не нужны, хватит Node.js 18 или новее. Сохраните файл как `ask.mjs` и запустите `node ask.mjs`:

```javascript
const response = await fetch(`${process.env.LLM_BASE_URL.replace(/\/$/, "")}/chat/completions`, {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    Authorization: `Bearer ${process.env.LLM_API_KEY}`,
  },
  body: JSON.stringify({
    model: process.env.LLM_MODEL,
    messages: [{ role: "user", content: "Придумай три названия для кофейни" }],
  }),
});
const data = await response.json();
console.log(response.ok ? data.choices[0].message.content : data);
```

## У кого адрес для этого кода другой

| Сервис | Base URL для формата OpenAI |
|---|---|
| Cohere | `https://api.cohere.ai/compatibility/v1` |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1` |
| GigaChat | Своя библиотека, [инструкция](https://github.com/aviamastersgh/free-ai-russia/blob/main/docs/gigachat-api.md) |

## Если не работает

| Ошибка | Что проверить |
|---|---|
| `401` | Ключ скопирован целиком, без пробелов |
| `403` | Сервис не пускает из вашей страны или просит подтвердить аккаунт |
| `404` | Имя модели и адрес: лишний или пропущенный `/v1` |
| `429` | Закончился лимит: [что делать](limits.md) |

Ключ – это пароль. Если он попал на GitHub, удалите его в кабинете сервиса и создайте новый.

<p><a href="../README.md"><strong>← Весь список</strong></a></p>
