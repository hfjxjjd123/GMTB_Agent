import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any

def build_shape_stats(raw_15m_df: pd.DataFrame,
                      lookback_days: int = 6) -> Dict[str, pd.Series]:
    """
    raw_15m_df: ['bar_start', 'cum_ratio']가 있는 DataFrame
      - bar_start: 각 15m 캔들의 시작 시각(UTC or 시장시간)
      - cum_ratio: 0~1 사이 누적 Volume 비율 (ex: 0.40이면 40%)
    반환값: {'median': Series, 'q25': Series, 'q75': Series}
    """
    # 동일 15m 슬롯끼리 정렬 (ex 09:30, 09:45 …)
    raw_15m_df = raw_15m_df.copy()
    raw_15m_df['slot'] = raw_15m_df['Time'].dt.time
    # 최근 lookback_days 필터링
    cutoff = pd.Timestamp.utcnow().normalize() - pd.Timedelta(days=lookback_days)
    raw_15m_df = raw_15m_df[raw_15m_df['Time'] >= cutoff]

    # 0%~100%까지 동일한 101개 포인트로 리샘플 후 분위수 집계
    grid = np.linspace(0, 1, 101)           # 0.00, 0.01, …, 1.00
    piv = raw_15m_df.pivot_table(index='cum_ratio',
                                 columns='slot',
                                 aggfunc='size',
                                 fill_value=0)
    piv = piv.reindex(grid, method='nearest').fillna(method='ffill')

    median = piv.median(axis=1)
    q25   = piv.quantile(0.25, axis=1)
    q75   = piv.quantile(0.75, axis=1)
    return {"ratio": pd.Series(grid),
            "median": median,
            "q25": q25,
            "q75": q75}

# ----------------------------------------------------------
# 1. 온라인 단계 ─ 최종 거래량 & 신뢰구간 추정
# ----------------------------------------------------------
def vol_estimate(partial_volume: float,
                 bar_open_time: pd.Timestamp,
                 current_time: pd.Timestamp,
                 shape_stats: Dict[str, pd.Series],
                 bar_minutes: int = 15) -> Tuple[float, float, float]:
    """
    partial_volume : 현재까지 누적된 거래량
    bar_open_time  : 해당 15m 캔들의 시작 시각
    current_time   : 실시간 시각(함수 호출 시점)
    shape_stats    : build_shape_stats() 결과(dict)
    bar_minutes    : 캔들 길이(기본 15분)
    반환           : (point_est, ci_lower, ci_upper)
    """
    # 1) 경과 비율(r) 계산
    elapsed_sec   = (current_time - bar_open_time).total_seconds()
    total_sec     = bar_minutes * 60
    r_now         = np.clip(elapsed_sec / total_sec, 1e-6, 0.999)

    # 2) shape 함수에서 r 위치의 분위수 읽기 (선형 보간)
    ratio_idx     = shape_stats["ratio"].values            # 0~1 grid
    r_med         = np.interp(r_now, ratio_idx, shape_stats["median"])
    r_q25         = np.interp(r_now, ratio_idx, shape_stats["q25"])
    r_q75         = np.interp(r_now, ratio_idx, shape_stats["q75"])

    # 3) 최종치 추정 + 50% CI (중앙값 기반)
    vol_est       = partial_volume / r_med
    ci_lower      = partial_volume / r_q75   # r_q75 > r_med → 추정값 ↓
    ci_upper      = partial_volume / r_q25

    return vol_est, ci_lower, ci_upper