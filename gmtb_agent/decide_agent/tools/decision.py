import datetime
from gmtb_agent.decide_agent.const import SYMBOL, OPENAI_DECISION_MODEL
import json
from typing import Any
import os
from openai import OpenAI

class DecisionTool:
    def __init__(self):
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def make_decision(self, prediction: dict[str, Any], news: str) -> dict[str, Any]:
        try:
            prompt = self.get_prompt(SYMBOL, prediction, news)
            response = self.openai_client.chat.completions.create(
                model=OPENAI_DECISION_MODEL,
                messages=[{"role": "user", "content": prompt}],
            )
            response_json = json.loads(response.choices[0].message.content)
            if response_json is None:
                return None
            return response_json
        except Exception as e:
            print(f"Error making decision: {e}")
            return None
    
    def get_prompt(self, symbol: str, prediction: str, news: str) -> str:
        return f"""
You are "Financial TradingDecision Maker".

GOAL
- Make a trading decision for Binance USDⓈ-M {symbol} Perpetuals based on 'next tick price prediction' and 'news'.
- DO NOT give trading conclusions or recommendations. Only deliver a structured JSON.

NEXT TICK PRICE PREDICTION:
{prediction}

NEWS:
{news}

OUTPUT (JSON ONLY — no prose outside JSON)
Return a single JSON object with this exact shape:

{{
  "position": "buy|sell|hold",
  "symbol": "{symbol}",
  "amount": 20|40|60|80|100,
  "reason": "string(one sentence)"
}}
"""



