"""
Feature Calculator
15분 틱 데이터에서 기술적 지표와 피처를 계산하는 모듈
"""
import numpy as np
import pandas as pd
from typing import Dict, Any

from ..model.strategy import MACDStrategy


def calculate_features(raw_df: pd.DataFrame, symbol: str = "BTCUSDT", verbose: bool = False) -> pd.DataFrame:
    """
    raw_df의 마지막 row(최신 tick)에 대해서만 feature를 계산하여 반환합니다.
    
    Args:
        raw_df: 원시 가격 데이터 (Opn, Cls 컬럼 포함)
        
    Returns:
        계산된 피처들이 포함된 DataFrame
    """
    import logging
    
    HALFLIFE_WINSORISE = 252
    VOL_THRESHOLD = 5
    VOL_TARGET = 0.15  # 예시값: 연환산 목표 변동성 15%
    VOL_LOOKBACK = 20  # 예시값: vol 계산용 lookback

    if verbose:
        logging.info(f"[Feature] 입력 raw_df 길이: {len(raw_df)}")
    
    # 마지막 row만 추출
    last_idx = raw_df.index[-1]
    last_row = raw_df.iloc[[-1]].copy()

    # 윈저화 및 R1w 계산용 과거 구간 슬라이스 (최대 923개)
    window_df = raw_df.tail(923).copy()
    if verbose:
        logging.info(f"[Feature] window_df 길이: {len(window_df)} (필요: 923)")
    
    srs = window_df["Cls"].copy()
    if verbose:
        logging.info(f"[Feature] srs (Close prices) 길이: {len(srs)}")
    ewm = srs.ewm(halflife=HALFLIFE_WINSORISE)
    means = ewm.mean()
    stds = ewm.std()
    srs = np.minimum(srs, means + VOL_THRESHOLD * stds)
    srs = np.maximum(srs, means - VOL_THRESHOLD * stds)

    open_price = last_row["Opn"].iloc[0]
    current_price = last_row["Cls"].iloc[0]
    incomplete_return = current_price / open_price - 1.0

    mrt = srs.iloc[-1] / srs.iloc[-2] - 1.0
    mvo = (
        srs
        .pct_change()
        .ewm(span=VOL_LOOKBACK, min_periods=VOL_LOOKBACK)
        .std()
        .iloc[-1]
    )
    rtg = incomplete_return * VOL_TARGET / (mvo * np.sqrt(252))

    def norm_ret(n):
        required_idx = -(n+1)
        max_available = len(srs)
        if abs(required_idx) > max_available:
            if verbose:
                logging.warning(f"[Feature] norm_ret({n}) 실패: 필요한 인덱스 {required_idx}, 사용 가능한 데이터: {max_available}")
            return 0.0  # 데이터 부족 시 0 반환
        return (srs.iloc[-1] / srs.iloc[required_idx] - 1) / mvo / np.sqrt(n)

    if verbose:
        logging.info(f"[Feature] norm_ret 계산 시작, srs 길이: {len(srs)}")
    r15 = norm_ret(1)
    r60 = norm_ret(4)
    r4h = norm_ret(16)
    r1d = norm_ret(96)
    r1w = norm_ret(671)
    if verbose:
        logging.info(f"[Feature] norm_ret 계산 완료: r15={r15:.6f}, r60={r60:.6f}, r4h={r4h:.6f}, r1d={r1d:.6f}, r1w={r1w:.6f}")

    # MACD 스타일 트렌드 피처
    macd_4_16 = MACDStrategy.calc_signal(srs, 4, 16)
    macd_16_64 = MACDStrategy.calc_signal(srs, 16, 64)
    macd_32_128 = MACDStrategy.calc_signal(srs, 32, 128)

    # 시간 인코딩
    idx = pd.to_datetime(last_idx)
    minute = idx.minute
    hour = idx.hour
    day_of_week = idx.dayofweek
    month = idx.month
    sin_min = np.sin(2 * np.pi * minute / 60)
    cos_min = np.cos(2 * np.pi * minute / 60)
    sin_hour = np.sin(2 * np.pi * hour / 24)
    cos_hour = np.cos(2 * np.pi * hour / 24)

    features = last_row.copy()
    features["srs"] = srs.iloc[-1]
    features["MRt"] = mrt
    features["MVo"] = mvo
    features["RTg"] = rtg
    features["R15"] = r15
    features["R60"] = r60
    features["R4h"] = r4h
    features["R1d"] = r1d
    features["R1w"] = r1w
    features["macd_4_16"] = macd_4_16
    features["macd_16_64"] = macd_16_64
    features["macd_32_128"] = macd_32_128
    features["minute"] = minute
    features["hour"] = hour
    features["day_of_week"] = day_of_week
    features["month"] = month
    features["sin_min"] = sin_min
    features["cos_min"] = cos_min
    features["sin_hour"] = sin_hour
    features["cos_hour"] = cos_hour
    features["symbol"] = symbol
    features.index.name = 'Time'

    return features
