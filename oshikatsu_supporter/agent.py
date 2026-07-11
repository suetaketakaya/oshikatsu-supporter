"""おしかつさぽーたー: エージェント定義。

構成:
- root_agent: 対話・オーケストレーション担当(おしかつさぽーたー本体)
- live_research_agent: Google検索グラウンディングによる調査担当
  (ADKの組み込みツール google_search は関数ツールと同居できないため、
   サブエージェントを AgentTool でラップする)
"""

import os

from google.adk.agents import Agent
from google.adk.tools import AgentTool, google_search
from google.genai import types

from .budget import assess_affordability, get_today
from .prompts import RESEARCH_INSTRUCTION, ROOT_INSTRUCTION

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")

# 思考モードを絞らないと内部思考でMAX_TOKENSに達し空応答になることがある
GEN_CONFIG = types.GenerateContentConfig(
    thinking_config=types.ThinkingConfig(thinking_level="low"),
    max_output_tokens=8192,
)

live_research_agent = Agent(
    name="live_research_agent",
    model=MODEL,
    description=(
        "ライブ・イベントの開催情報、チケット価格、交通費・宿泊費・グッズの相場を"
        "Google検索で調査して報告する"
    ),
    instruction=RESEARCH_INSTRUCTION,
    tools=[google_search],
    generate_content_config=GEN_CONFIG,
)

root_agent = Agent(
    name="oshikatsu_supporter",
    model=MODEL,
    description="推し活の遠征資金計画を一緒に考えてくれるオタク仲間AIエージェント",
    instruction=ROOT_INSTRUCTION,
    tools=[
        AgentTool(agent=live_research_agent),
        get_today,
        assess_affordability,
    ],
    generate_content_config=GEN_CONFIG,
)
