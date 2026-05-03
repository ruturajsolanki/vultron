"""Streamlit frontend for the AI Demand-to-Delivery OS"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import json
import time

from ai_delivery_os.engines.pipeline import DeliveryPipeline
from ai_delivery_os.config import LLM_PROVIDER, get_model_name

st.set_page_config(
    page_title="AI Demand-to-Delivery OS",
    page_icon="🧠",
    layout="wide",
)

st.title("AI Demand-to-Delivery Operating System")
st.markdown("*Intelligent demand analysis, decision-making, and delivery orchestration*")

provider_label = {"groq": "Groq", "openai": "OpenAI", "mock": "Rule-based (no API key)"}
st.caption(f"LLM Provider: **{provider_label.get(LLM_PROVIDER, LLM_PROVIDER)}** | Model: **{get_model_name() if LLM_PROVIDER != 'mock' else 'N/A'}**")

pipeline = DeliveryPipeline()

SAMPLE_DEMANDS = [
    "Build fraud detection AI for banking",
    "Create internal HR chatbot",
    "Automate invoice processing using AI",
    "Customer support chatbot with multilingual support",
    "Real-time analytics dashboard for e-commerce sales",
]

# Sidebar
st.sidebar.header("Configuration")
simulate_days = st.sidebar.slider("Simulation Days", 1, 14, 5)
selected_sample = st.sidebar.selectbox("Sample Demands", ["Custom"] + SAMPLE_DEMANDS)

# Main input
if selected_sample != "Custom":
    demand_text = st.text_area("Demand Input", value=selected_sample, height=100)
else:
    demand_text = st.text_area(
        "Demand Input",
        placeholder="Enter demand text (e.g., 'Client needs an AI chatbot for banking support with fraud detection')",
        height=100,
    )

if st.button("Run Pipeline", type="primary", disabled=not demand_text.strip()):
    with st.spinner("Processing demand through AI pipeline..."):
        steps = pipeline.run_step_by_step(demand_text, simulate_days=simulate_days)

    # Step 1: Ingestion
    st.header("1. Demand Ingestion")
    col1, col2, col3 = st.columns(3)
    col1.metric("Demand ID", steps["ingestion"]["demand_id"])
    col2.metric("Word Count", steps["ingestion"]["word_count"])
    col3.metric("Source", steps["ingestion"]["source"])

    st.divider()

    # Step 2: Understanding
    st.header("2. AI Understanding")
    understanding = steps["understanding"]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Problem Type", understanding["problem_type"])
    col2.metric("Domain", understanding["domain"])
    col3.metric("Complexity", understanding["complexity"])
    col4.metric("Urgency", understanding["urgency"])

    st.markdown("**Required Skills:**")
    st.write(", ".join(understanding["required_skills"]))
    st.markdown("**Key Features:**")
    st.write(", ".join(understanding["key_features"]))

    st.divider()

    # Step 3: Reuse Analysis
    st.header("3. Reuse Analysis")
    reuse = steps["reuse_analysis"]
    st.metric("Best Reuse Score", f"{reuse['best_reuse_score']:.1%}")
    if reuse["similar_projects"]:
        for proj in reuse["similar_projects"][:3]:
            st.markdown(
                f"- **{proj['project_id']}** ({proj['similarity']:.0%} match): {proj['description']}"
            )

    st.divider()

    # Step 4: Decision
    st.header("4. Execution Decision")
    decision = steps["decision"]
    col1, col2, col3 = st.columns(3)
    col1.metric("Execution Mode", decision["execution_mode"].replace("_", " ").title())
    col2.metric("Project Type", decision["project_type"].upper())
    col3.metric("Confidence", f"{decision['confidence_score']:.0%}")

    col1, col2 = st.columns(2)
    col1.metric("Estimated Cost", f"${decision['estimated_cost_usd']:,.0f}")
    col2.metric("Estimated Time", f"{decision['estimated_time_days']} days")

    st.info(f"**Reasoning:** {decision['reasoning']}")

    if decision["risk_factors"]:
        st.warning("**Risks:** " + "; ".join(decision["risk_factors"]))

    st.divider()

    # Step 5: Resource Allocation
    st.header("5. Resource Allocation")
    allocation = steps["allocation"]
    st.metric("Daily Burn Rate", f"${allocation['total_daily_cost']:,.0f}")

    for resource in allocation["team"]:
        emoji = "🤖" if "agent" in resource["resource_type"] else "👤"
        st.markdown(
            f"{emoji} **{resource['name']}** ({resource['resource_type'].replace('_', ' ')}) "
            f"- {resource['allocation_percentage']:.0%} allocated | "
            f"${resource['cost_per_day']}/day"
        )

    st.divider()

    # Step 6: Execution
    st.header("6. Execution Simulation")
    execution = steps["execution"]
    st.progress(execution["overall_progress_pct"] / 100)
    st.metric("Overall Progress", f"{execution['overall_progress_pct']:.1f}%")

    if execution["is_delayed"]:
        st.error(f"⚠️ DELAY DETECTED: {execution['delay_reason']}")

    for task in execution["tasks"]:
        status_emoji = {"completed": "✅", "in_progress": "🔄", "delayed": "⚠️", "pending": "⏳"}
        emoji = status_emoji.get(task["status"], "⏳")
        st.markdown(
            f"{emoji} **{task['name']}** → {task['assigned_to']} "
            f"| {task['progress_pct']:.0f}% | {task['status']}"
        )

    st.divider()

    # Step 7: Rebalancing
    st.header("7. Monitoring & Rebalancing")
    rebalancing = steps["rebalancing"]
    if rebalancing:
        st.warning(f"**Trigger:** {rebalancing['trigger']}")
        for action in rebalancing["actions"]:
            st.markdown(f"- **{action['action_type']}**: {action['reasoning']}")
        st.info(rebalancing["explanation"])
    else:
        st.success("No rebalancing needed - execution on track")

    st.divider()

    # Step 8: Explanation
    st.header("8. Final Explanation")
    st.markdown(steps["explanation"])

    # Raw JSON expander
    with st.expander("View Raw Pipeline Output (JSON)"):
        st.json(steps)
