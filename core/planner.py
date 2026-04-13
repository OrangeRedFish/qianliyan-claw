from core.schemas import TaskCard, UserInput


def plan_task(user_input: UserInput) -> TaskCard:
    if user_input.article_type == "技术型":
        angle = "围绕技术机理、节能优势与适用场景展开，突出企业解决方案价值。"
        key_points = [
            "行业痛点",
            "技术原理",
            "节能与稳定性优势",
            "适用场景",
            "企业解决方案能力"
        ]
    elif user_input.article_type == "政策型":
        angle = "围绕政策变化对行业的影响展开，结合企业能力给出解决思路。"
        key_points = [
            "政策背景",
            "行业影响",
            "客户关注点",
            "企业应对思路"
        ]
    else:
        angle = "围绕事件亮点与企业能力展开，突出项目价值和行业意义。"
        key_points = [
            "事件背景",
            "核心亮点",
            "行业价值",
            "企业能力体现"
        ]

    return TaskCard(
        topic=user_input.topic,
        article_type=user_input.article_type,
        audience=user_input.audience,
        angle=angle,
        key_points=key_points,
    )
