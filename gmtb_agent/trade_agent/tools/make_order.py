import os
from typing import Dict, Optional, Callable
from binance import Client
from binance.exceptions import BinanceAPIException


class OrderExecutor:
    """
    Binance testnet에서 실제 거래를 수행하는 클래스
    """
    
    def __init__(self):
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_SECRET_KEY")
        self.client = Client(api_key=self.api_key, api_secret=self.api_secret, testnet=True)
    
    def execute_order(self, position: str, quantity: float) -> Dict:
        """
        실제 거래를 실행합니다.
        
        Args:
            position (str): 거래 유형 ("매수" 또는 "매도")
            quantity (float): BTC 수량
            
        Returns:
            Dict: 주문 결과 정보
        """
        try:
            # position을 영어로 변환
            side = "BUY" if position == "매수" else "SELL"
            
            # 주문 실행
            order = self.client.create_order(
                symbol='BTCUSDT',
                side=side,
                type='MARKET',
                quantity=quantity
            )
            
            return {
                "success": True,
                "order_id": order['orderId'],
                "symbol": order['symbol'],
                "side": order['side'],
                "quantity": float(order['executedQty']),
                "status": order['status'],
                "message": f"{position} {quantity:.3f} BTC 주문이 성공적으로 실행되었습니다."
            }
            
        except BinanceAPIException as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"{position} 주문 실행 실패: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"주문 실행 중 오류 발생: {str(e)}"
            }
    
    def get_open_orders(self) -> Dict:
        """
        미체결 주문 목록을 조회합니다.
        
        Returns:
            Dict: 미체결 주문 목록과 상태 정보
        """
        try:
            open_orders = self.client.get_open_orders(symbol='BTCUSDT')
            
            if not open_orders:
                return {
                    "success": True,
                    "orders": [],
                    "count": 0,
                    "message": "미체결 주문이 없습니다."
                }
            
            formatted_orders = []
            for order in open_orders:
                formatted_orders.append({
                    "order_id": order['orderId'],
                    "symbol": order['symbol'],
                    "side": "매수" if order['side'] == "BUY" else "매도",
                    "type": order['type'],
                    "quantity": float(order['origQty']),
                    "price": float(order['price']) if order['price'] != '0.00000000' else None,
                    "status": order['status'],
                    "time": order['time']
                })
            
            return {
                "success": True,
                "orders": formatted_orders,
                "count": len(formatted_orders),
                "message": f"{len(formatted_orders)}개의 미체결 주문이 있습니다."
            }
            
        except BinanceAPIException as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"미체결 주문 조회 실패: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"미체결 주문 조회 중 오류 발생: {str(e)}"
            }
    
    def cancel_order(self, order_id: int) -> Dict:
        """
        특정 주문을 취소합니다.
        
        Args:
            order_id (int): 취소할 주문 ID
            
        Returns:
            Dict: 주문 취소 결과 정보
        """
        try:
            result = self.client.cancel_order(symbol='BTCUSDT', orderId=order_id)
            
            return {
                "success": True,
                "order_id": result['orderId'],
                "symbol": result['symbol'],
                "status": result['status'],
                "message": f"주문 ID {order_id}가 성공적으로 취소되었습니다."
            }
            
        except BinanceAPIException as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"주문 취소 실패: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"주문 취소 중 오류 발생: {str(e)}"
            }
    
    def get_order_status(self, order_id: int) -> Dict:
        """
        특정 주문의 상태를 조회합니다.
        
        Args:
            order_id (int): 조회할 주문 ID
            
        Returns:
            Dict: 주문 상태 정보
        """
        try:
            order = self.client.get_order(symbol='BTCUSDT', orderId=order_id)
            
            return {
                "success": True,
                "order_id": order['orderId'],
                "symbol": order['symbol'],
                "side": "매수" if order['side'] == "BUY" else "매도",
                "type": order['type'],
                "quantity": float(order['origQty']),
                "executed_quantity": float(order['executedQty']),
                "price": float(order['price']) if order['price'] != '0.00000000' else None,
                "status": order['status'],
                "time": order['time'],
                "message": f"주문 ID {order_id}의 상태: {order['status']}"
            }
            
        except BinanceAPIException as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"주문 상태 조회 실패: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"주문 상태 조회 중 오류 발생: {str(e)}"
            }


# Tool 함수 정의 (LangChain 호환)
def execute_trading_order_tool(position: str, quantity: float) -> str:
    """
    실제 testnet 계좌에서 거래를 실행합니다.
    
    Args:
        position (str): 거래 유형 ("매수" 또는 "매도")
        quantity (float): BTC 수량 (최소 0.001)
        
    Returns:
        str: 주문 실행 결과
    """
    # 입력 검증
    if position not in ["매수", "매도"]:
        return "오류: position은 '매수' 또는 '매도'여야 합니다."
    
    if quantity < 0.001:
        return "오류: quantity는 최소 0.001 BTC 이상이어야 합니다."
    
    executor = OrderExecutor()
    result = executor.execute_order(position, quantity)
    
    if result["success"]:
        return f"✅ {result['message']} (주문ID: {result['order_id']})"
    else:
        return f"❌ {result['message']}"


