<!-- page: title=Обработка таблицы нейросетью: разбор отзывов через бесплатный API | desc=Как прогнать таблицу CSV через бесплатный LLM API на Python: темы отзывов, пауза между запросами, продолжение после сбоя. Готовый код. | short=Разбор отзывов | group=Готовые решения | n=15 | date=2027-01-01 -->
# Разбор отзывов нейросетью: таблица на входе, таблица на выходе

Программа читает `otzyvy.csv`, для каждой строки спрашивает модель и записывает тему и настроение. Если лимит закончится на середине, при следующем запуске она продолжит с того же места.

## Исходный файл

Нужен столбец `text`, кодировка UTF-8:

```text
text
Привезли быстро, упаковка целая
Ждал курьера три часа, никто не позвонил
```

## Код

```python
import csv
import os
import time
from pathlib import Path

from openai import OpenAI

client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"], max_retries=5)
THEMES = "доставка, качество, цена, поддержка, другое"
ready = Path("gotovo.csv")
done = sum(1 for _ in csv.reader(ready.open(encoding="utf-8"))) if ready.exists() else 0

with open("otzyvy.csv", encoding="utf-8") as source, ready.open("a", encoding="utf-8", newline="") as target:
    writer = csv.writer(target)
    for number, row in enumerate(csv.DictReader(source)):
        if number < done:
            continue
        answer = client.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            messages=[{"role": "user", "content": (
                f"Определи тему отзыва ({THEMES}) и настроение (хорошее, плохое). "
                f"Ответь двумя словами через запятую.\nОтзыв: {row['text']}"
            )}],
            max_tokens=200,
            temperature=0,
        )
        writer.writerow([row["text"], (answer.choices[0].message.content or "").strip().lower()])
        target.flush()
        print(number + 1, "готово")
        time.sleep(4)  # 15 запросов в минуту
```

Паузу подберите по столбцу «Лимит»: 60 секунд разделите на число запросов в минуту.

## Проверьте качество

1. Разберите вручную 30 строк.
2. Сравните с ответами модели.
3. Если совпало меньше 27, уточните темы и добавьте в запрос два примера.

Рассуждающие модели тратят токены на размышление. Если ответ пустой, увеличьте `max_tokens`.

## Вопросы и ответы

**Можно ли отправить сразу 20 отзывов одним запросом?** Да, это экономит лимит запросов. Пронумеруйте их и попросите ответить списком с теми же номерами, затем проверьте, что номеров столько же.

**Зачем `temperature=0`?** Ответы становятся стабильнее: один и тот же отзыв чаще получает ту же тему.

**А если в отзывах имена и телефоны?** Замените их до отправки или возьмите [модель на своём компьютере](https://github.com/aviamastersgh/free-ai-russia/blob/main/docs/local.md).

<p><a href="../README.md"><strong>← Весь список</strong></a></p>
