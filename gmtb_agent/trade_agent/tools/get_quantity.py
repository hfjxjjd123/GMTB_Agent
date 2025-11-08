import requests
import time
import hmac
import hashlib
import os
from typing import Dict, List, Any, Tuple, Callable
import math
from binance import Client



class Quantifier:
    def __init__(self):
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_SECRET_KEY")
        self.client = Client(api_key=self.api_key, api_secret=self.api_secret, testnet=True)
    
    def run(self, confidence: int, type: str):
        """
        거래량을 계산합니다.
        
        Args:
            confidence (int): 신뢰도 (20, 40, 60, 80, 100)
            type (str): 거래 유형 ("buy" 또는 "sell")
            
        Returns:
            Dict: 거래 정보
        """
        # 잔고 조회
        btc_balance_btc, usdt_balance = self._get_balance()
        price = self._get_price("BTCUSDT")
        
        # BTC 잔고를 USDT 가치로 변환
        btc_balance_usdt = btc_balance_btc * price
        
        # 전체 평가금 계산
        total_portfolio_value = btc_balance_usdt + usdt_balance
        
        # confidence에 따른 거래 금액 계산
        target_trading_amount = total_portfolio_value * (confidence / 100)
        
        # 거래 유형에 따른 실제 거래량 계산
        if type.lower() == "buy":
            # 매수: USDT 잔고 내에서만 가능
            available_usdt = usdt_balance
            actual_trading_amount = min(target_trading_amount, available_usdt)
            
            if actual_trading_amount < target_trading_amount:
                print(f"⚠️  부족한 금액: ${target_trading_amount - actual_trading_amount:,.2f}")
            
        elif type.lower() == "sell":
            # 매도: BTC 잔고 내에서만 가능
            available_btc_usdt = btc_balance_usdt
            actual_trading_amount = min(target_trading_amount, available_btc_usdt)
            
            if actual_trading_amount < target_trading_amount:
                print(f"⚠️  부족한 BTC 가치: ${target_trading_amount - actual_trading_amount:,.2f}")
        else:
            raise ValueError(f"잘못된 거래 유형: {type}. 'buy' 또는 'sell'을 사용하세요.")
        
        # BTC 수량으로 변환 (Binance 최소 주문 단위 고려)
        btc_quantity = (1000*actual_trading_amount // price) / 1000
        
        # Binance BTCUSDT 최소 주문 단위는 0.001 BTC
        min_quantity = 0.001
        btc_quantity = max(btc_quantity, min_quantity)
        
        # 실제 거래 금액 재계산
        final_trading_amount = btc_quantity * price
        
        print(f"=== 최종 거래 정보 ===")
        print(f"BTC 수량: {btc_quantity:.3f} BTC")
        print(f"최종 거래 금액: ${final_trading_amount:,.2f}")
        
        # 결과 반환
        result = {
            "type": type,
            "confidence": confidence,
            "btc_quantity": btc_quantity,
            "trading_amount_usdt": final_trading_amount,
            "btc_price": price,
            "total_portfolio_value": total_portfolio_value,
            "target_amount": target_trading_amount,
            "actual_amount": final_trading_amount,
            "is_limited": actual_trading_amount < target_trading_amount
        }
        
        return result


    def _get_balance(self) -> Tuple[float, float]:
        """
        계좌 잔액을 가져옵니다.
        
        Returns:
            Tuple[float, float]: (btc_balance_btc, usdt_balance)
            - btc_balance_btc: BTC 잔액 (BTC 단위)
            - usdt_balance: USDT 잔액
        """
        try:
            # 계좌 정보 조회
            account = self.client.get_account()
            
            # BTC와 USDT 잔액 추출
            btc_balance = 0.0
            usdt_balance = 0.0
            
            for balance in account['balances']:
                if balance['asset'] == 'BTC':
                    btc_balance = float(balance['free'])
                elif balance['asset'] == 'USDT':
                    usdt_balance = float(balance['free'])
            
            return btc_balance, usdt_balance
                
        except Exception as e:
            print(f"Error getting balance: {e}")
            return 0.0, 0.0
    
    def _get_price(self, symbol: str) -> float:
        """
        현재 가격을 가져옵니다.
        
        Returns:
            float: 가격
        """
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except Exception as e:
            print(f"Error getting price: {e}")
            return 0.0


# Tool 함수 정의 (LangChain 호환)
def calculate_trading_quantity_tool(confidence: int, trade_type: str) -> str:
    """
    신뢰도와 거래 유형에 따라 거래량을 계산합니다.
    
    Args:
        confidence (int): 신뢰도 (20, 40, 60, 80, 100)
        trade_type (str): 거래 유형 ("buy" 또는 "sell")
        
    Returns:
        str: 간단한 거래 결정 정보
    """
    quantifier = Quantifier()
    
    try:
        result = quantifier.run(confidence, trade_type)
        
        # 간단한 거래 결정 정보만 반환
        position = "매수" if result['type'] == 'buy' else "매도"
        btc_quantity = result['btc_quantity']
        
        # 최소 단위 0.001 BTC 보장
        if btc_quantity < 0.001:
            return f"거래 불가: {position} 가능한 BTC 수량이 최소 단위(0.001 BTC) 미만입니다."
        
        return f"{position} {btc_quantity:.3f} BTC"
        
    except Exception as e:
        return f"거래량 계산 오류: {str(e)}"

# Tool 정보 클래스
class ToolInfo:
    def __init__(self, name: str, description: str, func: Callable):
        self.name = name
        self.description = description
        self.func = func
    
    def invoke(self, **kwargs):
        return self.func(**kwargs)

# Tool 리스트
def get_quantity_tools():
    """
    거래량 계산 관련 Tool들을 반환합니다.
    
    Returns:
        list: Tool 정보 객체들의 리스트
    """
    return [
        ToolInfo(
            name="calculate_trading_quantity",
            description="신뢰도와 거래 유형에 따라 BTCUSDT 거래량을 계산합니다.",
            func=calculate_trading_quantity_tool
        )
    ]

def main():
    """
    테스트용 메인 함수
    """
    print("=== 거래량 계산 Tool 테스트 ===")
    
    # Tool 직접 호출 테스트
    print("\n1. 60% Buy 거래량 계산:")
    result1 = calculate_trading_quantity_tool(confidence=60, trade_type="buy")
    print(result1)
    
    print("\n2. 40% Sell 거래량 계산:")
    result2 = calculate_trading_quantity_tool(confidence=40, trade_type="sell")
    print(result2)
    
    print("\n=== Tool 리스트 확인 ===")
    tools = get_quantity_tools()
    for i, tool in enumerate(tools, 1):
        print(f"{i}. {tool.name}: {tool.description}")
    
    print("\n=== Tool 객체를 통한 호출 테스트 ===")
    for tool in tools:
        print(f"\n{tool.name} 호출:")
        result = tool.invoke(confidence=80, trade_type="buy")
        print(result)


if __name__ == "__main__":
    main()