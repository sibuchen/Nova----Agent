# 主循环逻辑（ReAct 循环：Thought-Action-Observation）
import re
from .prompt import AGENT_SYSTEM_PROMPT
from tools import available_tools
from llm.client import OpenAICompatibleClient
from config.settings import LLM_API_KEY,LLM_BASE_URL,MODEL_ID

# Nova（诺瓦）-- TravelAgent（智能旅行助手）
# Nova在拉丁语意为“新的”，天文学中指“新星”。每一次旅行都是新的开始，发现新的风景~
class Nova:
    def __init__(self):
        # 初始化LLM客户端
        self.llm = OpenAICompatibleClient(model=MODEL_ID, api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
        # 保存一轮对话的多次调用记忆
        self.history = []
        # 保存多轮对话的短时记忆上下文
        self.chat_history = []

    def run(self, user_query):
        # 将最新请求加入全局会话历史
        self.chat_history.append(f"用户: {user_query}")
        # 本次 TAO 推理的上下文基于历史多轮对话
        self.history = list(self.chat_history)

        for i in range(5): # 最大循环5次 防止死循环
            print(f"🔄 [第 {i + 1} 轮推理]")

            # 1.构建Prompt
            messages = [
                {'role': 'system', 'content': AGENT_SYSTEM_PROMPT},
                {'role': 'user', 'content': "\n".join(self.history)}
            ]

            # 2.调用LLM
            llm_output = self.llm.generate(messages)
            #  模型可能会输出多余的Thought-Action, 需要截断只保留第一对
            match = re.search(r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)', llm_output, re.DOTALL)
            if match:
                truncated = match.group(1).strip()
                if truncated != llm_output.strip():
                    llm_output = truncated
                    print("⚠️ 已截断多余的 Thought-Action 对")

            self.history.append(llm_output)

            # 提取并美化打印Thought
            thought_match = re.search(r"Thought:\s*(.*?)(?=Action:|$)", llm_output, re.DOTALL)
            thought_str = thought_match.group(1).strip() if thought_match else "独立思考中..."
            print(f"🤔 【Thought】(思考): {thought_str}")

            # 3.解析Action
            action_match = re.search(r"Action:\s*(.*)", llm_output, re.DOTALL)
            if not action_match:
                observation = "错误: 未能解析到 Action 字段。请确保你的回复严格遵循 'Thought: ... Action: ...' 的格式。"
                observation_str = f"Observation: {observation}"
                print(f"🚨 【Observation】(观察异常): {observation}")
                print("-" * 50)
                self.history.append(observation_str)
                continue
            action_str = action_match.group(1).strip()
            print(f"🎬 【Action】(行动): {action_str}")

            # 4.执行逻辑
            finish_match = re.match(r"Finish\s*\[(.*)\]", action_str, re.DOTALL)
            if finish_match:
                final_answer = finish_match.group(1)
                print(f"🎯 【完成】: 最终目标已达成！\n" + "=" * 50)
                # 将最终回答存入历史，成为上下文的一部分
                self.chat_history.append(f"助手: {final_answer}")
                return final_answer

            # 解析工具调用
            tool_match = re.search(r"(\w+)\(", action_str)
            if not tool_match:
                observation = f"错误: 无法识别工具调用格式 '{action_str}'"
                self.history.append(f"Observation: {observation}")
                continue

            tool_name = tool_match.group(1)
            
            # 支持传入JSON格式的参数
            import json
            kwargs = {}
            json_match = re.search(r"\((\{.*?\})\)", action_str, re.DOTALL)
            if json_match:
                try:
                    kwargs = json.loads(json_match.group(1))
                except json.JSONDecodeError:
                    observation = f"错误: JSON 解析失败。确保参数是合法的JSON对象。原始输入: {action_str}"
                    self.history.append(f"Observation: {observation}")
                    continue
            else:
                # 兼容旧有的 key="value" 格式
                args_pattern = r'(\w+)\s*=\s*["\']([^"\']*?)["\']'
                found_args = re.findall(args_pattern, action_str)
                if not found_args:
                    observation = f"错误: 未能识别工具参数。请确保参数格式为JSON字典。原始输入: {action_str}"
                    self.history.append(f"Observation: {observation}")
                    continue
                kwargs = dict(found_args)

            if tool_name in available_tools:
                print(f"  └─⚙️ 正在调用外部工具: {tool_name}, 参数: {kwargs}")
                try:
                    observation = available_tools[tool_name](**kwargs)
                except Exception as e:
                    observation = f"工具执行出错: {str(e)}"
            else:
                observation = f"错误:未定义的工具 '{tool_name}'"

            # 5.记录观察结果
            observation_str = f"Observation: {observation}"
            print(f"👀 【Observation】(观察结果): {observation}")
            print("-" * 50)
            self.history.append(observation_str)

        
        fallback_msg = "达到最大尝试次数，未能完成任务。"
        self.chat_history.append(f"助手: {fallback_msg}")
        return fallback_msg