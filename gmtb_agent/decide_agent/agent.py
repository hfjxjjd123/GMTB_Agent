from typing import Any
from gmtb_agent.decide_agent.tools.news import NewsTool
from gmtb_agent.decide_agent.tools.prediction import PredictionTool
from gmtb_agent.decide_agent.tools.decision import DecisionTool

class DecideAgent:
    def __init__(self):
        self.news_tool = NewsTool()
        self.predict_tool = PredictionTool()
        self.decision_tool = DecisionTool()

    async def run(self) -> dict[str, Any]:
        news = await self.news_tool.get_current_news()
        prediction = await self.predict_tool.get_position()
        decision = await self.decision_tool.make_decision(prediction, news)

        return decision