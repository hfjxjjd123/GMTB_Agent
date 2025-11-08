import asyncio
from gmtb_agent.decide_agent.agent import DecideAgent
from gmtb_agent.trade_agent.agent import TradeAgent

async def main():
    decide_agent = DecideAgent()
    decision = await decide_agent.run()
    trade_agent = TradeAgent()
    trade = trade_agent.run(decision)
    print(trade)

if __name__ == "__main__":
    asyncio.run(main())