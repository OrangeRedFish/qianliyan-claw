# 千里眼claw Demo

一个面向工业环保企业公众号场景的最小闭环内容生成 Demo。

## 当前能力

- 输入推广主题、文章类型、目标受众
- 自动生成任务卡
- 从企业知识库与行业资讯库中检索证据
- 生成公众号文章初稿
- 输出质量评分与修改建议

## 当前定位

这是第一阶段最小 Demo，用于验证以下闭环：

输入主题 -> 检索证据 -> 生成文章 -> 质量评估 -> 页面展示

## 项目结构

```text
qianliyan-claw/
├── app.py
├── README.md
├── requirements.txt
├── run_demo.sh
├── supervisord.conf
├── core/
│   ├── __init__.py
│   ├── schemas.py
│   ├── planner.py
│   ├── retriever.py
│   ├── writer.py
│   ├── evaluator.py
│   ├── prompts.py
│   └── model_client.py
└── data/
    ├── enterprise_knowledge.json
    └── industry_news.json

启动方式:
前台启动:
cd /Your File Path/qianliyan-claw
streamlit run app.py --server.port 8501 --server.address 0.0.0.0

使用 supervisor 托管
启动 supervisor：
supervisord -c /root/autodl-tmp/qianliyan-claw/supervisord.conf

查看状态：
supervisorctl -c /root/autodl-tmp/qianliyan-claw/supervisord.conf status

重启服务：
supervisorctl -c /root/autodl-tmp/qianliyan-claw/supervisord.conf restart qianliyan-demo

演示访问:
服务启动后，可通过服务器公网 IP 访问：
http://<server-ip>:8501
