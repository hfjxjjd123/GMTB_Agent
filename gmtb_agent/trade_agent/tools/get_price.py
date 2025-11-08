import requests
import time
from typing import Dict, Optional, Callable
from datetime import datetime


class PriceFetcher:
    """
    Binance API를 사용하여 BTCUSDT 가격을 조회하는 도구
    """
    
    def __init__(self):
        self.base_url = "https://api.binance.com/api/v3"
        self.testnet_url = "https://testnet.binance.vision/api/v3"
        self.use_testnet = True  # 테스트넷 사용 여부
        
    def get_btcusdt_price(self, use_testnet: bool = None) -> Optional[Dict]:
        """
        BTCUSDT 현재 가격을 조회합니다.
        
        Args:
            use_testnet (bool): 테스트넷 사용 여부 (None이면 기본값 사용)
            
        Returns:
            Dict: 가격 정보가 포함된 딕셔너리
            {
                'symbol': 'BTCUSDT',
                'price': '50000.00',
                'timestamp': 1234567890,
                'datetime': '2024-01-01 12:00:00'
            }
        """
        if use_testnet is not None:
            self.use_testnet = use_testnet
            
        url = f"{self.testnet_url if self.use_testnet else self.base_url}/ticker/price"
        params = {'symbol': 'BTCUSDT'}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # 타임스탬프 추가
            current_time = int(time.time() * 1000)
            data['timestamp'] = current_time
            data['datetime'] = datetime.fromtimestamp(current_time / 1000).strftime('%Y-%m-%d %H:%M:%S')
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"API 요청 오류: {e}")
            return None
        except Exception as e:
            print(f"가격 조회 오류: {e}")
            return None
    
    def get_btcusdt_24hr_stats(self, use_testnet: bool = None) -> Optional[Dict]:
        """
        BTCUSDT 24시간 통계를 조회합니다.
        
        Args:
            use_testnet (bool): 테스트넷 사용 여부
            
        Returns:
            Dict: 24시간 통계 정보
        """
        if use_testnet is not None:
            self.use_testnet = use_testnet
            
        url = f"{self.testnet_url if self.use_testnet else self.base_url}/ticker/24hr"
        params = {'symbol': 'BTCUSDT'}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # 타임스탬프 추가
            current_time = int(time.time() * 1000)
            data['timestamp'] = current_time
            data['datetime'] = datetime.fromtimestamp(current_time / 1000).strftime('%Y-%m-%d %H:%M:%S')
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"API 요청 오류: {e}")
            return None
        except Exception as e:
            print(f"24시간 통계 조회 오류: {e}")
            return None
    


# Tool 함수 정의 (LangChain 호환)
def get_btcusdt_price_tool(use_testnet: bool = True) -> str:
    """
    BTCUSDT의 현재 가격을 조회합니다.
    
    Args:
        use_testnet (bool): 테스트넷 사용 여부 (기본값: True)
        
    Returns:
        str: 가격 정보를 포함한 문자열
    """
    fetcher = PriceFetcher()
    price_data = fetcher.get_btcusdt_price(use_testnet)
    
    if price_data:
        return f"BTCUSDT 현재 가격: ${price_data['price']} (조회 시간: {price_data['datetime']})"
    else:
        return "BTCUSDT 가격 조회에 실패했습니다."

def get_btcusdt_24hr_stats_tool(use_testnet: bool = True) -> str:
    """
    BTCUSDT의 24시간 통계를 조회합니다.
    
    Args:
        use_testnet (bool): 테스트넷 사용 여부 (기본값: True)
        
    Returns:
        str: 24시간 통계 정보를 포함한 문자열
    """
    fetcher = PriceFetcher()
    stats_data = fetcher.get_btcusdt_24hr_stats(use_testnet)
    
    if stats_data:
        return f"""BTCUSDT 24시간 통계:
- 현재 가격: ${stats_data['lastPrice']}
- 24시간 변화율: {stats_data['priceChangePercent']}%
- 24시간 최고가: ${stats_data['highPrice']}
- 24시간 최저가: ${stats_data['lowPrice']}
- 24시간 거래량: {stats_data['volume']} BTC
- 24시간 거래대금: ${stats_data['quoteVolume']} USDT
조회 시간: {stats_data['datetime']}"""
    else:
        return "BTCUSDT 24시간 통계 조회에 실패했습니다."

# Tool 정보 클래스
class ToolInfo:
    def __init__(self, name: str, description: str, func: Callable):
        self.name = name
        self.description = description
        self.func = func
    
    def invoke(self, **kwargs):
        return self.func(**kwargs)

# Tool 리스트
def get_price_tools():
    """
    가격 조회 관련 Tool들을 반환합니다.
    
    Returns:
        list: Tool 정보 객체들의 리스트
    """
    return [
        ToolInfo(
            name="get_btcusdt_price",
            description="BTCUSDT의 현재 가격을 조회합니다.",
            func=get_btcusdt_price_tool
        ),
        ToolInfo(
            name="get_btcusdt_24hr_stats", 
            description="BTCUSDT의 24시간 통계를 조회합니다.",
            func=get_btcusdt_24hr_stats_tool
        )
    ]

def main():
    """
    테스트용 메인 함수
    """
    print("=== 가격 조회 Tool 테스트 ===")
    
    # Tool 직접 호출 테스트
    print("\n1. BTCUSDT 가격 조회:")
    result1 = get_btcusdt_price_tool(use_testnet=True)
    print(result1)
    
    print("\n2. BTCUSDT 24시간 통계:")
    result2 = get_btcusdt_24hr_stats_tool(use_testnet=True)
    print(result2)
    
    print("\n=== Tool 리스트 확인 ===")
    tools = get_price_tools()
    for i, tool in enumerate(tools, 1):
        print(f"{i}. {tool.name}: {tool.description}")
    
    print("\n=== Tool 객체를 통한 호출 테스트 ===")
    for tool in tools:
        print(f"\n{tool.name} 호출:")
        if tool.name == "get_multiple_crypto_prices":
            result = tool.invoke(symbols="BTCUSDT,ETHUSDT", use_testnet=True)
        else:
            result = tool.invoke(use_testnet=True)
        print(result)


if __name__ == "__main__":
    main()