def get_open_orders_tool() -> str:
    """
    미체결 주문 목록을 조회합니다.
    
    Returns:
        str: 미체결 주문 목록 정보
    """
    executor = OrderExecutor()
    result = executor.get_open_orders()
    
    if result["success"]:
        if result["count"] == 0:
            return f"📋 {result['message']}"
        
        orders_text = f"📋 {result['message']}\n\n"
        for i, order in enumerate(result["orders"], 1):
            orders_text += f"{i}. 주문ID: {order['order_id']}\n"
            orders_text += f"   유형: {order['side']} ({order['type']})\n"
            orders_text += f"   수량: {order['quantity']:.6f} BTC\n"
            if order['price']:
                orders_text += f"   가격: ${order['price']:.2f}\n"
            orders_text += f"   상태: {order['status']}\n\n"
        
        return orders_text.strip()
    else:
        return f"❌ {result['message']}"


def cancel_order_tool(order_id: int) -> str:
    """
    특정 주문을 취소합니다.
    
    Args:
        order_id (int): 취소할 주문 ID
        
    Returns:
        str: 주문 취소 결과
    """
    executor = OrderExecutor()
    result = executor.cancel_order(order_id)
    
    if result["success"]:
        return f"✅ {result['message']}\n📋 주문ID: {result['order_id']}\n📊 상태: {result['status']}"
    else:
        return f"❌ {result['message']}"


def get_order_status_tool(order_id: int) -> str:
    """
    특정 주문의 상태를 조회합니다.
    
    Args:
        order_id (int): 조회할 주문 ID
        
    Returns:
        str: 주문 상태 정보
    """
    executor = OrderExecutor()
    result = executor.get_order_status(order_id)
    
    if result["success"]:
        status_text = f"📋 {result['message']}\n\n"
        status_text += f"주문ID: {result['order_id']}\n"
        status_text += f"심볼: {result['symbol']}\n"
        status_text += f"유형: {result['side']} ({result['type']})\n"
        status_text += f"주문수량: {result['quantity']:.6f} BTC\n"
        status_text += f"체결수량: {result['executed_quantity']:.6f} BTC\n"
        if result['price']:
            status_text += f"가격: ${result['price']:.2f}\n"
        status_text += f"상태: {result['status']}\n"
        status_text += f"시간: {result['time']}"
        
        return status_text
    else:
        return f"❌ {result['message']}"


# Tool 정보 클래스
class ToolInfo:
    def __init__(self, name: str, description: str, func: Callable):
        self.name = name
        self.description = description
        self.func = func
    
    def invoke(self, **kwargs):
        return self.func(**kwargs)


# Tool 리스트
def get_order_tools():
    """
    주문 실행 및 관리 관련 Tool들을 반환합니다.
    
    Returns:
        list: Tool 정보 객체들의 리스트
    """
    return [
        ToolInfo(
            name="execute_trading_order",
            description="실제 testnet 계좌에서 BTCUSDT 거래를 실행합니다.",
            func=execute_trading_order_tool
        ),
        ToolInfo(
            name="get_open_orders",
            description="미체결 주문 목록을 조회합니다.",
            func=get_open_orders_tool
        ),
        ToolInfo(
            name="cancel_order",
            description="특정 주문 ID로 주문을 취소합니다.",
            func=cancel_order_tool
        ),
        ToolInfo(
            name="get_order_status",
            description="특정 주문 ID의 상태를 조회합니다.",
            func=get_order_status_tool
        )
    ]


def main():
    """
    테스트용 메인 함수
    """
    print("=== 거래 실행 및 미체결 주문 관리 Tool 테스트 ===")
    
    # Tool 직접 호출 테스트
    print("\n1. 매수 주문 테스트 (0.001 BTC):")
    result1 = execute_trading_order_tool(position="매수", quantity=0.001)
    print(result1)
    
    print("\n2. 매도 주문 테스트 (0.001 BTC):")
    result2 = execute_trading_order_tool(position="매도", quantity=0.001)
    print(result2)
    
    print("\n=== 미체결 주문 관리 기능 테스트 ===")
    
    print("\n3. 미체결 주문 조회:")
    result3 = get_open_orders_tool()
    print(result3)
    
    print("\n4. 주문 상태 조회 테스트 (예시 주문 ID: 123456):")
    result4 = get_order_status_tool(123456)
    print(result4)
    
    print("\n5. 특정 주문 취소 테스트 (예시 주문 ID: 123456):")
    result5 = cancel_order_tool(123456)
    print(result5)
    
    print("\n6. 전체 주문 취소 테스트:")
    result6 = cancel_all_orders_tool()
    print(result6)
    
    print("\n=== Tool 리스트 확인 ===")
    tools = get_order_tools()
    for i, tool in enumerate(tools, 1):
        print(f"{i}. {tool.name}: {tool.description}")
    
    print("\n=== Tool 객체를 통한 호출 테스트 ===")
    print("\n거래 실행 Tool 테스트:")
    trading_tool = next(tool for tool in tools if tool.name == "execute_trading_order")
    result = trading_tool.invoke(position="매수", quantity=0.001)
    print(result)
    
    print("\n미체결 주문 조회 Tool 테스트:")
    open_orders_tool = next(tool for tool in tools if tool.name == "get_open_orders")
    result = open_orders_tool.invoke()
    print(result)


if __name__ == "__main__":
    main()
