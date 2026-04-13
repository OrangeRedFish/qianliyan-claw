#!/bin/bash
cd /root/autodl-tmp/qianliyan-claw
/root/miniconda3/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0
