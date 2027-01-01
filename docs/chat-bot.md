<!-- page: title=Чат-бот на бесплатном LLM API: память, роль и потоковый ответ на Python | desc=Готовый чат-бот на Python для любого сервиса в формате OpenAI: помнит разговор, отвечает по частям и не превышает контекст. Один файл. | short=Чат-бот с памятью | group=Готовые решения | n=5 | date=2027-01-01 -->
# Чат-бот с памятью на бесплатном API: один файл на Python

Модель не помнит прошлые сообщения: программа каждый раз отправляет их заново. Поэтому память бота – это список реплик, который нужно вовремя подрезать.

## Подготовка

```bash
pip install openai
export LLM_BASE_URL="Base URL сервиса"
export LLM_API_KEY="ваш ключ"
export LLM_MODEL="имя модели"
```

Адрес и модель возьмите в [списке](../README.md). Как получить ключ, сказано в [первом запросе](quick-start.md).

## Код

```python
import os
from openai import OpenAI, RateLimitError

ROLE = "Ты помощник цветочного магазина. Отвечай по-русски, не длиннее трёх предложений."
KEEP = 12  # столько последних реплик помнит бот

client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"], max_retries=3)
history = []

while question := input("Вы: ").strip():
    history.append({"role": "user", "content": question})
    try:
        stream = client.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            messages=[{"role": "system", "content": ROLE}, *history[-KEEP:]],
            max_tokens=400,
            stream=True,
        )
        answer = ""
        print("Бот: ", end="")
        for part in stream:
            text = part.choices[0].delta.content or "" if part.choices else ""
            answer += text
            print(text, end="", flush=True)
        print()
        history.append({"role": "assistant", "content": answer})
    except RateLimitError:
        history.pop()
        print("Лимит закончился, подождите минуту")
```

Пустая строка завершает разговор.

## Что поменять под себя

- **ROLE** – кто отвечает, каким тоном и чего не делает.
- **KEEP** – меньше реплик, меньше токенов. Для длинных бесед просите модель раз в 20 сообщений сжать историю в пять строк.
- **max_tokens** – предел ответа. Если фразы обрываются, увеличьте.

## Подключить к Telegram

Логика та же, но у каждого человека своя история: храните словарь `{номер_чата: [реплики]}`. Готовый бот с GigaChat: [инструкция](https://github.com/aviamastersgh/free-ai-russia/blob/main/docs/telegram-bot.md).

## Вопросы и ответы

**Почему бот забывает начало разговора?** Сработал `KEEP`. Увеличьте его или храните важные факты в `ROLE`.

**Почему ответ приходит на английском?** Допишите в роль «Отвечай только по-русски». Если не помогло, возьмите модель крупнее.

**Можно ли пустить на бесплатный ключ посетителей сайта?** Проверьте условия сервиса и ограничьте число вопросов на человека. Ключ держите на сервере, не в коде страницы.

<p><a href="../README.md"><strong>← Весь список</strong></a></p>
