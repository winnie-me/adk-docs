from google.adk.tools import ToolContext, FunctionTool

def update_user_preference(preference: str, value: str, tool_context: ToolContext):
    """사용자 특정 preference를 업데이트"""
    user_prefs_key = "user:preferences"
    # 현재 preferences 가져오거나 없으면 초기화
    preferences = tool_context.state.get(user_prefs_key, {})
    preferences[preference] = value
    # 업데이트된 dictionary를 state에 다시 쓰기
    tool_context.state[user_prefs_key] = preferences
    print(f"Tool: Updated user preference '{preference}' to '{value}'")
    return {"status": "success", "updated_preference": preference}

pref_tool = FunctionTool(func=update_user_preference)

# Agent에서:
# my_agent = Agent(..., tools=[pref_tool])

# LLM이 update_user_preference(preference='theme', value='dark', ...)를 호출하면:
# tool_context.state가 업데이트되고, 이 변경사항은
# resulting tool response event의 actions.state_delta에 포함됨
