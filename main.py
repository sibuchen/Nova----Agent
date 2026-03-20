from agent.core import Nova

if __name__ == '__main__':
    agent = Nova()
    print("\n" + "=" * 50)
    print("✈️  欢迎使用 Nova 智能旅行助手 ✈️")
    print("=" * 50)
    print("💡 [系统提示]: 输入 '/q', '/quit' 或 '/exit' 退出对话，输入 '/clear' 清空上下文记忆。\n")
    print("🤖 Nova: 你好！我是智能旅行助手Nova~。我可以帮你查询城市的天气情况，或者根据天气为你推荐合适的旅游景点。请问有什么我可以帮你的吗？\n")
    
    while True:
        try:
            query = input("🧑‍💻 用户: ").strip()
        
        # 捕获 Ctrl+C 或 Ctrl+D 异常（优雅地处理用户的强行退出~）
        except (KeyboardInterrupt, EOFError):
            print("\n🤖👋: 每一次旅行都是新的开始，如果发现了新的风景，记得回来告诉 Nova 哦~👋🗺️")
            break

        # 处理用户退出命令
        if query.lower() in ['/q', '/quit', '/exit']:
            print("\n🤖👋: 每一次旅行都是新的开始，如果发现了新的风景，记得回来告诉 Nova 哦~👋🗺️")
            break
            
        # 处理用户清空上下文命令
        if query.lower() == '/clear':
            agent.chat_history.clear()
            print("🧹 [系统已清空所有历史对话上下文]\n")
            continue

        # 处理空输入
        if not query:
            continue
        
        # 调用 agent.run() 处理用户查询 （最低优先级 防止资源浪费👍）
        print("\n" + "✨" * 25)
        result = agent.run(query)
        print("✨" * 25 + "\n")
        print(f"🤖 Nova: {result}\n")
