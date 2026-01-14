# LangGraph框架验证系统设计文档

## 项目概述

### 目标
验证"LLM -> Skills (Nodes) -> MCP (Model Context Protocol) -> 网络消息"的最小闭环，构建一个能够理解用户指令、调用相应工具并通过TCP协议发送JSON消息的代理系统。

### 核心价值
- **技术验证**: 验证大模型与工业设备控制的无缝集成
- **架构示范**: 展示LangGraph在多步流程控制中的应用
- **标准化**: 基于MCP协议实现工具调用的标准化

## 系统架构

### 整体架构图
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   用户指令输入    │ -> │   LLM意图识别    │ -> │  LangGraph状态机  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                       │
                                                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  MCP工具调用     │ -> │  TCP网络通信     │ -> │  SDKdemo设备控制  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 组件详细说明

#### 1. LLM层 (模型配置层)
**文件**: `model_config.py`

**职责**:
- 配置大模型API参数
- 绑定工具集到LLM
- 提供统一的模型调用接口

**关键特性**:
- 支持OpenAI兼容接口
- 工具绑定自动完成
- 配置集中管理

#### 2. MCP工具层 (工具封装层)
**文件**: `tcp_tool.py`

**职责**:
- 封装TCP通信功能
- 实现扫描仪控制命令
- 提供标准化的工具接口

**工具列表**:
- `initialize_scanner()` - 初始化扫描仪
- `select_mode()` - 选择工作模式
- `new_project()` - 新建工程
- `select_dynamic_mode()` - 切换动态模式
- `select_dynamic_info()` - 加载标志点信息
- `start_scan()` - 开始扫描
- `pause_scan()` - 暂停扫描

#### 3. LangGraph工作流层 (流程控制层)
**文件**: `langgraph_workflow.py`

**职责**:
- 定义状态机结构
- 管理节点间流转
- 处理工具执行结果

**状态定义**:
```python
class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
```

**节点设计**:
- **Agent节点**: 处理用户输入，决定是否调用工具
- **Tools节点**: 执行具体的工具调用
- **条件判断**: 根据工具调用情况决定流程走向

#### 4. 验证层 (测试演示层)
**文件**: `demo_validation.py`

**职责**:
- 提供验证测试框架
- 支持交互式演示
- 输出详细执行日志

## 数据流设计

### 正向数据流 (用户指令 → 设备控制)

1. **用户输入处理**
   ```
   用户: "帮我把扫描仪软件打开并初始化"
   → HumanMessage(content="帮我把扫描仪软件打开并初始化")
   ```

2. **LLM意图识别**
   ```
   LLM分析 → 识别"打开并初始化"意图
   → 调用initialize_scanner工具
   ```

3. **工具执行**
   ```
   initialize_scanner()
   → send_scanner_command({"cmd": "init"})
   → TCP发送JSON到127.0.0.1:3001
   ```

4. **设备响应**
   ```
   SDKdemo接收指令 → 执行初始化操作
   → 返回执行结果
   ```

### 反向数据流 (设备状态 → 用户反馈)

1. **工具执行结果**
   ```
   ToolMessage(content="成功发送指令: {'cmd':'init'}")
   ```

2. **LLM生成响应**
   ```
   LLM处理工具结果 → 生成用户友好的响应
   → "扫描仪初始化成功"
   ```

## 关键技术实现

### 1. TCP通信实现

**核心函数**: `send_scanner_command()`

**特性**:
- 超时机制 (5秒超时)
- 异常处理 (连接拒绝、超时等)
- JSON序列化/反序列化

**代码示例**:
```python
def send_scanner_command(command_dict: dict):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(5)
        s.connect((host, port))
        message = json.dumps(command_dict)
        s.sendall(message.encode('utf-8'))
```

### 2. LangGraph状态机设计

**图结构**:
```
Agent节点 → 条件判断 → Tools节点 → Agent节点
     ↓
    END
```

**条件判断逻辑**:
```python
def should_continue(state: State):
    if last_message has tool_calls:
        return "tools"
    return END
```

### 3. 工具绑定机制

**工具映射**:
```python
TOOL_FUNCTIONS = {
    "initialize_scanner": SCANNER_TOOLS[0],
    "select_mode": SCANNER_TOOLS[1],
    # ... 其他工具映射
}
```

## 配置管理

### 环境配置
- **虚拟环境**: 使用uv管理依赖
- **API配置**: 集中管理大模型参数
- **网络配置**: TCP连接参数可配置

### 配置文件
- `pyproject.toml`: 依赖管理和项目配置
- `model_config.py`: 大模型API配置

## 扩展性设计

### 添加新工具
1. 在`tcp_tool.py`中定义新工具函数
2. 添加到`SCANNER_TOOLS`列表
3. 更新`TOOL_FUNCTIONS`映射
4. 更新文档说明

### 支持新设备
1. 实现新的TCP通信模块
2. 定义对应的工具集
3. 集成到现有工作流

### 工作流扩展
1. 添加新的状态节点
2. 定义新的条件判断逻辑
3. 扩展图结构

## 错误处理与容错

### 网络层错误
- TCP连接超时处理
- 连接拒绝重试机制
- JSON序列化异常捕获

### 工具层错误
- 工具调用异常处理
- 参数验证机制
- 错误信息标准化

### 工作流错误
- 状态机异常恢复
- 消息处理容错
- 循环检测与防止

## 性能考虑

### 响应时间优化
- TCP连接复用
- 异步工具调用支持
- 缓存机制实现

### 资源管理
- 连接池管理
- 内存使用优化
- 并发控制

## 安全考虑

### 数据安全
- API密钥保护
- 网络通信加密
- 输入验证与清理

### 访问控制
- 设备操作权限控制
- 用户身份验证
- 操作日志记录

## 测试策略

### 单元测试
- 工具函数测试
- 状态机节点测试
- 配置管理测试

### 集成测试
- 端到端流程测试
- 网络通信测试
- 异常场景测试

### 性能测试
- 并发用户测试
- 响应时间测试
- 资源使用测试

## 部署方案

### 开发环境
- 使用uv管理虚拟环境
- 本地TCP服务测试
- 调试模式支持

### 生产环境
- 容器化部署
- 监控与日志
- 自动扩缩容

## 未来规划

### 短期目标
- 完善错误处理机制
- 添加更多扫描仪指令
- 优化用户交互体验

### 中长期目标
- 支持多设备并行控制
- 实现图形化界面
- 集成更多工业协议

---

## 附录

### 依赖关系图
```
langgraph_workflow.py ← model_config.py ← tcp_tool.py
        ↓
   demo_validation.py
```

### 技术栈版本要求
- Python >= 3.9
- LangGraph >= 0.0.40
- LangChain-OpenAI >= 0.1.0
- LangChain-Core >= 0.1.0

### 相关文档
- [README.md](README.md) - 用户使用指南
- [pyproject.toml](pyproject.toml) - 项目配置