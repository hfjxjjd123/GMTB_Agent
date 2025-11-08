#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'tools'))

from Quantifier import Quantifier

def test_quantifier():
    """Quantifier 클래스 테스트"""
    print("=== Quantifier 테스트 ===")
    
    try:
        # Quantifier 인스턴스 생성
        quantifier = Quantifier()
        
        # 잔액 조회 테스트
        print("\n📊 잔액 조회 테스트:")
        asset_balance, balance = quantifier._get_balance()
        
        print(f"\n결과:")
        print(f"asset_balance (BTC 가치): ${asset_balance:,.2f}")
        print(f"balance (USDT): ${balance:,.2f}")
        print(f"총 자산: ${asset_balance + balance:,.2f}")
        
        # 거래 시뮬레이션 테스트
        print(f"\n💰 거래 시뮬레이션 (confidence: 50%, type: 'buy'):")
        result = quantifier.run(confidence=50, type="buy")
        
        print(f"거래 타입: {result['type']}")
        print(f"자산 거래 금액: {result['asset_trading_amount']:.8f} BTC")
        print(f"잔액 거래 금액: ${result['balance_trading_amount']:,.2f} USDT")
        
        return True
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        return False

if __name__ == "__main__":
    success = test_quantifier()
    if success:
        print("\n✅ Quantifier 테스트 성공!")
    else:
        print("\n❌ Quantifier 테스트 실패!")
