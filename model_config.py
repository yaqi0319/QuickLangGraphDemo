"""
大模型配置模块 - 配置LLM并绑定工具
"""
from langchain_openai import ChatOpenAI
from tcp_tool import SCANNER_TOOLS

# 配置大模型
# 注意：请替换为贵司提供的实际参数
def create_llm_with_tools():
    """
    创建绑定工具的LLM实例

    Returns:
        ChatOpenAI: 绑定工具的大模型实例
    """
    # 使用OpenAI兼容接口配置
    llm = ChatOpenAI(
        openai_api_key="YOUR_API_KEY",  # 替换为实际API密钥
        openai_api_base="YOUR_API_BASE_URL",  # 替换为实际API地址，例如 "https://api.yourcompany.com"
        model_name="YOUR_MODEL_ID",  # 替换为实际模型ID
        temperature=0,  # 设置为0确保稳定性
        max_tokens=1000
    )

    # 绑定所有扫描仪工具
    llm_with_tools = llm.bind_tools(SCANNER_TOOLS)

    return llm_with_tools

# 创建模型实例
llm_with_tools = create_llm_with_tools()

# 工具映射字典，用于根据工具名称执行对应的函数
TOOL_FUNCTIONS = {
    "check_scanner_status": SCANNER_TOOLS[0],
    "initialize_scanner": SCANNER_TOOLS[1],
    "select_mode": SCANNER_TOOLS[2],
    "new_project": SCANNER_TOOLS[3],
    "select_dynamic_mode": SCANNER_TOOLS[4],
    "select_dynamic_info": SCANNER_TOOLS[5],
    "start_scan": SCANNER_TOOLS[6],
    "pause_scan": SCANNER_TOOLS[7]
}