#!/usr/bin/env python3

import base64
import requests
import time
import hmac
import hashlib
import os
from binance import Client

# API 키 설정
API_KEY = "DiGZqDU3LVWe3oFkhZ6A5mYygdUmEar63bbjNtXPbBJWiepKGXPgsJ5gFyQDbkUM"
API_SECRET = "ZqU7aWxuDt9kxg3CFnXlMDEq1OFgcKMSny7cD37s3eXZquPrOcNPVc0vCS7D8Fnw"

def get_btc_price():
    """현재 BTC 가격을 조회합니다."""
    try:
        client = Client(api_key=API_KEY, api_secret=API_SECRET, testnet=True)
        ticker = client.get_symbol_ticker(symbol="BTCUSDT")
        return float(ticker['price'])
    except Exception as e:
        print(f"가격 조회 오류: {e}")
        return None

def create_signature(params, secret):
    """HMAC-SHA256 시그니처를 생성합니다."""
    query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
    return hmac.new(
        secret.encode('utf-8'), 
        query_string.encode('utf-8'), 
        hashlib.sha256
    ).hexdigest()

def buy_btc_with_usdt(quantity_btc=0.01):
    """USDT로 BTC를 구매합니다."""
    try:
        # 1. 현재 BTC 가격 조회
        btc_price = get_btc_price()
        if not btc_price:
            print("BTC 가격을 조회할 수 없습니다.")
            return None
        
        print(f"현재 BTC 가격: ${btc_price:,.2f}")
        
        # 2. 주문 파라미터 설정
        params = {
            'symbol': 'BTCUSDT',
            'side': 'BUY',  # 매수
            'type': 'MARKET',  # 시장가 주문 (즉시 체결)
            'quantity': f'{quantity_btc:.8f}',  # 0.01 BTC
        }
        
        # 3. 타임스탬프 추가
        timestamp = int(time.time() * 1000)
        params['timestamp'] = timestamp
        
        # 4. 시그니처 생성
        params['signature'] = create_signature(params, API_SECRET)
        
        # 5. 주문 실행
        headers = {
            'X-MBX-APIKEY': API_KEY,
        }
        
        response = requests.post(
            'https://testnet.binance.vision/api/v3/order',
            headers=headers,
            data=params,
        )
        
        result = response.json()
        
        if response.status_code == 200:
            print("✅ BTC 구매 성공!")
            print(f"주문 ID: {result.get('orderId')}")
            print(f"수량: {result.get('executedQty')} BTC")
            print(f"가격: ${result.get('cummulativeQuoteQty')} USDT")
            return result
        else:
            print(f"❌ 주문 실패: {result}")
            return None
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return None

def check_balance():
    """현재 잔액을 확인합니다."""
    try:
        client = Client(api_key=API_KEY, api_secret=API_SECRET, testnet=True)
        account = client.get_account()
        
        # USDT와 BTC 잔액만 표시
        for balance in account['balances']:
            if balance['asset'] in ['USDT', 'BTC']:
                free_balance = float(balance['free'])
                if free_balance > 0:
                    print(f"{balance['asset']}: {free_balance:.8f}")
    except Exception as e:
        print(f"잔액 조회 오류: {e}")

if __name__ == "__main__":
    print("=== BTC 구매 테스트 ===")
    
    # 구매 전 잔액 확인
    print("\n📊 구매 전 잔액:")
    check_balance()
    
    # BTC 구매 실행
    print(f"\n💰 0.01 BTC 구매 시도...")
    result = buy_btc_with_usdt(0.01)
    
    if result:
        # 구매 후 잔액 확인
        print("\n📊 구매 후 잔액:")
        check_balance()
    else:
        print("\n❌ 구매 실패")
