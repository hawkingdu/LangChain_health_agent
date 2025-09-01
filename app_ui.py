
"""
app_ui.py
---------
Streamlit app focused purely on UI, importing core logic from health_logic.py
Run with: streamlit run app_ui.py
"""

import os
import streamlit as st

from health_logic import (
    build_llm,
    make_user_profile_text,
    generate_plans,
    answer_followup,
)

st.set_page_config(
    page_title="AI健康与健身计划",
    page_icon="🏋️‍♂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    """
    <style>
    .main { padding: 2rem; }
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; }
    .success-box { padding: 1rem; border-radius: 0.5rem; background-color: #f0fff4; border: 1px solid #9ae6b4; }
    .warning-box { padding: 1rem; border-radius: 0.5rem; background-color: #fffaf0; border: 1px solid #fbd38d; }
    div[data-testid="stExpander"] div[role="button"] p { font-size: 1.1rem; font-weight: 600; }
    </style>
    """, unsafe_allow_html=True
)

def display_dietary_plan(plan_content):
    with st.expander("📋 饮食计划", expanded=True):
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("### 🎯 健身原则")
            st.info(plan_content.get("why_this_plan_works", "Information not available"))
            st.markdown("### 🍽️ 饮食建议")
            st.write(plan_content.get("meal_plan", "Plan not available"))
        with col2:
            st.markdown("### ⚠️ 饮食注意事项")
            considerations = plan_content.get("important_considerations", "").split('\n')
            for c in considerations:
                if c.strip():
                    st.warning(c)

def display_fitness_plan(plan_content):
    with st.expander("💪 健身计划", expanded=True):
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("### 🎯 目标")
            st.success(plan_content.get("goals", "Goals not specified"))
            st.markdown("### 🏋️‍♂️ 运动计划")
            st.write(plan_content.get("routine", "Routine not available"))
        with col2:
            st.markdown("### 💡 运动注意事项")
            tips = plan_content.get("tips", "").split('\n')
            for t in tips:
                if t.strip():
                    st.info(t)

def main():
    if 'dietary_plan' not in st.session_state:
        st.session_state.dietary_plan = {}
        st.session_state.fitness_plan = {}
        st.session_state.qa_pairs = []
        st.session_state.plans_generated = False

    st.title("🏋️‍♂️ AI 健康与健身计划推荐")
    st.markdown(
        """
        <div style='background-color: #90EE90; padding: 1rem; border-radius: 0.5rem; margin-bottom: 2rem;'>
        AI系统会根据您的个人信息和目标，为您定制个性化的饮食和健身计划。
        </div>
        """, unsafe_allow_html=True
    )

    try:
        llm = build_llm()
    except Exception as e:
        st.error(f"❌ LLM 初始化失败: {e}")
        return

    st.header("👤 您的身体档案")
    col1, col2 = st.columns(2)
    with col1:
        age = st.number_input("年龄", min_value=10, max_value=100, step=1, help="Enter your age")
        height = st.number_input("身高 (cm)", min_value=100.0, max_value=250.0, step=0.1)
        activity_level = st.selectbox("运动量", options=["静坐不动", "轻度运动", "中度运动", "重度运动", "非常运动"], help="选择你的运动水平")
        dietary_preferences = st.selectbox("选择饮食偏好", options=["蔬菜偏多", "肉类偏多", "无谷物", "低卡", "无牛奶"], help="选择你的饮食偏好")
    with col2:
        weight = st.number_input("体重 (公斤)", min_value=20.0, max_value=300.0, step=0.1)
        sex = st.selectbox("性别", options=["男", "女", "其他"])
        fitness_goals = st.selectbox("健身目标", options=["减肥", "增肌", "耐力", "保持Fit", "力量训练"], help="选择你的健身目标")

    if st.button("🎯 开始为你定制健康管理计划", use_container_width=True):
        with st.spinner("定制计划中，请稍等..."):
            try:
                profile_text = make_user_profile_text(age, weight, height, sex, activity_level, dietary_preferences, fitness_goals)
                dietary_plan, fitness_plan = generate_plans(profile_text, llm)
                st.session_state.dietary_plan = dietary_plan
                st.session_state.fitness_plan = fitness_plan
                st.session_state.plans_generated = True
                st.session_state.qa_pairs = []
                display_dietary_plan(dietary_plan)
                display_fitness_plan(fitness_plan)
            except Exception as e:
                st.error(f"❌ 生成计划失败: {e}")

    if st.session_state.plans_generated:
        st.header("❓ 对你的计划有问题吗？")
        question_input = st.text_input("请输入你的问题")
        if st.button("获取答案"):
            if question_input:
                with st.spinner("正在为你查找答案..."):
                    try:
                        answer = answer_followup(st.session_state.dietary_plan, st.session_state.fitness_plan, question_input, llm)
                        st.session_state.qa_pairs.append((question_input, answer))
                    except Exception as e:
                        st.error(f"❌ 获取答案失败: {e}")

    if st.session_state.get("qa_pairs"):
        st.header("💬 Q&A 历史")
        for q, a in st.session_state.qa_pairs:
            st.markdown(f"**Q:** {q}")
            st.markdown(f"**A:** {a}")

if __name__ == "__main__":
    main()
