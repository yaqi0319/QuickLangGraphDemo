"""
验证脚本 - 测试LangGraph最小闭环
"""
import json
from langchain_core.messages import HumanMessage
from langgraph_workflow import app

def test_initialize_scanner():
    """
    测试初始化扫描仪功能
    """
    print("=== LangGraph最小闭环验证测试 ===")
    print("测试指令: '帮我把扫描仪软件打开并初始化'")
    print("预期行为: LLM识别意图 -> 调用initialize_scanner工具 -> 发送{'cmd':'init'}到TCP端口")
    print("-" * 60)

    # 创建输入消息
    input_message = {
        "messages": [
            HumanMessage(content="帮我把扫描仪软件打开并初始化")
        ]
    }

    print("开始执行LangGraph工作流...")

    try:
        # 执行工作流
        for event in app.stream(input_message):
            for node_name, value in event.items():
                if node_name != "__end__":
                    last_message = value["messages"][-1]

                    print(f"\n[{node_name.upper()}节点输出]:")

                    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                        print("检测到工具调用:")
                        for tool_call in last_message.tool_calls:
                            print(f"  - 工具名称: {tool_call['name']}")
                            print(f"  - 工具参数: {tool_call['args']}")
                    else:
                        print(f"内容: {last_message.content}")

                    # 检查是否有错误标记
                    if value.get("has_error", False):
                        print("❌ 工作流因错误而终止")

        print("\n" + "=" * 60)
        print("✅ 工作流执行完成!")

    except Exception as e:
        print(f"\n❌ 执行过程中出现错误: {str(e)}")
        print("请检查:")
        print("1. SDKdemo是否已启动并在3001端口监听")
        print("2. 大模型API配置是否正确")
        print("3. 网络连接是否正常")

def interactive_demo():
    """
    交互式演示模式
    """
    print("\n=== 交互式演示模式 ===")
    print("输入指令来控制扫描仪软件，输入'退出'结束演示")
    print("可用指令示例:")
    print("  - '检查扫描仪状态'")
    print("  - '初始化扫描仪'")
    print("  - '开始扫描'")
    print("  - '暂停扫描'")
    print("  - '选择工作模式'")
    print("-" * 60)

    while True:
        user_input = input("\n请输入指令: ").strip()

        if user_input.lower() in ['退出', 'exit', 'quit']:
            print("感谢使用，再见!")
            break

        if not user_input:
            continue

        # 执行用户指令
        try:
            input_message = {
                "messages": [HumanMessage(content=user_input)]
            }

            print(f"执行指令: {user_input}")

            for event in app.stream(input_message):
                for node_name, value in event.items():
                    if node_name != "__end__":
                        last_message = value["messages"][-1]

                        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                            for tool_call in last_message.tool_calls:
                                print(f"  → 调用工具: {tool_call['name']}")
                        else:
                            print(f"  → 响应: {last_message.content}")

                        # 检查是否有错误标记
                        if value.get("has_error", False):
                            print("  ❌ 执行因错误而终止")

        except Exception as e:
            print(f"执行错误: {str(e)}")

if __name__ == "__main__":
    # 运行基本验证测试
    # test_initialize_scanner()

    # 启动交互式演示
    interactive_demo()