from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, StateGraph

from multi_agent_analyst.app.agents.analytics_agent import run_analytics_agent
from multi_agent_analyst.app.agents.critic_agent import run_critic_agent
from multi_agent_analyst.app.agents.execution_agent import run_execution_agent
from multi_agent_analyst.app.agents.planner import run_planner
from multi_agent_analyst.app.agents.report_agent import run_report_agent
from multi_agent_analyst.app.agents.sql_agent import run_sql_agent
from multi_agent_analyst.app.agents.visualization_agent import run_visualization_agent
from multi_agent_analyst.app.config import get_settings
from multi_agent_analyst.app.llm.groq_client import GroqLLM
from multi_agent_analyst.app.runtime.cache import InMemoryCache, stable_cache_key
from multi_agent_analyst.app.runtime.logging import configure_logging
from multi_agent_analyst.app.runtime.retrieval import RetrievalDoc, SemanticRetriever


class PipelineState(TypedDict, total=False):
    user_query: str
    plan: dict
    sql: dict
    execution: dict
    insights: dict
    visualization: dict
    critic: dict
    report: dict


def build_graph():
    settings = get_settings()
    configure_logging(settings.log_level)
    llm = GroqLLM(prompt_cache=InMemoryCache())
    query_cache = InMemoryCache[dict]()
    retriever = SemanticRetriever(
        docs=[
            RetrievalDoc(
                title="Revenue KPI Guide",
                content="Revenue changes are frequently driven by traffic conversion and average order value shifts.",
            ),
            RetrievalDoc(
                title="Marketing Spend Notes",
                content="Paid campaign reductions can reduce qualified pipeline and downstream revenue performance.",
            ),
            RetrievalDoc(
                title="Operations Signals",
                content="Stock-outs and service delays can suppress conversion and retention across segments.",
            ),
        ]
    )

    graph = StateGraph(PipelineState)

    def planner_node(state: PipelineState) -> PipelineState:
        plan = run_planner(llm=llm, retriever=retriever, user_query=state["user_query"])
        return {"plan": plan.model_dump()}

    def sql_node(state: PipelineState) -> PipelineState:
        from multi_agent_analyst.app.llm.models import InvestigationPlan

        plan = InvestigationPlan.model_validate(state["plan"])
        sql_response = run_sql_agent(llm=llm, user_query=state["user_query"], plan=plan)
        return {"sql": sql_response.model_dump()}

    def execution_node(state: PipelineState) -> PipelineState:
        from multi_agent_analyst.app.llm.models import SQLResponse

        sql_response = SQLResponse.model_validate(state["sql"])
        execution = run_execution_agent(sql_response)
        return {"execution": execution.model_dump()}

    def analytics_node(state: PipelineState) -> PipelineState:
        from multi_agent_analyst.app.llm.models import ExecutionResponse

        execution = ExecutionResponse.model_validate(state["execution"])
        insights = run_analytics_agent(llm=llm, execution=execution, user_query=state["user_query"])
        return {"insights": insights.model_dump()}

    def visualization_node(state: PipelineState) -> PipelineState:
        from multi_agent_analyst.app.llm.models import ExecutionResponse

        execution = ExecutionResponse.model_validate(state["execution"])
        visualization = run_visualization_agent(llm=llm, execution=execution)
        return {"visualization": visualization.model_dump()}

    def critic_node(state: PipelineState) -> PipelineState:
        from multi_agent_analyst.app.llm.models import InsightResponse, SQLResponse

        sql_response = SQLResponse.model_validate(state["sql"])
        insights = InsightResponse.model_validate(state["insights"])
        critic = run_critic_agent(llm=llm, sql=sql_response, insights=insights)
        return {"critic": critic.model_dump()}

    def report_node(state: PipelineState) -> PipelineState:
        cache_key = stable_cache_key({"query": state["user_query"]})
        cached = query_cache.get(cache_key)
        if cached:
            return {"report": cached}

        from multi_agent_analyst.app.llm.models import (
            CriticResponse,
            InsightResponse,
            VisualizationResponse,
        )

        insights = InsightResponse.model_validate(state["insights"])
        critic = CriticResponse.model_validate(state["critic"])
        visualization = VisualizationResponse.model_validate(state["visualization"])
        report = run_report_agent(llm=llm, insights=insights, critic=critic, visualization=visualization)
        report_dict = report.model_dump()
        query_cache.set(cache_key, report_dict)
        return {"report": report_dict}

    graph.add_node("planner", planner_node)
    graph.add_node("sql", sql_node)
    graph.add_node("execution", execution_node)
    graph.add_node("analytics", analytics_node)
    graph.add_node("visualization", visualization_node)
    graph.add_node("critic", critic_node)
    graph.add_node("report", report_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "sql")
    graph.add_edge("sql", "execution")
    graph.add_edge("execution", "analytics")
    graph.add_edge("analytics", "visualization")
    graph.add_edge("visualization", "critic")
    graph.add_edge("critic", "report")
    graph.add_edge("report", END)
    return graph.compile()
