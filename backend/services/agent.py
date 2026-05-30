import sys
import io
from typing import List

from state import tasks_store
from utils import ThreadLocalStdout
from streaming import MessageBuffer, StatsCallbackHandler, classify_message_type, update_analyst_statuses, update_research_team_status

try:
    from tradingagents.graph.trading_graph import TradingAgentsGraph
    from tradingagents.default_config import DEFAULT_CONFIG
except ImportError as e:
    TradingAgentsGraph = None
    DEFAULT_CONFIG = {}

def generate_report_markdown(final_state: dict) -> str:
    parts = ["# Complete Analysis Report\n"]
    
    # I. Analyst Team Reports
    analysts = []
    if final_state.get("market_report"): analysts.append(("Market Analyst", final_state["market_report"]))
    if final_state.get("sentiment_report"): analysts.append(("Sentiment Analyst", final_state["sentiment_report"]))
    if final_state.get("news_report"): analysts.append(("News Analyst", final_state["news_report"]))
    if final_state.get("fundamentals_report"): analysts.append(("Fundamentals Analyst", final_state["fundamentals_report"]))
    
    if analysts:
        parts.append("## I. Analyst Team Reports\n")
        for title, content in analysts:
            parts.append(f"### {title}\n{content}\n")
            
    # II. Research Team Reports
    if final_state.get("investment_debate_state"):
        debate = final_state["investment_debate_state"]
        research = []
        if debate.get("bull_history"): research.append(("Bull Researcher", debate["bull_history"]))
        if debate.get("bear_history"): research.append(("Bear Researcher", debate["bear_history"]))
        if debate.get("judge_decision"): research.append(("Research Manager", debate["judge_decision"]))
        if research:
            parts.append("## II. Research Team Decision\n")
            for title, content in research:
                parts.append(f"### {title}\n{content}\n")

    # III. Trading Team
    if final_state.get("trader_investment_plan"):
        parts.append("## III. Trading Team Plan\n")
        parts.append(f"### Trader\n{final_state['trader_investment_plan']}\n")

    # IV. Risk Management Team
    if final_state.get("risk_debate_state"):
        risk = final_state["risk_debate_state"]
        risk_reports = []
        if risk.get("aggressive_history"): risk_reports.append(("Aggressive Analyst", risk["aggressive_history"]))
        if risk.get("conservative_history"): risk_reports.append(("Conservative Analyst", risk["conservative_history"]))
        if risk.get("neutral_history"): risk_reports.append(("Neutral Analyst", risk["neutral_history"]))
        if risk_reports:
            parts.append("## IV. Risk Management Team Decision\n")
            for title, content in risk_reports:
                parts.append(f"### {title}\n{content}\n")

        # V. Portfolio Manager Decision
        if risk.get("judge_decision"):
            parts.append("## V. Portfolio Manager Decision\n")
            parts.append(f"### Portfolio Manager\n{risk['judge_decision']}\n")

    return "\n".join(parts)

