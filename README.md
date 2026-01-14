# LangGraph框架验证系统

基于LangGraph框架验证"LLM -> Skills (Nodes) -> MCP (Model Context Protocol) -> 网络消息"的最小闭环。

## 🚀 快速开始

1. **安装uv**（如果尚未安装）
   ```powershell
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. **安装依赖**
   ```bash
   uv sync
   ```

3. **运行测试**
   ```bash
   uv run python demo_validation.py
   ```

## 项目概述

本项目实现了一个能够理解用户指令、调用相应工具并通过TCP协议发送JSON消息的代理系统。核心目标是验证从LLM指令到实际网络通信的完整链路。

## 核心架构

```
用户指令 → LLM识别意图 → LangGraph状态机 → MCP工具调用 → TCP网络通信 → SDKdemo
```

## 文件结构

```
QuickLLMDemo/
├── tcp_tool.py          # TCP传输工具函数
├── model_config.py      # 大模型配置和工具绑定
├── langgraph_workflow.py # LangGraph状态机和流程图
├── demo_validation.py   # 验证脚本
├── pyproject.toml       # 依赖配置(uv)
└── README.md           # 说明文档
```

## 环境部署

### 1. 安装uv包管理器

uv是一个快速的Python包管理器和安装程序。如果尚未安装，请选择以下方式之一安装：

#### Windows (推荐使用PowerShell)
```powershell
# 使用PowerShell安装
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

#### macOS/Linux
```bash
# 使用curl安装
curl -LsSf https://astral.sh/uv/install.sh | sh
```

验证安装：
```bash
uv --version
```

### 2. 使用uv sync安装依赖

`uv sync` 是uv的核心命令，它会自动：
- 创建虚拟环境（如果不存在）
- 安装所有项目依赖
- 处理依赖解析和锁定

```bash
# 在项目根目录执行
uv sync
```

### 3. 激活虚拟环境

uv sync会自动创建虚拟环境，您需要手动激活它：

#### Windows (PowerShell)
```powershell
.venv\Scripts\Activate.ps1
```

#### Windows (CMD)
```cmd
.venv\Scripts\activate.bat
```

#### Linux/macOS
```bash
source .venv/bin/activate
```

验证环境：
```bash
python --version
uv pip list | grep langgraph
```

### 4. 更新依赖

如果需要更新依赖或添加新包：

```bash
# 更新所有依赖到最新版本
uv sync --upgrade-package langgraph --upgrade-package langchain-openai

# 或者更新所有包
uv sync --upgrade-all
```

## 配置说明

### 1. 大模型配置

编辑 `model_config.py` 文件，配置贵司大模型的API信息：

```python
llm = ChatOpenAI(
    openai_api_key="YOUR_API_KEY",        # 替换为实际API密钥
    openai_api_base="YOUR_API_BASE_URL",  # 替换为实际API地址
    model_name="YOUR_MODEL_ID",           # 替换为实际模型ID
    temperature=0
)
```

### 2. SDKdemo配置

确保SDKdemo已正确配置：
- 启动SDKdemo程序
- 选择FreeScanTrak
- 点击socket
- 点击Initial进行初始化
- 确保TCP服务在3001端口监听

## 使用说明

### 快速开始

1. **安装依赖并激活环境**
```bash
uv sync
.venv\Scripts\Activate.ps1  # Windows PowerShell
# 或 source .venv/bin/activate  # Linux/macOS
```

2. **配置大模型API**
编辑 `model_config.py`，设置您的API密钥和端点

3. **启动SDKdemo**
确保SDKdemo在3001端口监听

4. **运行验证测试**

### 运行方式

#### 方式一：使用uv run（推荐）
无需激活虚拟环境，uv会自动处理：

```bash
# 基本验证测试
uv run python demo_validation.py

# 或者直接运行
uv run demo_validation.py
```

#### 方式二：激活虚拟环境后运行
```bash
# 激活虚拟环境
.venv\Scripts\Activate.ps1  # Windows PowerShell

# 运行脚本
python demo_validation.py
```

### 基本验证测试

运行基本验证测试，测试初始化扫描仪功能：

```bash
uv run python demo_validation.py
```

### 交互式演示

启动交互式演示模式，可以输入各种指令：

```
=== 交互式演示模式 ===
输入指令来控制扫描仪软件，输入'退出'结束演示
可用指令示例:
  - '初始化扫描仪'
  - '开始扫描'
  - '暂停扫描'
  - '选择工作模式'
```

## 支持的指令

系统支持以下指令对应的TCP命令：

| 用户指令 | TCP命令 | JSON格式 |
|---------|---------|----------|
| 初始化扫描仪 | init | `{"cmd":"init"}` |
| 选择工作模式 | selectMode | `{"cmd":"selectMode","selectType":2}` |
| 新建工程 | newProject | `{"cmd":"newProject","path":"D:/3DAutoInspect/Project","name":"project"}` |
| 切换动态模式 | selectDynamicMode | `{"cmd":"selectDynamicMode"}` |
| 加载标志点 | selectDynamicInfo | `{"cmd":"selectDynamicInfo"}` |
| 开始扫描 | startScan | `{"cmd":"startScan"}` |
| 暂停扫描 | pauseScan | `{"cmd":"pauseScan"}` |

## 验证要点

1. **LLM识别能力**: 大模型是否能准确将用户指令映射到对应工具
2. **MCP工具调用**: 工具函数是否正确封装TCP通信
3. **网络通信**: SDKdemo是否成功接收到JSON消息
4. **闭环反馈**: 工具执行结果是否能正确返回给用户

## 故障排除

### uv相关常见问题

1. **uv命令未找到**
   ```bash
   # 重新安装uv
   pip install uv
   # 或使用系统包管理器安装
   ```

2. **uv sync失败**
   ```bash
   # 清除缓存重试
   uv cache clean
   uv sync
   ```

3. **虚拟环境激活失败**
   ```bash
   # 检查虚拟环境路径
   ls -la .venv/
   # 重新创建虚拟环境
   uv sync --reinstall
   ```

### 项目相关常见问题

1. **连接超时**: 确保SDKdemo在3001端口监听
2. **工具调用失败**: 检查大模型API配置是否正确
3. **JSON解析错误**: 验证TCP消息格式是否符合要求

### 调试建议

- 使用NetAssist.exe等TCP工具监控3001端口通信
- 检查大模型返回的工具调用信息
- 验证TCP连接状态和端口可用性
- 使用uv pip list检查依赖是否正确安装
- 检查虚拟环境是否已激活：`which python` 或 `where python`

## 扩展开发

要添加新的指令工具：

1. 在 `tcp_tool.py` 中添加新的工具函数
2. 更新 `SCANNER_TOOLS` 列表
3. 在 `TOOL_FUNCTIONS` 映射中添加对应关系
4. 更新使用说明文档

## 技术栈

- **LangGraph**: 状态机和流程图管理
- **LangChain**: LLM集成和工具绑定
- **TCP Socket**: 网络通信
- **JSON**: 数据交换格式