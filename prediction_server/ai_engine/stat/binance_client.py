"""
Binance Futures API Client
15분 틱 데이터를 가져오는 모듈
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List
from datetime import datetime, timedelta
import requests
import time


class BinanceFuturesClient:
    """Binance Futures API 클라이언트"""
    
    def __init__(self):
        self.base_url = "https://fapi.binance.com/fapi/v1"
        
    def get_klines(self, symbol: str, interval: str, limit: int = 1000) -> List[List]:
        """
        Binance Futures API에서 kline 데이터를 가져옵니다.
        
        Args:
            symbol: 거래 심볼 (예: BTCUSDT)
            interval: 시간 간격 (예: 15m)
            limit: 가져올 데이터 개수
            
        Returns:
            kline 데이터 리스트
        """
        url = f"{self.base_url}/klines"
        params = {
            'symbol': symbol,
            'interval': interval,
            'limit': limit
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Binance Futures API 호출 실패: {e}")
    
    def klines_to_dataframe(self, klines: List[List]) -> pd.DataFrame:
        """
        Binance Futures kline 데이터를 DataFrame으로 변환합니다.
        
        Args:
            klines: Binance Futures API에서 받은 kline 데이터
            
        Returns:
            변환된 DataFrame
        """
        df = pd.DataFrame(klines, columns=[
            'open_time', 'Opn', 'High', 'Low', 'Cls', 'Volume',
            'close_time', 'quote_asset_volume', 'number_of_trades',
            'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
        ])
        
        # 필요한 컬럼만 선택하고 타입 변환
        df = df[['open_time', 'Opn', 'High', 'Low', 'Cls', 'Volume']].copy()
        
        # 타입 변환
        df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
        df['Opn'] = df['Opn'].astype(float)
        df['High'] = df['High'].astype(float)
        df['Low'] = df['Low'].astype(float)
        df['Cls'] = df['Cls'].astype(float)
        df['Volume'] = df['Volume'].astype(float)
        
        # 인덱스 설정
        df.set_index('open_time', inplace=True)
        df.index.name = 'Time'
        
        return df
    
    def get_initial_data(self, symbol: str, time_window: int = 672) -> pd.DataFrame:
        """
        초기화용 15분 틱 데이터를 가져옵니다.
        
        Args:
            symbol: 거래 심볼 (예: BTCUSDT)
            time_window: 필요한 시간 윈도우 개수 (기본 672 = 7일 * 96틱/일)
            
        Returns:
            초기 데이터 DataFrame (15분 간격)
        """
        # 15분 간격으로 데이터 가져오기
        # Binance Futures API는 최대 1500개까지 한 번에 가져올 수 있음
        limit = min(time_window, 1500)
        
        klines = self.get_klines(symbol, '15m', limit)
        df = self.klines_to_dataframe(klines)
        
        result_df = df.tail(time_window)
        
        # 필요한 개수만큼만 반환
        return result_df
    
    def get_current_tick_data(self, symbol: str) -> Dict[str, Any]:
        """
        현재 15분 틱 데이터를 가져옵니다.
        
        Args:
            symbol: 거래 심볼
            
        Returns:
            현재 틱 데이터 딕셔너리
        """
        # 24시간 통계 API 사용 (Futures)
        url = f"{self.base_url}/ticker/24hr"
        params = {'symbol': symbol}
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # 현재 시간으로 설정
            current_time = datetime.now()
            
            return {
                'Time': current_time.isoformat(),
                'Opn': float(data['openPrice']),
                'High': float(data['highPrice']),
                'Low': float(data['lowPrice']),
                'Cls': float(data['lastPrice']),
                'Volume': float(data['volume'])
            }
        except requests.exceptions.RequestException as e:
            raise Exception(f"현재 Futures 틱 데이터 가져오기 실패: {e}")


def initialize_with_binance_data(symbol: str, time_window: int = 672) -> pd.DataFrame:
    """
    Binance Futures API를 사용하여 초기 15분 틱 데이터를 가져옵니다.
    
    Args:
        symbol: 거래 심볼 (예: BTCUSDT)
        time_window: 필요한 시간 윈도우 개수 (기본 672 = 7일 * 96틱/일)
        
    Returns:
        초기화된 15분 틱 데이터 DataFrame
    """
    client = BinanceFuturesClient()
    return client.get_initial_data(symbol, time_window)