def run_trading_agents(task_id: str, ticker: str, date: str, selected_analysts: List[str], research_depth: str, llm_provider: str, llm_model: str):
    log_buffer = io.StringIO()
    tasks_store[task_id] = {
        "status": "running", 
        "result": None, 
        "log_buffer": log_buffer, 
        "logs": "",
        "state": None,
        "stats": None,
        "canceled": False
    }
    
    if isinstance(sys.stdout, ThreadLocalStdout):
        sys.stdout.set_buffer(log_buffer)
    if isinstance(sys.stderr, ThreadLocalStdout):
        sys.stderr.set_buffer(log_buffer)

    try:
        if TradingAgentsGraph is None:
            tasks_store[task_id]["status"] = "completed"
            tasks_store[task_id]["result"] = "# Mock Result\nMock successful"
            return
            
        config = DEFAULT_CONFIG.copy()
        
        if research_depth == "shallow":
            config["max_debate_rounds"] = 1
            config["max_risk_discuss_rounds"] = 1
        elif research_depth == "deep":
            config["max_debate_rounds"] = 3
            config["max_risk_discuss_rounds"] = 3
        else: # medium
            config["max_debate_rounds"] = 2
            config["max_risk_discuss_rounds"] = 2

        # Set LLM models
        config["llm_provider"] = llm_provider
        config["deep_think_llm"] = llm_model
        config["quick_think_llm"] = llm_model
            
        stats_handler = StatsCallbackHandler()
        ta = TradingAgentsGraph(selected_analysts=selected_analysts, debug=True, config=config, callbacks=[stats_handler])
        
        message_buffer = MessageBuffer()
        message_buffer.init_for_analysis(selected_analysts)

        ta._resolve_pending_entries(ticker)
        past_context = ta.memory_log.get_past_context(ticker)
        init_agent_state = ta.propagator.create_initial_state(
            ticker, date, asset_type="stock", past_context=past_context
        )
        args = ta.propagator.get_graph_args()

        trace = []
        for chunk in ta.graph.stream(init_agent_state, **args):
            if tasks_store[task_id].get("canceled"):
                tasks_store[task_id]["status"] = "failed"
                tasks_store[task_id]["error"] = "Analysis was canceled by the user."
                return

            for message in chunk.get("messages", []):
                msg_id = getattr(message, "id", None)
                if msg_id is not None:
                    if msg_id in message_buffer._processed_message_ids:
                        continue
                    message_buffer._processed_message_ids.add(msg_id)

                msg_type, content = classify_message_type(message)
                if content and content.strip():
                    message_buffer.add_message(msg_type, content)

                if hasattr(message, "tool_calls") and message.tool_calls:
                    for tool_call in message.tool_calls:
                        if isinstance(tool_call, dict):
                            message_buffer.add_tool_call(tool_call["name"], tool_call["args"])
                        else:
                            message_buffer.add_tool_call(tool_call.name, tool_call.args)

            update_analyst_statuses(message_buffer, chunk)

            if chunk.get("investment_debate_state"):
                debate_state = chunk["investment_debate_state"]
                bull_hist = debate_state.get("bull_history", "").strip()
                bear_hist = debate_state.get("bear_history", "").strip()
                judge = debate_state.get("judge_decision", "").strip()

                if bull_hist or bear_hist:
                    update_research_team_status(message_buffer, "in_progress")
                if bull_hist:
                    message_buffer.update_report_section("investment_plan", f"### Bull Researcher Analysis\n{bull_hist}")
                if bear_hist:
                    message_buffer.update_report_section("investment_plan", f"### Bear Researcher Analysis\n{bear_hist}")
                if judge:
                    message_buffer.update_report_section("investment_plan", f"### Research Manager Decision\n{judge}")
                    update_research_team_status(message_buffer, "completed")
                    message_buffer.update_agent_status("Trader", "in_progress")

            if chunk.get("trader_investment_plan"):
                message_buffer.update_report_section("trader_investment_plan", chunk["trader_investment_plan"])
                if message_buffer.agent_status.get("Trader") != "completed":
                    message_buffer.update_agent_status("Trader", "completed")
                    message_buffer.update_agent_status("Aggressive Analyst", "in_progress")

            if chunk.get("risk_debate_state"):
                risk_state = chunk["risk_debate_state"]
                agg_hist = risk_state.get("aggressive_history", "").strip()
                con_hist = risk_state.get("conservative_history", "").strip()
                neu_hist = risk_state.get("neutral_history", "").strip()
                judge = risk_state.get("judge_decision", "").strip()

                if agg_hist:
                    if message_buffer.agent_status.get("Aggressive Analyst") != "completed":
                        message_buffer.update_agent_status("Aggressive Analyst", "in_progress")
                    message_buffer.update_report_section("final_trade_decision", f"### Aggressive Analyst Analysis\n{agg_hist}")
                if con_hist:
                    if message_buffer.agent_status.get("Conservative Analyst") != "completed":
                        message_buffer.update_agent_status("Conservative Analyst", "in_progress")
                    message_buffer.update_report_section("final_trade_decision", f"### Conservative Analyst Analysis\n{con_hist}")
                if neu_hist:
                    if message_buffer.agent_status.get("Neutral Analyst") != "completed":
                        message_buffer.update_agent_status("Neutral Analyst", "in_progress")
                    message_buffer.update_report_section("final_trade_decision", f"### Neutral Analyst Analysis\n{neu_hist}")
                if judge:
                    if message_buffer.agent_status.get("Portfolio Manager") != "completed":
                        message_buffer.update_agent_status("Portfolio Manager", "in_progress")
                        message_buffer.update_report_section("final_trade_decision", f"### Portfolio Manager Decision\n{judge}")
                        message_buffer.update_agent_status("Aggressive Analyst", "completed")
                        message_buffer.update_agent_status("Conservative Analyst", "completed")
                        message_buffer.update_agent_status("Neutral Analyst", "completed")
                        message_buffer.update_agent_status("Portfolio Manager", "completed")

            trace.append(chunk)

            accumulated_state = {}
            for t in trace:
                accumulated_state.update(t)
            
            # Sync state to tasks_store for polling
            state_dict = message_buffer.get_state_dict()
            state_dict["full_markdown"] = generate_report_markdown(accumulated_state)
            state_dict["raw_state"] = accumulated_state
            tasks_store[task_id]["state"] = state_dict
            tasks_store[task_id]["stats"] = stats_handler.get_stats()

        final_state = {}
        for chunk in trace:
            final_state.update(chunk)
        
        ta.curr_state = final_state
        ta._log_state(date, final_state)
        ta.memory_log.store_decision(ticker, date, final_state["final_trade_decision"])

        for agent in message_buffer.agent_status:
            message_buffer.update_agent_status(agent, "completed")
        
        state_dict = message_buffer.get_state_dict()
        state_dict["full_markdown"] = generate_report_markdown(final_state)
        state_dict["raw_state"] = final_state
        tasks_store[task_id]["state"] = state_dict
        tasks_store[task_id]["stats"] = stats_handler.get_stats()

        tasks_store[task_id]["status"] = "completed"
        tasks_store[task_id]["result"] = state_dict["full_markdown"]

    except Exception as e:
        if not tasks_store[task_id].get("canceled"):
            tasks_store[task_id]["status"] = "failed"
            tasks_store[task_id]["error"] = str(e)
    finally:
        if isinstance(sys.stdout, ThreadLocalStdout):
            sys.stdout.set_buffer(None)
        if isinstance(sys.stderr, ThreadLocalStdout):
            sys.stderr.set_buffer(None)
