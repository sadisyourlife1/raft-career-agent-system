import argparse
import json
import os
import re
from datetime import datetime
from dotenv import load_dotenv

from utils.llm_client import LLMClient
from utils.report_generator import generate_markdown

load_dotenv()


def sanitize_filename(role: str) -> str:
    name = re.sub(r'[^a-zA-Z0-9]+', '_', role.lower().strip())
    name = re.sub(r'_+', '_', name).strip('_')
    return name[:50]


def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Career Analysis System")
    parser.add_argument("--role", type=str, required=True, help="Specialty name")
    parser.add_argument("--output-dir", type=str, default="examples",
                        help="Output directory (default: examples)")
    parser.add_argument("--filename", type=str, default=None,
                        help="Custom filename prefix (optional)")
    args = parser.parse_args()

    print(f"Запуск анализа для роли: {args.role}")

    os.makedirs(args.output_dir, exist_ok=True)

    llm = LLMClient()
    logs = []
    report_data = {"role": args.role, "generated_at": datetime.now().isoformat()}
    context = {"role": args.role}

    print("Агент 1: Аналитик рынка...")
    try:
        from agents.analyst import MarketAnalystAgent
        agent1 = MarketAnalystAgent(llm)
        res1 = agent1.run(context)
        report_data["agent_1"] = res1
        context["agent_1"] = res1
        logs.append("Agent 1 completed successfully")
        print("Готово")
    except Exception as e:
        logs.append(f"Agent 1 failed: {str(e)}")
        print(f"Ошибка: {e}")
        return

    print("Агент 2: Оценщик зарплат...")
    try:
        from agents.salary import SalaryEvaluatorAgent
        agent2 = SalaryEvaluatorAgent(llm)
        res2 = agent2.run(context)
        report_data["agent_2"] = res2
        context["agent_2"] = res2
        logs.append("Agent 2 completed successfully")
        print("Готово")
    except Exception as e:
        logs.append(f"Agent 2 failed: {str(e)}")
        print(f"Ошибка: {e}")
        return

    print("Агент 3: Карьерный советник...")
    try:
        from agents.advisor import CareerAdvisorAgent
        agent3 = CareerAdvisorAgent(llm)
        res3 = agent3.run(context)
        report_data["agent_3"] = res3
        context["agent_3"] = res3
        logs.append("Agent 3 completed successfully")
        print("Готово")
    except Exception as e:
        logs.append(f"Agent 3 failed: {str(e)}")
        print(f"Ошибка: {e}")
        return

    print("Агент 4: Критик...")
    try:
        from agents.critic import CriticAgent
        agent4 = CriticAgent(llm)
        res4 = agent4.run(context)
        report_data["agent_4"] = res4
        logs.append("Agent 4 completed successfully")
        print("Готово")
    except Exception as e:
        logs.append(f"Agent 4 failed: {str(e)}")
        print(f"Ошибка: {e}")
        return

    report_data["logs"] = logs

    if args.filename:
        base_name = args.filename
    else:
        base_name = sanitize_filename(args.role)

    json_path = os.path.join(args.output_dir, f"{base_name}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2, ensure_ascii=False)
    print(f"JSON: {json_path}")

    md_content = generate_markdown(report_data)
    md_path = os.path.join(args.output_dir, f"{base_name}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"Markdown: {md_path}")

    quality = report_data.get("agent_4", {}).get("quality_score", "N/A")
    consistent = report_data.get("agent_4", {}).get("is_consistent", False)
    print(f"\nКачество отчёта: {quality}/100")
    print(f"Согласованность: {'Yes' if consistent else 'No'}")
    print(f"Файлы сохранены в: {args.output_dir}/")


if __name__ == "__main__":
    main()
