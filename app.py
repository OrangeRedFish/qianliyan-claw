import streamlit as st

from core.evaluator import evaluate_article_result
from core.model_client import get_runtime_status
from core.planner import plan_task
from core.retriever import retrieve_evidence
from core.schemas import UserInput
from core.writer import write_article


st.set_page_config(page_title="千里眼claw Demo", layout="wide")


def build_markdown(task_card, article_result, evaluation_result) -> str:
    lines = []
    lines.append(f"# {article_result.titles[0]}")
    lines.append("")
    lines.append("## 候选标题")
    for idx, title in enumerate(article_result.titles, start=1):
        lines.append(f"{idx}. {title}")
    lines.append("")
    lines.append("## 摘要")
    lines.append(article_result.summary)
    lines.append("")
    lines.append("## 正文")
    lines.append(article_result.body)
    lines.append("")
    lines.append("## 结尾 CTA")
    lines.append(article_result.cta)
    lines.append("")
    lines.append("## 配图建议")
    lines.append(article_result.image_suggestion)
    lines.append("")
    lines.append("## 任务信息")
    lines.append(f"- 主题：{task_card.topic}")
    lines.append(f"- 类型：{task_card.article_type}")
    lines.append(f"- 受众：{task_card.audience}")
    lines.append("")
    lines.append("## 质量评估")
    lines.append(f"- 总分：{evaluation_result.total_score}")
    lines.append(f"- 可读性：{evaluation_result.readability_score}")
    lines.append(f"- 专业性：{evaluation_result.professionalism_score}")
    lines.append(f"- 证据充分性：{evaluation_result.evidence_score}")
    lines.append(f"- 品牌一致性：{evaluation_result.brand_score}")
    lines.append("")
    lines.append("## 引用证据 ID")
    for evidence_id in article_result.cited_evidence_ids:
        lines.append(f"- {evidence_id}")
    lines.append("")
    lines.append("## 改写建议")
    lines.append(evaluation_result.revision_suggestion)
    return "\n".join(lines)


def run_generation(topic: str, article_type: str, audience: str) -> None:
    user_input = UserInput(
        topic=topic,
        article_type=article_type,
        audience=audience,
    )

    task_card = plan_task(user_input)
    evidence_pack = retrieve_evidence(task_card)

    if len(evidence_pack.enterprise_items) < 2 or len(evidence_pack.industry_items) < 1:
        st.session_state["generation_error"] = "证据不足，暂时无法生成完整稿件。请更换主题或补充样例数据。"
        st.session_state["result_ready"] = False
        return

    article_result = write_article(task_card, evidence_pack)
    evaluation_result = evaluate_article_result(article_result, evidence_pack)
    runtime_status = get_runtime_status()

    st.session_state["task_card"] = task_card
    st.session_state["evidence_pack"] = evidence_pack
    st.session_state["article_result"] = article_result
    st.session_state["evaluation_result"] = evaluation_result
    st.session_state["runtime_status"] = runtime_status
    st.session_state["markdown_export"] = build_markdown(task_card, article_result, evaluation_result)
    st.session_state["result_ready"] = True
    st.session_state["generation_error"] = ""


if "result_ready" not in st.session_state:
    st.session_state["result_ready"] = False
if "generation_error" not in st.session_state:
    st.session_state["generation_error"] = ""
if "runtime_status" not in st.session_state:
    st.session_state["runtime_status"] = get_runtime_status()


st.title("千里眼claw - 智能内容运营 Demo（Spark）")
st.caption("最小闭环：输入主题 -> 检索证据 -> 生成文章 -> 质量评分")

status = st.session_state["runtime_status"]
status_cols = st.columns(3)
status_cols[0].metric("当前模型提供方", status.get("provider", "unknown"))
status_cols[1].metric("当前模型", status.get("model", "unknown"))
status_cols[2].metric("当前生成模式", status.get("mode", "unknown"))

if status.get("mode") == "fallback":
    st.warning(status.get("message", "当前为回退模式。"))
elif status.get("mode") == "spark":
    st.success(status.get("message", "当前为真实模型生成。"))

