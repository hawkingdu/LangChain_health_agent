# LangChain Health Agent

一个基于LangChain的健康咨询AI代理项目，提供健康建议和医疗信息查询功能。

## 功能特性

- 健康问题咨询
- 症状分析
- 医疗信息检索
- 健康建议生成

## 安装

1. 克隆本仓库
2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 设置环境变量（如需）：
```bash
export OPENAI_API_KEY="your-api-key"
```

## 使用方法

运行主程序：
```bash
streamlit run app_ui.py
```

## 项目结构

- `app_ui.py`: 主界面程序
- `health_logic.py`: 健康咨询核心逻辑
- `__pycache__/`: Python缓存目录

## 贡献

欢迎提交Pull Request或Issue。