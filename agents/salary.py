from agents.base import BaseAgent


class SalaryEvaluatorAgent(BaseAgent):
    def get_system_prompt(self) -> str:
        return """Ты — эксперт по компенсациям в технологическом секторе.
    На основе профиля навыков подготовь реалистичную картину вознаграждения.

    Твой анализ должен помочь соискателю:
    • Понять доход в зависимости от опыта и локации
    • Учесть региональные особенности (Москва, Регионы РФ, Удалёнка в USD)
    • Увидеть динамику рынка

    Структура данных:
    Для интеграции с системой, пожалуйста, используй следующий формат:
    - salary_table: объект, где ключи — это комбинации уровня и локации (например, junior_moscow, senior_remote_usd)
    - Значения: обязательно объекты {min, median, max}, а не строки или диапазоны
    - top_employers: список из 3-5 компаний
    - market_trend и market_trend_reason: оценка направления рынка

    Пример значения: "junior_moscow": {"min": 80, "median": 120, "max": 150}

    Важно: Верни ТОЛЬКО JSON. Никаких заголовков и пояснений."""

    def get_user_prompt(self, context: dict) -> str:
        role = context.get('role', 'Unknown')
        skills = context.get('agent_1', {}).get('skill_map', {})
        return f"Оцени зарплаты для {role}. Навыки: {str(skills)[:500]}..."
