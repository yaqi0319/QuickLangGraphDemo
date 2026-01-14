"""
TCP传输工具模块 - 实现与SDKdemo的TCP通信
"""
import socket
import json
from langchain_core.tools import tool

def send_scanner_command(command_dict: dict):
    """
    通过TCP发送指令到SDKdemo (端口3001)

    Args:
        command_dict: 要发送的指令字典

    Returns:
        str: 发送结果信息
    """
    host = '127.0.0.1'
    port = 3001

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)  # 设置5秒超时
            s.connect((host, port))
            message = json.dumps(command_dict)
            s.sendall(message.encode('utf-8'))
            return f"成功发送指令: {message}"
    except socket.timeout:
        return f"连接超时: 无法连接到 {host}:{port}"
    except ConnectionRefusedError:
        return f"连接被拒绝: 请确保SDKdemo正在监听端口 {port}"
    except Exception as e:
        return f"发送失败: {str(e)}"

# 定义扫描仪相关工具
@tool
def initialize_scanner():
    """初始化扫描仪软件，发送init指令。"""
    return send_scanner_command({"cmd": "init"})

@tool
def select_mode():
    """选择动态跟踪工作模式，发送selectMode指令。"""
    return send_scanner_command({"cmd": "selectMode", "selectType": 2})

@tool
def new_project():
    """新建工程，发送newProject指令。"""
    return send_scanner_command({
        "cmd": "newProject",
        "path": "D:/3DAutoInspect/Project",
        "name": "project"
    })

@tool
def select_dynamic_mode():
    """切换动态跟踪模式，发送selectDynamicMode指令。"""
    return send_scanner_command({"cmd": "selectDynamicMode"})

@tool
def select_dynamic_info():
    """加载分组标志点信息，发送selectDynamicInfo指令。"""
    return send_scanner_command({"cmd": "selectDynamicInfo"})

@tool
def start_scan():
    """开始扫描，发送startScan指令。"""
    return send_scanner_command({"cmd": "startScan"})

@tool
def pause_scan():
    """暂停扫描，发送pauseScan指令。"""
    return send_scanner_command({"cmd": "pauseScan"})

# 所有可用的工具列表
SCANNER_TOOLS = [
    initialize_scanner,
    select_mode,
    new_project,
    select_dynamic_mode,
    select_dynamic_info,
    start_scan,
    pause_scan
]