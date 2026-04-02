from agents.base import BaseAgent


class CareerAdvisorAgent(BaseAgent):
    def get_system_prompt(self) -> str:
        return """Ты — персональный карьерный наставник в IT.
    Преврати анализ рынка в понятный план развития.

    Построй рекомендацию как дорожную карту из трёх этапов:
    1. Фундамент (база)
    2. Практика (применение)
    3. Портфолио (результат для работодателя)

    Для каждого этапа укажи:
    - Название, длительность (30 дней), темы
    - Ресурсы (минимум 2: название, тип, ссылка)
    - Измеримый результат (milestone)

    Дополнительно:
    - gap_analysis: что можно сделать быстро, а что потребует месяцев
    - portfolio_project: конкретная идея с технологиями из профиля

    Формат:
    Верни JSON с ключом learning_path, внутри которого массив phases.
    Убедись, что portfolio_project содержит skills_demonstrated (минимум 3 технологии).

    Важно: Строго JSON, без Markdown."""

    def get_user_prompt(self, context: dict) -> str:
        role = context.get('role')
        skills = context.get('agent_1')
        salary = context.get('agent_2')
        return f"Составь план развития для {role}. Данные: навыки={str(skills)[:300]}, зарплаты={str(salary)[:300]}."