with st.container():
    col1, col2, col3 = st.columns([3, 2, 2])

    with col1:
        topic = st.text_input("推广主题", value="低温污泥干化的节能价值")
    with col2:
        article_type = st.selectbox("文章类型", ["技术型", "政策型", "事件型"])
    with col3:
        audience = st.text_input("目标受众", value="环保项目业主")

btn_col1, btn_col2, btn_col3 = st.columns([1.2, 1.2, 6])

with btn_col1:
    if st.button("生成 Demo 内容", type="primary"):
        run_generation(topic, article_type, audience)

with btn_col2:
    if st.button("重新生成"):
        run_generation(topic, article_type, audience)

if st.session_state["generation_error"]:
    st.error(st.session_state["generation_error"])

if st.session_state["result_ready"]:
    task_card = st.session_state["task_card"]
    evidence_pack = st.session_state["evidence_pack"]
    article_result = st.session_state["article_result"]
    evaluation_result = st.session_state["evaluation_result"]
    status = st.session_state["runtime_status"]

    if status.get("mode") == "fallback":
        st.warning(status.get("message", "本次生成回退到本地模板。"))
    elif status.get("mode") == "spark":
        st.success(status.get("message", "本次内容由 Spark 实时生成。"))

    left, center, right = st.columns([1.25, 1.95, 1.0])

    with left:
        st.subheader("任务卡")
        st.write(f"**主题：** {task_card.topic}")
        st.write(f"**类型：** {task_card.article_type}")
        st.write(f"**受众：** {task_card.audience}")
        st.write(f"**写作角度：** {task_card.angle}")
        st.write("**关键点：**")
        for point in task_card.key_points:
            st.markdown(f"- {point}")

        st.subheader("证据命中")
        st.caption(evidence_pack.retrieval_reason)

        st.markdown("**企业知识**")
        for item in evidence_pack.enterprise_items:
            label = f"{item.title} ({item.id})"
            if item.id in article_result.cited_evidence_ids:
                label = f"⭐ {label}"
            with st.expander(label):
                st.write(f"来源：{item.source}")
                st.write(f"分类：{item.category}")
                st.write(item.content)

        st.markdown("**行业资讯**")
        for item in evidence_pack.industry_items:
            label = f"{item.title} ({item.id})"
            if item.id in article_result.cited_evidence_ids:
                label = f"⭐ {label}"
            with st.expander(label):
                st.write(f"来源：{item.source}")
                st.write(f"分类：{item.category}")
                st.write(item.content)

    with center:
        st.subheader("生成结果")

        st.markdown("**候选标题**")
        for idx, title in enumerate(article_result.titles, start=1):
            st.markdown(f"{idx}. {title}")

        st.markdown("**摘要**")
        st.info(article_result.summary)

        st.markdown("**正文**")
        for paragraph in article_result.body.split("\n\n"):
            if paragraph.strip():
                st.markdown(paragraph.strip())

        info_col1, info_col2 = st.columns(2)
        with info_col1:
            st.markdown("**结尾 CTA**")
            st.success(article_result.cta)
        with info_col2:
            st.markdown("**配图建议**")
            st.write(article_result.image_suggestion)

        st.download_button(
            label="导出 Markdown",
            data=st.session_state["markdown_export"],
            file_name="qianliyan_demo_article.md",
            mime="text/markdown",
        )

    with right:
        st.subheader("质量评估")
        st.metric("总分", evaluation_result.total_score)
        st.metric("可读性", evaluation_result.readability_score)
        st.metric("专业性", evaluation_result.professionalism_score)
        st.metric("证据充分性", evaluation_result.evidence_score)
        st.metric("品牌一致性", evaluation_result.brand_score)

        st.markdown("**引用证据 ID**")
        for evidence_id in article_result.cited_evidence_ids:
            st.markdown(f"- `{evidence_id}`")

        st.markdown("**问题与建议**")
        for issue in evaluation_result.issues:
            st.markdown(f"- {issue}")

        st.markdown("**改写建议**")
        st.write(evaluation_result.revision_suggestion)
else:
    st.info("请填写主题并点击“生成 Demo 内容”。")
