import json
import os
from pathlib import Path

from dotenv import load_dotenv

from core.schemas import ArticleResult, EvaluationResult, EvidencePack, TaskCard

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

try:
    from sparkai.llm.llm import ChatSparkLLM
    from sparkai.core.messages import ChatMessage
except ImportError:
    ChatSparkLLM = None
    ChatMessage = None


_LAST_GENERATION_INFO = {
    "provider": "spark",
    "model": os.getenv("SPARK_API_DOMAIN", "unknown"),
    "mode": "unknown",
    "message": "",
}


def get_runtime_status() -> dict:
    return dict(_LAST_GENERATION_INFO)


def _set_status(mode: str, message: str = "") -> None:
    _LAST_GENERATION_INFO["provider"] = os.getenv("LLM_PROVIDER", "spark")
    _LAST_GENERATION_INFO["model"] = os.getenv("SPARK_API_DOMAIN", "unknown")
    _LAST_GENERATION_INFO["mode"] = mode
    _LAST_GENERATION_INFO["message"] = message


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _evidence_text(evidence_pack: EvidencePack) -> str:
    all_items = evidence_pack.enterprise_items + evidence_pack.industry_items
    lines = []
    for item in all_items:
        lines.append(
            f"[{item.id}] 标题: {item.title}\n来源: {item.source}\n分类: {item.category}\n内容: {item.content}"
        )
    return "\n\n".join(lines)


def _fallback_generate(task_card: TaskCard, evidence_pack: EvidencePack) -> ArticleResult:
    cited_ids = [item.id for item in evidence_pack.enterprise_items + evidence_pack.industry_items]
    _set_status("fallback", "文章生成回退到本地模板。")
    return ArticleResult(
        titles=[
            f"{task_card.topic}：从行业痛点到解决方案的系统化思考",
            f"围绕{task_card.topic}，工业环保企业该怎样讲清技术价值？",
            f"{task_card.topic}背后，企业内容运营应突出哪些核心信息？",
        ],
        summary=f"围绕“{task_card.topic}”，本文结合企业知识与行业资讯进行内容生成。",
        body=f"这是围绕“{task_card.topic}”生成的演示正文，可在接入真实模型后替换为大模型输出。",
        cta=f"如果你希望围绕“{task_card.topic}”继续扩展内容方案，欢迎进一步交流。",
        image_suggestion="建议使用设备示意图、应用场景图和指标信息图组合。",
        cited_evidence_ids=cited_ids,
    )


def _fallback_evaluate(article_result: ArticleResult, evidence_pack: EvidencePack) -> EvaluationResult:
    return EvaluationResult(
        readability_score=80,
        professionalism_score=85,
        evidence_score=88,
        brand_score=84,
        total_score=84,
        issues=["当前为回退模式评分，建议接入真实模型后获得更稳定的评估结果。"],
        revision_suggestion="建议接入真实模型并补充更具体的证据绑定。"
    )


def _build_spark_client():
    if ChatSparkLLM is None:
        return None

    app_id = _env("SPARK_APP_ID")
    api_key = _env("SPARK_API_KEY")
    api_secret = _env("SPARK_API_SECRET")
    domain = _env("SPARK_API_DOMAIN", "4.0Ultra")
    api_url = _env("SPARK_API_URL", "wss://spark-api.xf-yun.com/v4.0/chat")
    temperature = float(_env("SPARK_TEMPERATURE", "0.1"))

    if not app_id or not api_key or not api_secret:
        return None

    return ChatSparkLLM(
        spark_app_id=app_id,
        spark_api_key=api_key,
        spark_api_secret=api_secret,
        spark_llm_domain=domain,
        spark_api_url=api_url,
        temperature=temperature,
        streaming=False,
    )


def _call_spark_json(prompt: str) -> dict:
    client = _build_spark_client()
    if client is None or ChatMessage is None:
        raise RuntimeError("Spark client not configured")

    messages = [ChatMessage(role="user", content=prompt)]
    response = client.generate([messages], callbacks=[])
    text = response.generations[0][0].text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start:end + 1])
        raise


def generate_article(task_card: TaskCard, evidence_pack: EvidencePack) -> ArticleResult:
    provider = _env("LLM_PROVIDER", "spark")

    if provider != "spark":
        return _fallback_generate(task_card, evidence_pack)

    prompt = f"""
你是工业环保企业公众号内容策划助手。请基于任务卡和证据，输出严格 JSON，不要输出 markdown，不要输出解释。

字段要求：
titles: JSON数组，长度必须为3，每个元素是字符串
summary: 字符串
body: 字符串
cta: 字符串
image_suggestion: 字符串
cited_evidence_ids: JSON数组，元素必须是字符串，且只能从提供的证据ID中选择

任务卡：
主题: {task_card.topic}
类型: {task_card.article_type}
受众: {task_card.audience}
写作角度: {task_card.angle}
关键点: {", ".join(task_card.key_points)}

证据：
{_evidence_text(evidence_pack)}

要求：
1. 内容专业可信，适合工业环保企业公众号
2. 不夸张，不虚构
3. 正文尽量引用证据中的事实
4. cited_evidence_ids 只能填写给出的证据ID
""".strip()

    try:
        data = _call_spark_json(prompt)
        result = ArticleResult(**data)
        _set_status("spark", "文章由 Spark 实时生成。")
        return result
    except Exception as e:
        print("SPARK_GENERATE_ERROR:", type(e).__name__, str(e))
        return _fallback_generate(task_card, evidence_pack)


def evaluate_article(article_result: ArticleResult, evidence_pack: EvidencePack) -> EvaluationResult:
    provider = _env("LLM_PROVIDER", "spark")

    if provider != "spark":
        return _fallback_evaluate(article_result, evidence_pack)

    prompt = f"""
你是工业环保内容质量评估器。请根据文章和证据输出严格 JSON，不要输出 markdown，不要输出解释。

字段要求：
readability_score: 整数
professionalism_score: 整数
evidence_score: 整数
brand_score: 整数
total_score: 整数
issues: 字符串数组
revision_suggestion: 字符串

文章标题：
{article_result.titles}

摘要：
{article_result.summary}

正文：
{article_result.body}

CTA：
{article_result.cta}

证据：
{_evidence_text(evidence_pack)}

要求：
1. 所有分数范围 0-100
2. 从可读性、专业性、证据充分性、品牌一致性四个维度评分
3. total_score 给出综合结果
4. 问题和建议要具体
""".strip()

    try:
        data = _call_spark_json(prompt)
        return EvaluationResult(**data)
    except Exception:
        return _fallback_evaluate(article_result, evidence_pack)
