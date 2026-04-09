# Please install OpenAI SDK first: `pip3 install openai`
import json
import os
from openai import OpenAI
from tools import calculator


client = OpenAI(
api_key = os.environ.get('OPEN_AI_KEY'),
    base_url="https://api.deepseek.com")
messages=[
            {"role": "system", "content": "你是一个计算助手，可以调用计算工具进行计算"},
        ]
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "执行基本的算术运算（加减乘除）",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "第一个数字"},
                    "b": {"type": "number", "description": "第二个数字"},
                    "operator": {"type": "string", "enum": ["+", "-", "*", "/"], "description": "运算符"}
                },
                "required": ["a", "b", "operator"]
            }
        }
    }
]
print("开始对话(输入quit退出)：")

while True:
    user_input = input("\n你：")
    if user_input == "quit":
        break

    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        stream=False,
        tools=tools,
        tool_choice="auto"

    )
    # 返回的JSON文件格式{
    #     "id": "d0c6cb18-6435-47f0-902f-1a3fdd3cbd0f",
    #     "object": "chat.completion",
    #     "created": 1730000000,
    #     "model": "deepseek-chat",
    #     "choices": [
    #         {
    #             "index": 0,
    #             "message": {
    #                 "role": "assistant",
    #                 "content": "这是模型的回复内容，也可能是空的。",
    #                 "tool_calls": [ // 可选字段，仅在需要调用函数时出现
    # {
    #     "id": "call_abc123",
    #     "type": "function",
    #     "function": {
    #         "name": "calculator",
    #         "arguments": "{\"a\": 3, \"b\": 5, \"operator\": \"*\"}"
    #     }
    # }
    # ]
    # },
    # "finish_reason": "stop"
    # }
    # ],
    # "usage": {
    #     "prompt_tokens": 125,
    #     "completion_tokens": 20,
    #     "total_tokens": 145
    # }
    # }
    message = response.choices[0].message
    if message.tool_calls:
        tool_call = message.tool_calls[0]
        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        print(f"[系统] 调用计算器: {arguments['a']} {arguments['operator']} {arguments['b']}")

        if function_name == "calculator":
            result = calculator(arguments["a"], arguments["b"], arguments["operator"])
            print(f"系统计算结果为：{result}")
            messages.append(message)
            messages.append({"role": "tool", "tool_call_id":tool_call.id,"content":result})

            response_Second = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                stream=False,
            )
            final_reply = response_Second.choices[0].message.content
            print("AI:",final_reply)
            messages.append({"role": "assistant", "content":final_reply})
        else:
            print("系统未知函数，跳过")
    else:
        assistant_reply = message.content
        print("AI:", assistant_reply)
        messages.append({"role": "assistant", "content": assistant_reply})

    MAX_HISTORY = 10  # 保留最近10条消息
    if len(messages) > MAX_HISTORY:
        # 保留 system 消息 + 最近的 MAX_HISTORY-1 条
        messages = [messages[0]] + messages[-(MAX_HISTORY - 1):]

