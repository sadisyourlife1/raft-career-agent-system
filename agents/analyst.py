from agents.base import BaseAgent


class MarketAnalystAgent(BaseAgent):
    def get_system_prompt(self) -> str:
        return """Ты — старший аналитик карьерного рынка IT.
    Твоя задача — выделить навыки для соискателя и оценить их актуальность.

    Подойди к задаче профессионально:
    • Раздели навыки на группы: языки, фреймворки, инфраструктура, личные качества
    • Оцени важность каждого (критично, важно, будет плюсом)
    • Отметь тренд (растёт, стабилен, снижается)

    Формат ответа:
    Пожалуйста, верни результат в виде JSON-объекта с ключом skill_map.
    Внутри skill_map используй ключи без пробелов: languages, frameworks, infrastructure, soft_skills.
    Каждый навык должен содержать name, level и trend.

    Важно: Никакого текста до или после JSON. Начинай ответ с {"""

    def get_user_prompt(self, context: dict) -> str:
        role = context.get('role', 'Unknown')
        return f"Проанализируй рынок для специальности: {role}. Составь skill_map."
