from binance import Client
import pprint

API_KEY = "DiGZqDU3LVWe3oFkhZ6A5mYygdUmEar63bbjNtXPbBJWiepKGXPgsJ5gFyQDbkUM"
API_SECRET = "ZqU7aWxuDt9kxg3CFnXlMDEq1OFgcKMSny7cD37s3eXZquPrOcNPVc0vCS7D8Fnw"

client = Client(
    api_key=API_KEY,
    api_secret=API_SECRET,
    testnet=True  # Testnet 사용
)

symbol = "BTCUSDT"
limit = 5

# 예: 잔고 조회 (계좌 정보)
try:
    balance_info = client.get_account()  # 계좌 정보 조회
    
    # USDT와 BTC만 필터링
    filtered_balances = []
    for balance in balance_info['balances']:
        if balance['asset'] in ['USDT', 'BTC']:
            filtered_balances.append(balance)
    
    # 필터링된 잔액으로 업데이트
    balance_info['balances'] = filtered_balances
    
    print("Balance info (USDT, BTC only):")
    pprint.pprint(balance_info)
except Exception as e:
    print("Error retrieving balance:", e)