"""
TCP传输工具模块 - 实现与SDKdemo的TCP通信
"""
import socket
import json
from langchain_core.tools import tool

def send_scanner_command(command_dict: dict):
    """
    通过TCP发送指令到SDKdemo (端口3001)并接收响应

    Args:
        command_dict: 要发送的指令字典

    Returns:
        dict: 包含发送状态和服务器响应的结果
    """
    host = '127.0.0.1'
    port = 3001

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)  # 设置10秒超时（发送+接收）
            s.connect((host, port))

            # 发送指令
            message = json.dumps(command_dict)
            s.sendall(message.encode('utf-8'))

            # 接收响应
            response_data = b""
            s.settimeout(10)  # 接收响应超时
            while True:
                chunk = s.recv(1024)
                if not chunk:
                    break
                response_data += chunk
                # 检查是否接收完整（简单的JSON完整性检查）
                try:
                    json.loads(response_data.decode('utf-8'))
                    break  # 如果是完整JSON则退出循环
                except json.JSONDecodeError:
                    continue  # 继续接收直到完整

            # 解析响应
            response_str = response_data.decode('utf-8')
            try:
                response_dict = json.loads(response_str)

                # 精确状态判断
                result_value = response_dict.get("result", "")
                cmd_value = response_dict.get("cmd", "")
                sent_cmd = command_dict.get("cmd", "")

                # 精确判断操作是否成功
                is_success = False

                # 条件1: 检查是否返回对应的Finished命令且result为success
                if cmd_value == f"{sent_cmd}Finished" and result_value == "success":
                    is_success = True
                # 条件2: 如果发送的是status命令，检查是否有有效状态信息
                elif sent_cmd == "status" and cmd_value:
                    is_success = True

                return {
                    "status": "success" if is_success else "error",
                    "sent_command": command_dict,
                    "server_response": response_dict,
                    "message": f"指令执行结果: {response_str}",  # 返回原始响应，让主LLM分析
                    "raw_response": response_str
                }
            except json.JSONDecodeError:
                return {
                    "status": "error",
                    "sent_command": command_dict,
                    "server_response": None,
                    "message": f"指令发送成功，但服务器响应格式无效: {response_str}",
                    "raw_response": response_str
                }

    except socket.timeout:
        return {
            "status": "error",
            "sent_command": command_dict,
            "server_response": None,
            "message": f"连接超时: 无法连接到 {host}:{port} 或接收响应超时",
            "raw_response": None
        }
    except ConnectionRefusedError:
        return {
            "status": "error",
            "sent_command": command_dict,
            "server_response": None,
            "message": f"连接被拒绝: 请确保SDKdemo正在监听端口 {port}",
            "raw_response": None
        }
    except Exception as e:
        return {
            "status": "error",
            "sent_command": command_dict,
            "server_response": None,
            "message": f"通信失败: {str(e)}",
            "raw_response": None
        }

# 定义扫描仪相关工具
@tool
def initialize_scanner():
    """
    初始化扫描仪软件，发送init指令。

    这是扫描仪操作的第一步，必须在执行其他操作之前调用。
    如果扫描仪已经初始化，无需再次调用。
    """
    result = send_scanner_command({"cmd": "init"})
    if result["status"] == "success":
        return result["message"]
    else:
        raise Exception(f"初始化失败: {result['message']}")

@tool
def select_mode():
    """
    选择动态跟踪工作模式，发送selectMode指令。

    前置条件：扫描仪必须已经初始化。
    如果用户没有指定具体模式，使用默认的动态跟踪模式。
    """
    result = send_scanner_command({"cmd": "selectMode", "selectType": 2})
    if result["status"] == "success":
        return result["message"]
    else:
        raise Exception(f"选择模式失败: {result['message']}")

@tool
def new_project():
    """
    新建工程，发送newProject指令。

    前置条件：扫描仪必须已经初始化。
    用于创建新的扫描工程项目。
    """
    result = send_scanner_command({
        "cmd": "newProject",
        "path": "D:/3DAutoInspect/Project",
        "name": "project"
    })
    if result["status"] == "success":
        return result["message"]
    else:
        raise Exception(f"新建工程失败: {result['message']}")

@tool
def select_dynamic_mode():
    """
    切换动态跟踪模式，发送selectDynamicMode指令。

    前置条件：扫描仪必须已经初始化，并且已经选择工作模式。
    用于切换到动态跟踪的具体配置。
    """
    result = send_scanner_command({"cmd": "selectDynamicMode"})
    if result["status"] == "success":
        return result["message"]
    else:
        raise Exception(f"切换动态模式失败: {result['message']}")

@tool
def select_dynamic_info():
    """
    加载分组标志点信息，发送selectDynamicInfo指令。

    前置条件：必须已经进入动态跟踪模式。
    用于加载动态跟踪所需的分组标志点信息。
    """
    result = send_scanner_command({"cmd": "selectDynamicInfo"})
    if result["status"] == "success":
        return result["message"]
    else:
        raise Exception(f"加载动态信息失败: {result['message']}")

@tool
def start_scan():
    """
    开始扫描，发送startScan指令。

    前置条件：扫描仪必须已经初始化，并且已经完成必要的配置。
    如果只是简单的开始扫描请求，通常只需要初始化扫描仪即可调用此工具。
    """
    result = send_scanner_command({"cmd": "startScan"})
    if result["status"] == "success":
        return result["message"]
    else:
        raise Exception(f"开始扫描失败: {result['message']}")

@tool
def pause_scan():
    """
    暂停扫描，发送pauseScan指令。

    前置条件：扫描必须正在进行中。
    用于暂停当前正在进行的扫描操作。
    """
    result = send_scanner_command({"cmd": "pauseScan"})
    if result["status"] == "success":
        return result["message"]
    else:
        raise Exception(f"暂停扫描失败: {result['message']}")

@tool
def check_scanner_status():
    """
    检查扫描仪当前状态，发送status指令。

    用于查询扫描仪的当前状态，包括是否初始化、当前模式、扫描状态等。
    在执行复杂操作前，建议先调用此工具了解当前状态。
    """
    result = send_scanner_command({"cmd": "status"})
    if result["status"] == "success":
        return result["message"]
    else:
        # 如果状态查询失败，返回连接状态信息（不抛出异常）
        return f"无法获取扫描仪状态: {result['message']}. 可能扫描仪尚未连接或初始化。"

# 所有可用的工具列表
SCANNER_TOOLS = [
    check_scanner_status,
    initialize_scanner,
    select_mode,
    new_project,
    select_dynamic_mode,
    select_dynamic_info,
    start_scan,
    pause_scan
]