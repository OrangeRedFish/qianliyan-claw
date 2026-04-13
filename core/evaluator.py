from core.model_client import evaluate_article
from core.schemas import ArticleResult, EvaluationResult, EvidencePack


def evaluate_article_result(
    article_result: ArticleResult,
    evidence_pack: EvidencePack,
) -> EvaluationResult:
    return evaluate_article(article_result, evidence_pack)
