
"""
health_logic.py
----------------
Core logic for generating plans and answering questions, split from the Streamlit UI.

Environment variables:
- DASHSCOPE_API_KEY: API key for Tongyi/Qwen on DashScope
- SERPAPI_API_KEY: (optional) used when answering follow-up questions with web search

Dependencies:
- langchain
- langchain-community
"""

import os
from typing import Dict, Tuple

from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from langchain_community.llms import Tongyi
from langchain.agents import load_tools, initialize_agent, agent_types


def build_llm(model_name: str = "qwen-turbo", api_key: str | None = None):
    """Create and return an LLM instance (Tongyi/Qwen)."""
    key = os.getenv("DASHSCOPE_API_KEY")
    if not key:
        raise RuntimeError("DASHSCOPE_API_KEY is missing.")
    return Tongyi(model_name=model_name, api_key=key)


def make_user_profile_text(age, weight, height, sex, activity_level, dietary_preferences, fitness_goals) -> str:
    return f"""
    年龄: {age}
    体重: {weight}kg
    身高: {height}cm
    性别: {sex}
    运动水平: {activity_level}
    饮食偏好: {dietary_preferences}
    健身目标: {fitness_goals}
    """


def dietary_agent_chain(llm) -> LLMChain:
    dietary_prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个专业的营养师，为用户定制个性化的饮食计划。"),
        ("system", "指令：\n"
                   "1. 考虑用户的输入，包括饮食限制和偏好。\n"
                   "2. 为用户推荐一个详细的饮食计划，包括早餐、午餐、晚餐和零食。\n"
                   "3. 提供一个简要的解释，说明为什么计划符合用户的目标。\n"
                   "4. 关注推荐的清晰度、连贯性和质量。"),
        ("human", "{user_profile}")
    ])
    return LLMChain(llm=llm, prompt=dietary_prompt)


def fitness_agent_chain(llm) -> LLMChain:
    fitness_prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个专业的健身教练，为用户定制个性化的健身计划。"),
        ("system", "指令：\n"
                   "1. 考虑用户的输入，包括运动目标和水平。\n"
                   "2. 为用户推荐一个详细的健身计划，包括 Warm-up, Main Workout, and Cool-down 。\n"
                   "3. 提供一个简要的解释，说明为什么计划符合用户的目标。\n"
                   "4. 关注推荐的清晰度、连贯性和质量。"),
        ("human", "{user_profile}")
    ])
    return LLMChain(llm=llm, prompt=fitness_prompt)


def generate_plans(user_profile: str, llm) -> Tuple[Dict, Dict]:
    """Return (dietary_plan, fitness_plan) dictionaries ready for UI."""
    dietary_chain = dietary_agent_chain(llm)
    fitness_chain = fitness_agent_chain(llm)

    dietary_plan_response = dietary_chain.run(user_profile)
    dietary_plan = {
        "why_this_plan_works": "High Protein, Healthy Fats, Moderate Carbohydrates, and Caloric Balance",
        "meal_plan": dietary_plan_response,
        "important_considerations": (
            "- Hydration: Drink plenty of water throughout the day\n"
            "- Electrolytes: Monitor sodium, potassium, and magnesium levels\n"
            "- Fiber: Ensure adequate intake through vegetables and fruits\n"
            "- Listen to your body: Adjust portion sizes as needed"
        ),
    }

    fitness_plan_response = fitness_chain.run(user_profile)
    fitness_plan = {
        "goals": "Build strength, improve endurance, and maintain overall fitness",
        "routine": fitness_plan_response,
        "tips": (
            "- Track your progress regularly\n"
            "- Allow proper rest between workouts\n"
            "- Focus on proper form\n"
            "- Stay consistent with your routine"
        ),
    }
    return dietary_plan, fitness_plan


def answer_followup(dietary_plan: Dict, fitness_plan: Dict, question: str, llm) -> str:
    """Answer a user's question using current plan context, optionally with SerpAPI search."""
    context = f"Dietary Plan: {dietary_plan.get('meal_plan', '')}\n\nFitness Plan: {fitness_plan.get('routine', '')}"
    full_context = f"{context}\nUser Question: {question}"

    # Use SerpAPI if available (same behavior as original code)
    serp_key = os.environ["SERPAPI_API_KEY"]
    if serp_key:
        tools = load_tools(["serpapi"], llm=llm)
        agent = initialize_agent(
            tools, llm, agent=agent_types.AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True
        )
        return agent.run(full_context)

    # Fallback: simple LLM answer without external tools
    qa_prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个负责解读健康与健身计划的助理。基于提供的上下文回答用户问题。"),
        ("human", "{full_context}")
    ])
    chain = LLMChain(llm=llm, prompt=qa_prompt)
    return chain.run({"full_context": full_context})
