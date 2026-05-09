# 🚀 PyTorch Tensor 零基础实战闯关智能体 (Interactive Tutor Agent)

![Version](https://img.shields.io/badge/version-v2.5.0-blue)
![Platform](https://img.shields.io/badge/Platform-Node--based_Workflow-orange)
![License](https://img.shields.io/badge/license-MIT-green)

这是一个基于大模型工作流（Workflow）搭建的交互式教学 Agent。它摒弃了传统大模型的单向文本输出，采用 **“大白话讲解 ➡️ Demo演示 ➡️ 动手挑战”** 的 12 步闭环闯关模式，带新手零压力打牢 PyTorch Tensor 的代码基本功。

本项目最大的技术亮点在于：**通过外挂 Python 代码节点，构建了极其严苛的底层状态机，彻底解决了大模型在复杂教学流程中的“注意力劫持”、“跳关幻觉”和“代码格式崩坏”等痛点。**

---

## 🌐 在线体验 (Online Demo)

本项目目前已部署于**北京理工大学 Agent 广场**。如果你想直接体验这种“铁血判卷”与“无缝流转”的极致交互，欢迎点击下方链接：
👉 **[点击此处，即刻开启你的 Tensor 闯关之旅！](https://agent.bit.edu.cn/product/llm/chat/d7oe13ulvndc72ofimrg)**

---

## 🌟 核心硬核特性 (Features)

* **🔄 严格的状态机流转**：通过 Python 节点截获并解析 LLM 输出，实现精准的教学环节控制（`init` 讲课 -> `demo` 演示 -> `challenge` 挑战 -> `next_round` 下一关）。
* **⚔️ 铁血判卷与防跳关机制**：在 Prompt 中植入“绝对红线”，严禁用户跨题作答。只要不符合当前关卡要求，一律判错，杜绝大模型的妥协与幻觉。
* **🛡️ 双重异常拦截器**：Python 节点内置“语义纠错”与“超级代码提取”外挂。无论大模型的 JSON 怎么崩坏、Markdown 标记怎么乱写，都能在底层被无情修复，保障前端完美渲染。
* **🎯 状态绝对绑定**：剥夺大模型对“知识点标题”的输出权，改由 Python 后台直连教案进行正则精准匹配，彻底告别前端展示与后台关卡的“状态错位”。

---

## 🛠️ 如何复刻部署 (Blueprint Replication)

由于部分平台不支持工作流文件一键导入，本指南提供详细的**“蓝图复刻法”**。只要你的智能体平台支持**“工作流编排 (Workflow)”**和**“代码节点 (Code Node)”**，即可按以下图纸 100% 复刻。

### 1. 准备工作：全局变量配置
在平台的全局变量/记忆设置中，初始化以下两个变量：
* `round_count` (字符串/数字)：默认值为 `1` （代表当前第1关）
* `current_phase` (字符串)：默认值为 `init` （代表初始讲解阶段）

### 2. 知识库配置 (Knowledge Base)
1. 下载本项目中的 `tensor_knowledge_1.txt`。
2. 上传至平台的知识库，设置分段规则为：**最大字符数（如 12000），不要按标题切分**，确保整个大纲作为一个完整的切片。
3. 检索策略设置：**Top K = 1**（确保每次都把完整教材喂给大模型，避免找不到内容导致的报错）。

### 3. 工作流拓扑结构 (Workflow Topology)
请按照以下顺序连接节点：
`Start` ➡️ `知识库检索` ➡️ `大模型` ➡️ `Python代码节点` ➡️ `变量赋值` ➡️ `End`

![工作流画布全貌](assets/workflow_canvas.png)

### 4. 节点详细配置 (Node Configurations)

#### 节点 A：知识库检索 (Knowledge Retrieval)
* **输入**：无论用户输入什么，查询词可以直接写死为一个宽泛词（如 `"PyTorch Tensor 核心知识"`），确保必定召回那唯一的 8000 字大分段。
* **输出**：提取检索到的纯文本，记为 `kb_content`。

#### 节点 B：大模型节点 (LLM)
* **输入参数**：
  * `query`：用户的最新输入
  * `kb_content`：知识库节点传来的教材文本
  * `round_count`：全局变量（当前关卡）
  * `current_phase`：全局变量（当前阶段）
* **System Prompt**：请完整复制本项目 `prompts/system_prompt.md` 中的内容。
* **输出**：大模型生成的纯文本（JSON结构），记为 `llm_result`。

#### 节点 C：代码节点 (Python State Machine)
*(这是整个系统的大脑，负责兜底防错与状态流转)*
* **输入参数**：
  * `llm_result`：大模型的输出文本
  * `round_val`：全局变量 `round_count`
  * `phase_val`：全局变量 `current_phase`
  * `kb_result`：知识库教材文本
* **代码内容**：请完整复制本项目 `nodes_code/code01_state_machine.py` 中的代码。
* **输出参数**：
  * `new_round`：计算后的新关卡号
  * `new_phase`：流转后的新阶段
  * `reply`：最终拼接好、完美排版、带 Debug 头的回复文本

#### 节点 D：变量赋值 (Variable Assignment)
* **操作**：
  * 将代码节点输出的 `new_round` 赋值给全局变量 `round_count`
  * 将代码节点输出的 `new_phase` 赋值给全局变量 `current_phase`

#### 节点 E：End 节点
* **输出**：输出代码节点生成的 `reply`。

---

## 🙋‍♂️ 参与贡献 (Contributing)
这套“底层状态机”架构不仅适用于教 Tensor，还可以教任何编程知识！
如果你有好的想法，欢迎提交 Pull Request，追加更多的关卡（如 `【关卡13】构建简单的神经网络`），只需按照 `tensor_knowledge_1.txt` 中的格式编写即可无缝接入本系统！

## 📄 开源协议 (License)
本项目采用 [MIT License](LICENSE) 开源。欢迎大家自由复刻、魔改并应用到自己的智能体中！