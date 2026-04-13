from core.model_client import generate_article
from core.schemas import ArticleResult, EvidencePack, TaskCard


def write_article(task_card: TaskCard, evidence_pack: EvidencePack) -> ArticleResult:
    return generate_article(task_card, evidence_pack)
