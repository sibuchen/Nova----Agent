# 加载环境变量

import os
from dotenv import load_dotenv

# 加载 .env文件
load_dotenv()

LLM_BASE_URL = os.getenv('LLM_BASE_URL', "https://dashscope.aliyuncs.com/compatible-mode/v1")
LLM_API_KEY = os.getenv('LLM_API_KEY')
MODEL_ID = os.getenv('MODEL_ID', "qwen3.5-plus")
# 第一步：从 .env 文件把钥匙取出来，放到代码变量里（为了让你自己能用到，或者做判断）
TAVILY_API_KEY = os.getenv('TAVILY_API_KEY')

# 设置给 Tavily 使用的环境变量
# 第二步：如果取出来了，赶紧把它塞进系统环境变量里（因为 Tavily 库只认这里！ 真是一个固执的老板！） [笑死了 这个是Qwen3.5-Plus的回答]
if TAVILY_API_KEY:
    os.environ['TAVILY_API_KEY'] = TAVILY_API_KEY