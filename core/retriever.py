import json
from pathlib import Path
from typing import List

from core.schemas import EvidenceItem, EvidencePack, TaskCard


BASE_DIR = Path(__file__).resolve().parent.parent
ENTERPRISE_DATA_PATH = BASE_DIR / "data" / "enterprise_knowledge.json"
INDUSTRY_DATA_PATH = BASE_DIR / "data" / "industry_news.json"


def _load_items(path: Path) -> List[EvidenceItem]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return [EvidenceItem(**item) for item in data]


def _score_item(task_card: TaskCard, item: EvidenceItem) -> int:
    query_text = f"{task_card.topic} {task_card.article_type} {task_card.audience} {' '.join(task_card.key_points)}"
    score = 0

    for token in query_text.lower().split():
        if token and token in item.title.lower():
            score += 3
        if token and token in item.content.lower():
            score += 2

    for tag in item.tags:
        if tag in task_card.topic or tag in task_card.audience:
            score += 4
        if tag in "".join(task_card.key_points):
            score += 2

    if task_card.article_type == "技术型" and item.category in ["工艺原理", "产品参数", "技术"]:
        score += 3
    if task_card.article_type == "政策型" and item.category == "政策":
        score += 3
    if task_card.article_type == "事件型" and item.category == "事件":
        score += 3

    return score


def retrieve_evidence(task_card: TaskCard) -> EvidencePack:
    enterprise_items = _load_items(ENTERPRISE_DATA_PATH)
    industry_items = _load_items(INDUSTRY_DATA_PATH)

    enterprise_ranked = sorted(
        enterprise_items,
        key=lambda item: _score_item(task_card, item),
        reverse=True,
    )
    industry_ranked = sorted(
        industry_items,
        key=lambda item: _score_item(task_card, item),
        reverse=True,
    )

    selected_enterprise = [item for item in enterprise_ranked if _score_item(task_card, item) > 0][:3]
    selected_industry = [item for item in industry_ranked if _score_item(task_card, item) > 0][:2]

    return EvidencePack(
        enterprise_items=selected_enterprise,
        industry_items=selected_industry,
        retrieval_reason=f"围绕主题“{task_card.topic}”匹配企业知识与行业资讯，优先选择与文章类型和关键点相关的证据。",
    )
