from typing import Dict, Any


def _get_salary_row(salary_table: Dict, level: str, region_key: str) -> Dict[str, int]:
    """Гибко получает данные о зарплате, пробуя разные варианты ключей"""
    possible_keys = [
        f"{level}_{region_key}",
        f"{level}_{region_key}_rf",
        f"{level}_{region_key} ",
        f" {level}_{region_key}",
        f"{level}_{region_key.rstrip('s')}",
        f"{level}_{region_key.rstrip('s')}_rf",
    ]

    for key in possible_keys:
        key_clean = key.strip()
        if key_clean in salary_table:
            value = salary_table[key_clean]
            if isinstance(value, dict):
                return {
                    'min': value.get('min', 0),
                    'median': value.get('median', 0),
                    'max': value.get('max', 0)
                }
        if key in salary_table:
            value = salary_table[key]
            if isinstance(value, dict):
                return {
                    'min': value.get('min', 0),
                    'median': value.get('median', 0),
                    'max': value.get('max', 0)
                }

    return {"min": 0, "median": 0, "max": 0}


def _get_learning_path_phases(learning_path) -> list:
    """Приводит learning_path к списку фаз"""
    if isinstance(learning_path, list):
        phases = []
        for i, phase in enumerate(learning_path):
            if isinstance(phase, dict):
                phases.append({
                    'name': phase.get('name', f'Фаза {i + 1}'),
                    'duration_days': phase.get('duration', phase.get('duration_days', 30)),
                    'topics': phase.get('topics', []),
                    'resources': phase.get('resources', []),
                    'milestone': phase.get('milestone', '')
                })
        return phases
    elif isinstance(learning_path, dict):
        return learning_path.get('phases', [])
    return []


def generate_markdown(report: Dict[str, Any]) -> str:
    md = f"# Карьерный отчёт: {report.get('role', 'Unknown').strip()}\n\n"
    md += f"*Сгенерировано: {report.get('generated_at', 'N/A').strip()}*\n\n"

    md += "## 1. Анализ навыков (Skill Map)\n"
    agent1 = report.get('agent_1', {})
    if isinstance(agent1, dict):
        sm = agent1.get('skill_map', {})
        if isinstance(sm, dict):
            for category, skills in sm.items():
                if isinstance(skills, list):
                    md += f"### {category.strip().capitalize()}\n"
                    for s in skills:
                        if isinstance(s, dict):
                            name = s.get('name', 'Unknown').strip()
                            level = s.get('level', 'unknown').strip()
                            trend = s.get('trend', 'unknown').strip()
                            md += f"- **{name}**: {level} ({trend})\n"
                    md += "\n"

    md += "## 2. Зарплаты и Рынок\n"
    agent2 = report.get('agent_2', {})
    if isinstance(agent2, dict):
        trend = agent2.get('market_trend', 'N/A').strip() if isinstance(agent2.get('market_trend'), str) else 'N/A'
        reason = agent2.get('market_trend_reason', '').strip() if isinstance(agent2.get('market_trend_reason'),
                                                                             str) else ''
        md += f"**Тренд рынка:** {trend} ({reason})\n\n"

        top_employers = agent2.get('top_employers', [])
        if isinstance(top_employers, list) and top_employers:
            employers_clean = [e.strip() if isinstance(e, str) else str(e) for e in top_employers]
            md += "**Топ работодатели:** " + ", ".join(employers_clean) + "\n\n"

        md += "| Грейд | Москва (мин/мед/макс) | Регионы (мин/мед/макс) | Remote USD (мин/мед/макс) |\n"
        md += "|---|---|---|---|\n"

        st = agent2.get('salary_table', {})
        if isinstance(st, dict):
            for level in ['junior', 'middle', 'senior', 'lead']:
                m = _get_salary_row(st, level, 'moscow')
                r = _get_salary_row(st, level, 'regions')
                u = _get_salary_row(st, level, 'remote_usd')

                md += f"{level.capitalize()} | {m['min']}/{m['median']}/{m['max']} | {r['min']}/{r['median']}/{r['max']} | {u['min']}/{u['median']}/{u['max']} |\n"

    md += "\n## 3. Карьерный план\n"
    agent3 = report.get('agent_3', {})
    if isinstance(agent3, dict):
        learning_path = agent3.get('learning_path', {})
        phases = _get_learning_path_phases(learning_path)

        for phase in phases:
            if isinstance(phase, dict):
                name = phase.get('name', 'Фаза').strip() if isinstance(phase.get('name'), str) else 'Фаза'
                duration = phase.get('duration_days', phase.get('duration', 30))
                if isinstance(duration, str):
                    duration = duration.replace(' дней', '').replace('дней', '').strip()
                milestone = phase.get('milestone', '').strip() if isinstance(phase.get('milestone'), str) else ''

                md += f"### {name} ({duration} дней)\n"
                if milestone:
                    md += f"**Цель:** {milestone}\n"

                resources = phase.get('resources', [])
                if isinstance(resources, list):
                    for res in resources:
                        if isinstance(res, dict):
                            res_name = res.get('name', 'Resource').strip() if isinstance(res.get('name'),
                                                                                         str) else 'Resource'
                            res_type = res.get('type', 'link').strip() if isinstance(res.get('type'), str) else 'link'
                            res_url = res.get('url', res.get('link', '#')).strip() if isinstance(
                                res.get('url') or res.get('link'), str) else '#'
                            md += f"- [{res_name}]({res_url}) ({res_type})\n"
                md += "\n"

        pp = agent3.get('portfolio_project', {})
        if isinstance(pp, dict) and pp:
            md += "\n### Проект для портфолио\n"
            title = pp.get('title', pp.get('name', 'Project')).strip() if isinstance(pp.get('title') or pp.get('name'),
                                                                                     str) else 'Project'
            desc = pp.get('description', '').strip() if isinstance(pp.get('description'), str) else ''
            md += f"**{title}**: {desc}\n"
            skills = pp.get('skills_demonstrated', [])
            if isinstance(skills, list) and skills:
                skills_clean = [s.strip() if isinstance(s, str) else str(s) for s in skills]
                md += f"**Технологии:** {', '.join(skills_clean)}\n"

        gap = agent3.get('gap_analysis', {})
        if isinstance(gap, dict) and gap:
            md += "\n### Анализ разрывов в навыках\n"
            quick = gap.get('quick_wins', [])
            long = gap.get('long_term', [])
            if isinstance(quick, list) and quick:
                md += "**Быстрые победы (2-4 нед.):**\n"
                for item in quick:
                    md += f"- {item.strip() if isinstance(item, str) else item}\n"
            if isinstance(long, list) and long:
                md += "**Долгосрочные цели (3+ мес.):**\n"
                for item in long:
                    md += f"- {item.strip() if isinstance(item, str) else item}\n"

    md += "\n## 4. Верификация\n"
    v = report.get('agent_4', {})
    if isinstance(v, dict):
        score = v.get('quality_score', 'N/A')
        md += f"**Оценка качества:** {score}/100\n"

        is_consistent = v.get('is_consistent', False)
        md += f"**Согласованность:** {'Yes' if is_consistent else 'No'}\n"

        warnings = v.get('warnings', [])
        if isinstance(warnings, list) and warnings:
            md += "**Предупреждения:**\n"
            for w in warnings:
                md += f"- {w.strip() if isinstance(w, str) else w}\n"

        justification = v.get('justification', '')
        if justification:
            md += f"**Обоснование:** {justification.strip() if isinstance(justification, str) else justification}\n"

    return md
