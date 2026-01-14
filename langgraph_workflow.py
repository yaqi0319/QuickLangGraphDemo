"""
LangGraph工作流模块 - 构建状态机和流程图
"""
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage

from model_config import llm_with_tools, TOOL_FUNCTIONS

# 定义状态
class State(TypedDict):
    """
    图的状态定义
    """
    messages: Annotated[list[BaseMessage], add_messages]
    has_error: bool  # 标记是否发生错误

# 定义节点逻辑
def agent_node(state: State):
    """
    Agent节点 - 处理用户输入并决定是否调用工具

    Args:
        state: 当前状态

    Returns:
        dict: 包含新消息的状态更新
    """
    # 调用大模型处理消息
    response = llm_with_tools.invoke(state["messages"])

    # 清除错误标记（如果有的话）
    result = {"messages": [response]}
    if "has_error" in state:
        result["has_error"] = False

    return result

def tools_node(state: State):
    """
    工具执行节点 - 执行大模型请求的工具

    Args:
        state: 当前状态

    Returns:
        dict: 包含工具执行结果的状态更新
    """
    last_message = state["messages"][-1]
    tool_messages = []
    has_error = False

    # 检查是否有工具调用
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            # 执行对应的工具
            if tool_name in TOOL_FUNCTIONS:
                try:
                    result = TOOL_FUNCTIONS[tool_name].invoke(tool_args)

                    # 检查工具返回结果是否包含错误信息
                    if isinstance(result, str):
                        # 检查TCP工具返回的错误指示
                        if "失败" in result or "错误" in result or "超时" in result or "连接" in result:
                            has_error = True
                            print(f"[WARNING] 服务返回错误信息: {result}")

                    tool_messages.append(
                        ToolMessage(
                            content=str(result),
                            tool_call_id=tool_call["id"]
                        )
                    )
                except Exception as e:
                    error_msg = f"工具执行错误: {str(e)}"
                    tool_messages.append(
                        ToolMessage(
                            content=error_msg,
                            tool_call_id=tool_call["id"]
                        )
                    )
                    has_error = True
                    print(f"[ERROR] 工具执行失败: {error_msg}")
            else:
                error_msg = f"未知工具: {tool_name}"
                tool_messages.append(
                    ToolMessage(
                        content=error_msg,
                        tool_call_id=tool_call["id"]
                    )
                )
                has_error = True
                print(f"❌ 工具执行失败: {error_msg}")

    # 如果发生错误，添加错误标记到状态中
    result = {"messages": tool_messages}
    if has_error:
        result["has_error"] = True

    return result

def should_continue(state: State):
    """
    条件判断函数 - 决定下一步走向

    Args:
        state: 当前状态

    Returns:
        str: 下一个节点名称或END
    """
    last_message = state["messages"][-1]

    # 如果发生错误，直接结束流程
    if state.get("has_error", False):
        print("⚠️  检测到错误，终止工作流执行")
        return END

    # 如果最后一条消息包含工具调用，则执行工具节点
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"

    # 否则结束流程
    return END

# 构建图
def create_workflow():
    """
    创建LangGraph工作流

    Returns:
        StateGraph: 编译后的工作流
    """
    workflow = StateGraph(State)

    # 添加节点
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tools_node)

    # 设置入口点
    workflow.set_entry_point("agent")

    # 添加条件边
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            END: END
        }
    )

    # 添加工具节点到agent节点的边
    workflow.add_edge("tools", "agent")

    # 编译图
    return workflow.compile()

# 创建全局工作流实例
app = create_workflow()