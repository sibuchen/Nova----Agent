# 客户端 调用LLM实现核心的Thought

from openai import OpenAI

class OpenAICompatibleClient:
    """
    一个用于调用任何兼容OpenAI接口的LLM服务的客户端
    """
    def __init__(self, model:str, api_key:str, base_url:str):
        self.model = model
        if not api_key:
            raise ValueError("API Key 不能为空，请检查配置文件或环境变量")
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def generate(self, messages:list) -> str:
        """
        调用LLM API来生成回应。
        """
        # print("正在调用大语言模型...")
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=False,
                temperature = 0.7  # 建议加上温度参数，0.7 适合推理任务
            )
            answer = response.choices[0].message.content
            print("大语言模型响应成功")
            return answer
        except Exception as e:
            print(f"调用LLM API时发生错误: {e}")
            return "错误:调用语言模型服务时出错。"
