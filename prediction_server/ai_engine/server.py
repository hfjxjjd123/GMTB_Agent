from calendar import timegm
from multiprocessing import process
import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional, Tuple, Any
from functools import lru_cache
import uvicorn
from ai_engine.linker import Linker
from ai_engine.stat.feature_calculator import calculate_features
from ai_engine.stat.binance_client import initialize_with_binance_data
from ai_engine.model.strategy import (
    MACDStrategy,
    calc_returns,
    calc_daily_vol,
    calc_vol_scaled_returns,
)
from api.app import create_app
from config.config import API_HOST, API_PORT, API_WORKERS

class InferenceService:
    def __init__(self, symbol):
        self.total_time_steps = 252  # 모델 입력 시퀀스 길이
        self.min_history_for_r1w = 672  # R1w 계산에 필요한 최소 과거 데이터 (7일)
        # 252개 모두에서 R1w를 계산하려면: 252 + 672 = 924개 raw 데이터 필요
        self.max_ticks = self.total_time_steps + self.min_history_for_r1w  # 924
        self.symbol = symbol
        
        # Binance Futures API로 초기 데이터 가져오기
        logging.info(f"Binance Futures API로 {symbol} 15분 틱 데이터를 가져오는 중...")
        self.raw_df = initialize_with_binance_data(symbol, self.max_ticks)
        
        # 피처 계산
        self.df = self._calculate_all_features(self.raw_df)

        logging.info(f"피처 계산 완료: {len(self.df)}개 틱")
        
        # 데이터 저장 (캐시용)
        Linker.save_both_data(symbol, self.df, self.raw_df, True)
        logging.info(f"초기 15분 틱 데이터 저장 완료: {len(self.df)}개 틱")
        
        self.params = Linker.load_parameters()
        self.features = Linker.load_features(self.df, self.params)
        self.dmn, self.model = Linker.load_model(self.params, self.features)
    
    def _calculate_all_features(self, raw_df: pd.DataFrame) -> pd.DataFrame:
        """
        전체 raw_df에 대해 피처를 계산합니다.
        
        Args:
            raw_df: 원시 데이터
            
        Returns:
            피처가 계산된 DataFrame
        """
        features_list = []
        
        # 각 시점에 대해 피처 계산 (마지막 시점만 로그 출력)
        for i in range(len(raw_df)):
            # 해당 시점까지의 데이터로 피처 계산
            partial_df = raw_df.iloc[:i+1]
            if len(partial_df) >= 2:  # 최소 2개 데이터 필요
                # 마지막 시점만 상세 로그 출력
                is_last = (i == len(raw_df) - 1)
                features = calculate_features(partial_df, self.symbol, verbose=is_last)
                features_list.append(features)
        
        if features_list:
            # DataFrame들을 concatenate
            result_df = pd.concat(features_list, axis=0)
            # ModelFeatures는 Time 컬럼과 DatetimeIndex 둘 다 필요로 함
            # 인덱스는 DatetimeIndex로 유지하고, Time 컬럼은 timestamp로 추가
            result_df['Time'] = result_df.index.astype('int64') // 10**9  # Unix timestamp (seconds)
            
            # static 컬럼 추가 (모든 행에 대해 동일한 값)
            result_df['static_ticker'] = self.symbol
            result_df['static_ticker_type'] = 'COMB'  # Combined asset class
            
            return result_df
        else:
            return pd.DataFrame()
    
    def add_data_point(self, point: Dict[str, Any]):
        """새로운 데이터 포인트 추가"""
        time = pd.to_datetime(point['Time'])

        raw_row = pd.DataFrame([point], index=[time])
        processed_row = calculate_features(self.raw_df, self.symbol, verbose=False)

        if time in self.df.index:
            self.raw_df.loc[time] = raw_row.iloc[0]
            self.df.loc[time] = processed_row.iloc[0]
        else:
            self.raw_df = pd.concat([self.raw_df, raw_row])
            self.df = pd.concat([self.df, processed_row])
            if len(self.df) > self.max_ticks:
                self.raw_df = self.raw_df.tail(self.max_ticks)
                self.df = self.df.tail(self.max_ticks)
                Linker.save_both_data(self.symbol, self.df, self.raw_df, True)
    
    def predict_15m_tick(self, market_returns: float = None) -> Dict[str, Any]:
        """15분 틱 예측 (기존 모델 결과 형태로 반환)"""
        try:
            logging.info(f"예측 시작: {len(self.df)}개 데이터에서 {self.total_time_steps}개 사용")
            
            # 입력 데이터 준비
            inputs = self.df.tail(self.total_time_steps).copy()
            logging.info(f"입력 데이터 shape: {inputs.shape}")
            
            # categorical 컬럼은 문자열로 유지 (encoder가 처리)
            # static 컬럼은 이미 _calculate_all_features()에서 추가됨
            
            # 데이터 변환 (스케일링 적용)
            transformed_inputs = self.features.transform_inputs(inputs)
            logging.info(f"변환된 입력 데이터 shape: {transformed_inputs.shape}")
            
            # categorical 컬럼이 문자열로 남아있으면 수동으로 인코딩
            for col in transformed_inputs.columns:
                if transformed_inputs[col].dtype == 'object':
                    logging.info(f"categorical 컬럼 {col}을 숫자로 변환")
                    # 문자열을 간단한 정수로 인코딩 (모든 값이 동일하므로 0으로)
                    transformed_inputs[col] = 0
            
            # 모델 입력으로 사용할 컬럼만 선택 (ID, TIME, TARGET 제외)
            from ai_engine.model.features import InputTypes, extract_cols_from_data_type, DataTypes
            column_definitions = self.features.get_column_definition()
            
            # KNOWN_INPUT과 STATIC_INPUT만 선택
            input_cols = extract_cols_from_data_type(
                DataTypes.REAL_VALUED,
                column_definitions,
                {InputTypes.ID, InputTypes.TIME, InputTypes.TARGET}
            ) + extract_cols_from_data_type(
                DataTypes.CATEGORICAL,
                column_definitions,
                {InputTypes.ID, InputTypes.TIME, InputTypes.TARGET}
            )
            
            logging.info(f"모델 입력 컬럼 ({len(input_cols)}개): {input_cols}")
            model_inputs_df = transformed_inputs[input_cols]
            logging.info(f"모델 입력 데이터 shape: {model_inputs_df.shape}")
            
            # NumPy array로 변환하고 batch 차원 추가 (batch_size, time_steps, features)
            # object dtype을 float32로 명시적 변환 (TensorFlow 호환)
            model_input = np.expand_dims(model_inputs_df.values.astype(np.float32), axis=0)
            
            # NaN/Inf를 0으로 대체 (R1w 등 충분한 과거 데이터가 없는 경우)
            nan_count = np.isnan(model_input).sum()
            if nan_count > 0:
                logging.warning(f"입력 데이터에 NaN {nan_count}개 발견 (R1w 등), 0으로 대체")
                model_input = np.nan_to_num(model_input, nan=0.0, posinf=0.0, neginf=0.0)
            
            logging.info(f"모델 입력 shape: {model_input.shape}, dtype: {model_input.dtype}")
            
            # 입력 데이터 통계
            logging.info(f"모델 입력 통계: min={model_input.min():.6f}, max={model_input.max():.6f}, mean={model_input.mean():.6f}, std={model_input.std():.6f}")
            
            # 마지막 5개 timestep의 데이터 출력 (최근 데이터)
            logging.info(f"모델 입력 샘플 (마지막 5개 timestep):")
            for i in range(max(0, model_inputs_df.shape[0]-5), model_inputs_df.shape[0]):
                row_dict = {col: f"{model_inputs_df.iloc[i][col]:.4f}" if isinstance(model_inputs_df.iloc[i][col], (int, float, np.number)) else str(model_inputs_df.iloc[i][col]) 
                           for col in model_inputs_df.columns}
                logging.info(f"  timestep [{i}]: {row_dict}")
            
            # 모델 예측 실행
            prediction = self.model.predict(model_input)
            logging.info(f"원시 예측 결과 shape: {prediction.shape}")
            logging.info(f"원시 예측 결과 타입: {type(prediction)}")
            logging.info(f"원시 예측 결과 dtype: {prediction.dtype}")
            
            # 예측 결과에서 position 추출
            # prediction shape: (1, 252, 1) -> 마지막 시점의 예측값 사용
            position = float(prediction[0, -1, 0])  # 마지막 time step의 예측
            logging.info(f"예측된 포지션: {position}")
            
            # NaN 또는 Inf 체크
            if np.isnan(position) or np.isinf(position):
                logging.warning(f"예측 결과가 유효하지 않음: {position}, 0.0으로 대체")
                position = 0.0
            
            # 타임스탬프 생성 (마지막 입력 데이터 시간 기준)
            timestamp = inputs.index[-1].isoformat() if hasattr(inputs.index[-1], 'isoformat') else str(inputs.index[-1])
            
            # captured_returns 계산 (position × market_returns)
            captured_returns = None
            if market_returns is not None:
                captured_returns = position * market_returns
                logging.info(f"Captured returns: {position} × {market_returns} = {captured_returns}")
            
            result = {
                "identifier": self.symbol,
                "time": timestamp,
                "position": position,
                "timestamp": timestamp,
                "window_id": 0,
                "debug_info": {
                    "raw_prediction_shape": str(prediction.shape),
                    "position": position
                }
            }
            
            # market_returns가 제공된 경우 captured_returns 추가
            if market_returns is not None:
                result["returns"] = market_returns
                result["captured_returns"] = captured_returns
            
            return result
            
        except Exception as e:
            logging.error(f"예측 중 오류 발생: {e}")
            import traceback
            traceback.print_exc()
            raise


@lru_cache(maxsize=1)
def get_inference_service(symbol: str = "BTCUSDT") -> InferenceService:
    """InferenceService 싱글톤 인스턴스 반환"""
    return InferenceService(symbol)


def run_api_server(symbol: str = "BTCUSDT"):
    """
    FastAPI 서버 실행
    
    Args:
        symbol: 거래 심볼
    """
    # InferenceService 초기화
    logging.info(f"서버 시작 중... (심볼: {symbol}, Binance Futures 15분 틱 데이터 사용)")
    
    try:
        # InferenceService 인스턴스 미리 생성 (초기화 확인용)
        service = get_inference_service(symbol)
        logging.info(f"InferenceService 초기화 완료: {len(service.df)}개 데이터")
    except Exception as e:
        logging.error(f"InferenceService 초기화 실패: {e}")
        raise
    
    # FastAPI 서버 실행
    app = create_app()
    
    logging.info(f"FastAPI 서버 시작: {API_HOST}:{API_PORT}")
    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        workers=API_WORKERS
    )