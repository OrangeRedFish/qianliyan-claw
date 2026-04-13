from typing import List, Literal

from pydantic import BaseModel, Field


ArticleType = Literal["技术型", "政策型", "事件型"]
EvidenceType = Literal["enterprise", "industry"]


class UserInput(BaseModel):
    topic: str = Field(..., description="用户输入的推广主题")
    article_type: ArticleType = Field(..., description="文章类型")
    audience: str = Field(..., description="目标受众")


class TaskCard(BaseModel):
    topic: str
    article_type: ArticleType
    audience: str
    angle: str
    key_points: List[str]


class EvidenceItem(BaseModel):
    id: str
    title: str
    source: str
    date: str
    content: str
    category: str
    tags: List[str]
    evidence_type: EvidenceType


class EvidencePack(BaseModel):
    enterprise_items: List[EvidenceItem]
    industry_items: List[EvidenceItem]
    retrieval_reason: str


class ArticleResult(BaseModel):
    titles: List[str]
    summary: str
    body: str
    cta: str
    image_suggestion: str
    cited_evidence_ids: List[str]


class EvaluationResult(BaseModel):
    readability_score: int
    professionalism_score: int
    evidence_score: int
    brand_score: int
    total_score: int
    issues: List[str]
    revision_suggestion: str
