import os

MODEL_PARAMS = {
    "architecture": "TFT",
    "total_time_steps": 252,
    "early_stopping_patience": 25,
    "multiprocessing_workers": 32,
    "num_epochs": 300,
    "early_stopping_patience": 25,
    "fill_blank_dates": False,
    "split_tickers_individually": True,
    "random_search_iterations": 50 ,
    "evaluate_diversified_val_sharpe": True,
    "train_valid_ratio": 0.90,
    "time_features": False,
    "force_output_sharpe_length": 0,
}

MAX_TICKS = 672

# 바이낸스 심볼 (실제 사용 시 더 많은 심볼 추가)
BINANCE_SYMBOLS = [
    "BTCUSDT",
    # "ETHUSDT", 
]

# 자산 클래스 매핑
ASSET_CLASS_MAPPING = dict(zip(BINANCE_SYMBOLS, ["COMB"] * len(BINANCE_SYMBOLS)))

# 기본 실험 설정
DEFAULT_EXPERIMENT = "experiment_binance_100assets_tft_cpnone_len63_notime_div_v2"

# 데이터 경로 설정 (15분 틱 데이터)
DATA_PATHS = {
    "binance_15m": "./data/binance_15m_cpd_nonelbw.csv",  # 15분 틱 데이터
    "binance": "./data/binance_cpd_nonelbw.csv",  # 기존 데이터 (호환성)
    "quandl": "./data/quandl_cpd_21lbw.csv",
}

# 모델 체크포인트 경로
MODEL_CHECKPOINT_PATH = "checkpoint.weights.h5"
HYPERPARAMETER_PATH = "hyperparameters.json"
DF_PATH = "data.csv"
RAW_DF_PATH = "raw_data.csv"

VOL_LOOKBACK = 60
VOL_TARGET = 0.15

# 로그 설정
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# API 설정 (선택사항)
API_HOST = "0.0.0.0"
API_PORT = 8000
API_WORKERS = 1  # AI 모델 로드 시 단일 워커 사용 (메모리 효율성)

# 캐시 설정
CACHE_TTL = 3600  # 1시간
MAX_CACHE_SIZE = 1000

# 성능 설정
BATCH_SIZE = 64
MAX_CONCURRENT_REQUESTS = 10

# 실시간 예측 서버 설정
REALTIME_SERVER_PORT = 8001
REALTIME_QUEUE_SIZE = 252
REALTIME_CACHE_TTL = 60  # 60초

# 환경 변수
ENVIRONMENT = os.getenv("ENVIRONMENT", "production")
DEBUG = os.getenv("DEBUG", "false").lower() == "true" 