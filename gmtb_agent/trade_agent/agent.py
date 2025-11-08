import os
from typing import Dict, Any, List
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver 
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_ollama import OllamaLLM
from langchain_core.tools import Tool

from gmtb_agent.trade_agent.tools.get_price import get_price_tools
from gmtb_agent.trade_agent.tools.get_quantity import get_quantity_tools
from gmtb_agent.trade_agent.tools.make_order import get_order_tools
from gmtb_agent.trade_agent.tools.sleep import get_sleep_tools


class TradeAgent:
    def __init__(self):
        # Ollama LLM 설정 (환경 변수로 base_url 설정 가능)
        ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.llm = OllamaLLM(
            model="llama3.2:3b",
            base_url=ollama_base_url,
            temperature=0.1
        )
        self.tools = self._setup_tools()
        self.agent = self._create_agent()
    
    def _setup_tools(self) -> List[Tool]:
        tools = []
        price_tools = get_price_tools()
        for tool_info in price_tools:
            tools.append(Tool(
                name=tool_info.name,
                description=tool_info.description,
                func=tool_info.func
            ))
        
        quantity_tools = get_quantity_tools()
        for tool_info in quantity_tools:
            tools.append(Tool(
                name=tool_info.name,
                description=tool_info.description,
                func=tool_info.func
            ))
        
        order_tools = get_order_tools()
        for tool_info in order_tools:
            tools.append(Tool(
                name=tool_info.name,
                description=tool_info.description,
                func=tool_info.func
            ))
        
        sleep_tools = get_sleep_tools()
        for tool_info in sleep_tools:
            tools.append(Tool(
                name=tool_info.name,
                description=tool_info.description,
                func=tool_info.func
            ))
        
        return tools
    
    def _create_agent(self):
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""당신은 암호화폐 거래 전문가입니다. Decision agent의 결과를 받아서 실제 매매를 수행해야 합니다.

주어진 정보:
- Decision agent의 결과(이후 주어질 정보):
- position: "buy", "sell", "hold"
- amount: 20, 40, 60, 80, 100 (신뢰도 %)
- reason: "string"

거래 규칙:
1. position이 "hold"이면 거래하지 않음
2. position이 "buy"이면 매수 거래 수행
3. position이 "sell"이면 매도 거래 수행
4. amount는 신뢰도(%)를 사용하여 거래량 계산

거래 프로세스:
1. 현재 가격 확인 (get_btcusdt_price)
2. 거래량 계산 (calculate_trading_quantity)
3. 실제 주문 실행 (execute_trading_order)
4. 주문 상태 조회 (get_order_status)
5. 미체결 주문 조회 후 지속 여부 판단 (get_open_orders)
6. 지속 여부가 있다면 wait_for_duration 도구로 10초 대기 후 가격, 주문 조회 후 재판단
7. 지속 여부가 없으면 주문 취소 (cancel_order)

한국어로 응답하세요."""),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Checkpointer 생성 (HumanInTheLoop를 위해 필요)
        checkpointer = InMemorySaver()
        
        # 에이전트 생성
        agent = create_agent(
            model=self.llm,
            tools=self.tools,
            system_prompt=prompt,
            middleware=[HumanInTheLoopMiddleware(
                interrupt_on={
                    "execute_trading_order": {"allowed_decisions": ["approve", "reject"]},
                }
            )],
            checkpointer=checkpointer,
        )
        
        return agent
    
    def run(self, decision_result: Dict[str, Any]) -> str:
        """
        Decision agent의 결과에 따라 실제 거래를 수행
        
        Args:
            decision_result: Decision agent의 결과
                {
                    "position": "buy|sell|hold",
                    "symbol": "BTCUSDT",
                    "amount": 20|40|60|80|100,
                    "reason": "string"
                }
        
        Returns:
            str: 거래 실행 결과
        """
        try:
            position = decision_result.get("position", "").lower()
            amount = decision_result.get("amount", 0)
            reason = decision_result.get("reason", "")
            
            if position == "hold":
                return f"거래 보류: {reason}"
            
            if position not in ["buy", "sell"]:
                return f"잘못된 거래 유형: {position}"
            
            if amount not in [20, 40, 60, 80, 100]:
                return f"잘못된 신뢰도: {amount}"
            
            # 한국어 position 변환
            position_kr = "매수" if position == "buy" else "매도"
            
            # 에이전트에게 거래 실행 요청
            input_text = f"""
Decision agent 결과:
- 거래 유형: {position_kr}
- 신뢰도: {amount}%
- 이유: {reason}

위 정보를 바탕으로 다음 순서로 거래를 실행해주세요:
1. 현재 BTCUSDT 가격 확인
2. {amount}% 신뢰도로 {position_kr} 거래량 계산
3. 실제 주문 실행

각 단계의 결과를 보고해주세요.
"""
            
            result = self.agent.invoke({"input": input_text})
            return result["output"]
            
        except Exception as e:
            return f"거래 실행 중 오류 발생: {str(e)}"
    
    def get_available_tools(self) -> List[str]:
        return [tool.name for tool in self.tools]


def main():
    print("=== Trade Agent 테스트 ===")
    trade_agent = TradeAgent()
    print(f"사용 가능한 Tools: {trade_agent.get_available_tools()}")
    
    test_cases = [
        {
            "position": "buy",
            "symbol": "BTCUSDT",
            "amount": 60,
            "reason": "가격 상승 예상"
        },
        {
            "position": "sell",
            "symbol": "BTCUSDT", 
            "amount": 40,
            "reason": "가격 하락 예상"
        },
        {
            "position": "hold",
            "symbol": "BTCUSDT",
            "amount": 0,
            "reason": "불확실한 시장 상황"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"테스트 케이스 {i}: {test_case['position'].upper()} - {test_case['amount']}%")
        print(f"{'='*60}")
        
        result = trade_agent.run(test_case)
        print(f"결과: {result}")


if __name__ == "__main__":
    main()
