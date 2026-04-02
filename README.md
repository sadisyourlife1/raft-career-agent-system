#  Raft Career Agent

**Мультиагентная система анализа карьерного рынка IT**

---

##  Команда запуска

```bash
python main.py --role "<Название специальности>"
```
**Примеры:**
```bash
python main.py --role "Backend Python Developer"
python main.py --role "ML Engineer"
python main.py --role "iOS Developer (Swift)"
```
**Результат:** В папке examples/ создаются файлы report.json и report.md

---

# Настройка
```bash
# 1. Установка зависимостей
pip install -r requirements.txt

# 2. Настройка переменных окружения
cp .env.example .env
# Отредактируйте .env и добавьте ваш API-ключ
```

---

# Архитектура агентов
Система состоит из 4 агентов, вызываемых строго последовательно.

## Агент 1: Аналитик рынка
Выделяет hard skills и soft skills. Для каждого навыка определяет:

• Востребованность: critical / important / nice-to-have

• Тренд: growing / stable / declining

## Агент 2: Оценщик зарплат
Формирует таблицу зарплат: грейды Junior / Middle / Senior / Lead × регионы Москва / Регионы РФ / Remote USD.

• Для каждой ячейки три числа: min, median, max (тыс. руб. или USD)

• Поле market_trend: growing / stable / declining + обоснование

• Поле top_employers: список из 3–5 реальных компаний

## Агент 3: Карьерный советник
Строит план развития: 3 фазы по 30 дней.

• Каждая фаза: список тем, ≥ 2 ресурсов (название + тип + ссылка), ожидаемый milestone

• gap_analysis: quick_wins (2–4 нед.) и long_term (3+ месяца)

• portfolio_project: конкретная идея с названием, описанием и технологиями

## Агент 4: Критик и верификатор
Проверяет согласованность данных (зарплаты ↔ навыки, тренды ↔ обучение).

• quality_score: целое число от 0 до 100 + обоснование

• warnings: массив предупреждений (минимум 1 элемент)

• is_consistent: булево значение — итоговый вердикт