from pydantic import BaseModel, Field
from typing import List, Dict


class SkillItem(BaseModel):
    name: str
    level: str  # critical, important, nice-to-have
    trend: str  # growing, stable, declining


class SkillMap(BaseModel):
    languages: List[SkillItem]
    frameworks: List[SkillItem]
    infrastructure: List[SkillItem]
    soft_skills: List[SkillItem]


class SalaryRow(BaseModel):
    min: int
    median: int
    max: int


class SalaryTable(BaseModel):
    junior_moscow: SalaryRow
    middle_moscow: SalaryRow
    senior_moscow: SalaryRow
    lead_moscow: SalaryRow
    junior_regions: SalaryRow
    middle_regions: SalaryRow
    senior_regions: SalaryRow
    lead_regions: SalaryRow
    junior_remote_usd: SalaryRow
    middle_remote_usd: SalaryRow
    senior_remote_usd: SalaryRow
    lead_remote_usd: SalaryRow


class Phase(BaseModel):
    name: str
    duration_days: int
    topics: List[str]
    resources: List[Dict[str, str]]  # {name, type, url}
    milestone: str


class LearningPath(BaseModel):
    phases: List[Phase]


class GapAnalysis(BaseModel):
    quick_wins: List[str]
    long_term: List[str]


class PortfolioProject(BaseModel):
    title: str
    description: str
    skills_demonstrated: List[str]


class Agent1Output(BaseModel):
    skill_map: SkillMap


class Agent2Output(BaseModel):
    salary_table: SalaryTable
    market_trend: str
    market_trend_reason: str
    top_employers: List[str]


class Agent3Output(BaseModel):
    learning_path: LearningPath
    gap_analysis: GapAnalysis
    portfolio_project: PortfolioProject


class Agent4Output(BaseModel):
    quality_score: int = Field(ge=0, le=100)
    warnings: List[str]
    is_consistent: bool
    justification: str


class FinalReport(BaseModel):
    role: str
    generated_at: str
    logs: List[str]
    agent_1: Agent1Output
    agent_2: Agent2Output
    agent_3: Agent3Output
    agent_4: Agent4Output
