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

def get_btc_balance():
    """현재 BTC 잔액을 조회합니다."""
    try:
        client = Client(api_key=API_KEY, api_secret=API_SECRET, testnet=True)
        account = client.get_account()
        
        for balance in account['balances']:
            if balance['asset'] == 'BTC':
                return float(balance['free'])
        return 0.0
    except Exception as e:
        print(f"잔액 조회 오류: {e}")
        return 0.0

def create_signature(params, secret):
    """HMAC-SHA256 시그니처를 생성합니다."""
    query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
    return hmac.new(
        secret.encode('utf-8'), 
        query_string.encode('utf-8'), 
        hashlib.sha256
    ).hexdigest()

def sell_all_btc():
    """보유한 모든 BTC를 USDT로 매도합니다."""
    try:
        # 1. 현재 BTC 잔액 조회
        btc_balance = get_btc_balance()
        if btc_balance <= 0:
            print("❌ 매도할 BTC가 없습니다.")
            return None
        
        print(f"현재 BTC 잔액: {btc_balance:.8f} BTC")
        
        # 2. 현재 BTC 가격 조회
        btc_price = get_btc_price()
        if not btc_price:
            print("❌ BTC 가격을 조회할 수 없습니다.")
            return None
        
        print(f"현재 BTC 가격: ${btc_price:,.2f}")
        estimated_usdt = btc_balance * btc_price
        print(f"예상 수익: ${estimated_usdt:,.2f} USDT")
        
        # 3. 주문 파라미터 설정
        params = {
            'symbol': 'BTCUSDT',
            'side': 'SELL',  # 매도
            'type': 'MARKET',  # 시장가 주문 (즉시 체결)
            'quantity': f'{btc_balance:.8f}',  # 보유한 모든 BTC
        }
        
        # 4. 타임스탬프 추가
        timestamp = int(time.time() * 1000)
        params['timestamp'] = timestamp
        
        # 5. 시그니처 생성
        params['signature'] = create_signature(params, API_SECRET)
        
        # 6. 주문 실행
        headers = {
            'X-MBX-APIKEY': API_KEY,
        }
        
        print(f"\n💰 {btc_balance:.8f} BTC 매도 시도...")
        response = requests.post(
            'https://testnet.binance.vision/api/v3/order',
            headers=headers,
            data=params,
        )
        
        result = response.json()
        
        if response.status_code == 200:
            print("✅ BTC 매도 성공!")
            print(f"주문 ID: {result.get('orderId')}")
            print(f"매도 수량: {result.get('executedQty')} BTC")
            print(f"수익: {result.get('cummulativeQuoteQty')} USDT")
            return result
        else:
            print(f"❌ 매도 실패: {result}")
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
    print("=== BTC 전량 매도 테스트 ===")
    
    # 매도 전 잔액 확인
    print("\n📊 매도 전 잔액:")
    check_balance()
    
    # BTC 전량 매도 실행
    result = sell_all_btc()
    
    if result:
        # 매도 후 잔액 확인
        print("\n📊 매도 후 잔액:")
        check_balance()
        
        # 수익률 계산
        try:
            client = Client(api_key=API_KEY, api_secret=API_SECRET, testnet=True)
            account = client.get_account()
            
            usdt_balance = 0
            for balance in account['balances']:
                if balance['asset'] == 'USDT':
                    usdt_balance = float(balance['free'])
                    break
            
            print(f"\n💰 총 USDT 잔액: {usdt_balance:,.2f}")
        except Exception as e:
            print(f"최종 잔액 조회 오류: {e}")
    else:
        print("\n❌ 매도 실패")

