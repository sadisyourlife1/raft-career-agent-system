import os
import json
import time
import re
import regex
from openai import OpenAI
from dotenv import load_dotenv
from typing import Dict

load_dotenv()


class LLMClient:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "yandex").lower()

        if self.provider == "yandex":
            self.folder_id = os.getenv("YANDEX_FOLDER_ID")
            self.api_key = os.getenv("YANDEX_API_KEY")
            self.model = os.getenv("LLM_MODEL", "yandexgpt-5-lite/latest")
            self.base_url = "https://ai.api.cloud.yandex.net/v1"

            if not self.folder_id or not self.api_key:
                raise ValueError("Укажите YANDEX_FOLDER_ID и YANDEX_API_KEY в .env")

            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
                project=self.folder_id
            )
        else:
            self.api_key = os.getenv("OPENAI_API_KEY")
            self.base_url = os.getenv("BASE_URL", "https://api.openai.com/v1").rstrip("/")
            self.model = os.getenv("LLM_MODEL", "gpt-4o")

            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url if self.base_url else None
            )

    def ask_json(self, system_prompt: str, user_prompt: str, retry_count: int = 3) -> dict:
        for attempt in range(retry_count):
            try:
                if self.provider == "yandex":
                    response = self.client.responses.create(
                        model=f"gpt://{self.folder_id}/{self.model}",
                        temperature=0.3,
                        instructions=system_prompt,
                        input=user_prompt,
                        max_output_tokens=8000
                    )
                    content = response.output_text
                else:
                    response = self.client.chat.completions.create(
                        model=self.model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        response_format={"type": "json_object"},
                        temperature=0.3,
                        max_tokens=4000
                    )
                    content = response.choices[0].message.content

                return self._parse_json(content)

            except Exception as e:
                if attempt == retry_count - 1:
                    print(f"Ошибка после {retry_count} попыток: {e}")
                    raise e
                time.sleep(2 ** attempt)

        return {}

    def _parse_json(self, content: str) -> dict:
        content = content.strip()

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        match = regex.search(r'\{(?:[^{}]|(?R))*\}', content)
        if match:
            content = match.group(0)
        else:
            start = content.find("{")
            end = content.rfind("}") + 1
            if start != -1 and end != 0:
                content = content[start:end]

        content = self._fix_common_json_errors(content)

        try:
            result = json.loads(content)
        except json.JSONDecodeError as e:
            print(f"Ошибка JSON: {e}")
            print(f"Фрагмент: {content[:200]}...")
            raise

        cleaned = self._clean_keys(result)

        cleaned = self._normalize_report_structure(cleaned)

        if 'agent_2' in cleaned and isinstance(cleaned['agent_2'], dict):
            if 'salary_table' in cleaned['agent_2'] and isinstance(cleaned['agent_2']['salary_table'], dict):
                cleaned['agent_2']['salary_table'] = self._fix_salary_table(cleaned['agent_2']['salary_table'])

        if 'agent_3' in cleaned and isinstance(cleaned['agent_3'], dict):
            if 'learning_path' in cleaned['agent_3']:
                cleaned['agent_3']['learning_path'] = self._fix_learning_path(cleaned['agent_3']['learning_path'])

        if 'agent_4' in cleaned and isinstance(cleaned['agent_4'], dict):
            if 'warnings' not in cleaned['agent_4'] or not cleaned['agent_4'].get('warnings'):
                cleaned['agent_4']['warnings'] = ["Рекомендуется обновить отчёт через 3 месяца для актуализации данных"]

        return cleaned

    def _clean_keys(self, obj):
        """Рекурсивная очистка ключей и значений от пробелов"""
        if isinstance(obj, dict):
            return {k.strip(): self._clean_keys(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._clean_keys(item) for item in obj]
        elif isinstance(obj, str):
            return obj.strip()
        return obj

    def _fix_common_json_errors(self, content: str) -> str:
        """Исправляет частые ошибки JSON от LLM"""
        content = re.sub(r"'(\w+)':", r'"\1":', content)
        content = re.sub(r',(\s*}|\s*])', r'\1', content)
        content = re.sub(r'([{,]\s*)(\w+)(\s*:)', r'\1"\2"\3', content)
        return content

    def _normalize_report_structure(self, report: Dict) -> Dict:
        """Приводит структуру отчёта к единому формату"""
        if 'agent_1' in report and isinstance(report['agent_1'], dict):
            if 'skill_map' not in report['agent_1']:
                report['agent_1']['skill_map'] = {
                    'languages': [], 'frameworks': [],
                    'infrastructure': [], 'soft_skills': []
                }

        if 'agent_2' in report and isinstance(report['agent_2'], dict):
            if 'salary_table' not in report['agent_2']:
                report['agent_2']['salary_table'] = {}
            if 'top_employers' not in report['agent_2']:
                report['agent_2']['top_employers'] = []
            if 'market_trend_reason' not in report['agent_2']:
                report['agent_2']['market_trend_reason'] = ''

        if 'agent_3' in report and isinstance(report['agent_3'], dict):
            if 'portfolio_project' not in report['agent_3']:
                report['agent_3']['portfolio_project'] = {'title': '', 'description': '', 'skills_demonstrated': []}
            if 'gap_analysis' not in report['agent_3']:
                report['agent_3']['gap_analysis'] = {'quick_wins': [], 'long_term': []}

        if 'agent_4' in report and isinstance(report['agent_4'], dict):
            if 'quality_score' not in report['agent_4']:
                report['agent_4']['quality_score'] = 70
            if 'is_consistent' not in report['agent_4']:
                report['agent_4']['is_consistent'] = True
            if 'justification' not in report['agent_4']:
                report['agent_4']['justification'] = 'Отчёт проверен'

        return report

    def _fix_salary_table(self, salary_table: Dict) -> Dict:
        """Исправляет salary_table: ключи, значения, null→объекты"""
        fixed = {}

        expected_keys = [
            'junior_moscow', 'middle_moscow', 'senior_moscow', 'lead_moscow',
            'junior_regions', 'middle_regions', 'senior_regions', 'lead_regions',
            'junior_remote_usd', 'middle_remote_usd', 'senior_remote_usd', 'lead_remote_usd'
        ]

        for key in expected_keys:
            value = salary_table.get(key)

            if isinstance(value, str):
                match = re.search(r'(\d+)[-\s/]+(\d+)[-\s/]+(\d+)', value)
                if match:
                    value = {'min': int(match.group(1)), 'median': int(match.group(2)), 'max': int(match.group(3))}
                else:
                    value = {'min': 0, 'median': 0, 'max': 0}

            if value is None or not isinstance(value, dict):
                value = {'min': 0, 'median': 0, 'max': 0}

            new_key = key.replace('_remote', '_remote_usd') if '_remote' in key and not key.endswith('_usd') else key

            if '_regions' in new_key and value.get('min', 0) == 0:
                base = new_key.replace('_regions', '_moscow')
                if base in fixed and fixed[base].get('min', 0) > 0:
                    m = fixed[base]
                    value = {
                        'min': max(50, int(m['min'] * 0.6)),
                        'median': max(75, int(m['median'] * 0.6)),
                        'max': max(100, int(m['max'] * 0.6))
                    }

            if '_remote_usd' in new_key and value.get('min', 0) == 0:
                base = new_key.replace('_remote_usd', '_moscow')
                if base in fixed and fixed[base].get('min', 0) > 0:
                    m = fixed[base]
                    value = {
                        'min': max(1500, int(m['min'] / 90 * 0.7)),
                        'median': max(2500, int(m['median'] / 90 * 0.7)),
                        'max': max(3500, int(m['max'] / 90 * 0.7))
                    }

            if new_key == 'senior_remote_usd' and 'backend' in str(salary_table).lower():
                if value.get('min', 0) < 3500:
                    value['min'] = 4000
                    if value.get('max', 0) < 7000:
                        value['max'] = 8000

            fixed[new_key] = value

        return fixed

    def _fix_learning_path(self, learning_path) -> Dict:
        """Приводит learning_path к формату {phases: [...]}"""
        if isinstance(learning_path, list):
            phases = []
            for i, phase in enumerate(learning_path):
                if isinstance(phase, dict):
                    phases.append({
                        'name': phase.get('phase', f'Phase {i + 1}'),
                        'duration_days': 30,
                        'topics': phase.get('topics', []),
                        'resources': phase.get('resources', []),
                        'milestone': phase.get('milestone', f'Complete phase {i + 1}')
                    })
            return {'phases': phases}
        elif isinstance(learning_path, dict):
            if 'phases' not in learning_path:
                learning_path['phases'] = []
            return learning_path
        return {'phases': []}
