from pathlib import Path
import json
import logging
import pandas as pd
from ai_engine.model.features import ModelFeatures
from ai_engine.model.model import TftDeepMomentumNetworkModel
from typing import Tuple, Any, Dict
from config.config import (
    DF_PATH,
    MODEL_PARAMS,
    ASSET_CLASS_MAPPING,
    MODEL_CHECKPOINT_PATH,
    HYPERPARAMETER_PATH,
    BATCH_SIZE,
    RAW_DF_PATH,
)

class Linker:
    @staticmethod
    def load_parameters():  # 0001
        params = MODEL_PARAMS.copy()
        hp = Linker._open_json(Path("ai_engine/model", HYPERPARAMETER_PATH))
        params.update(hp)
        return params

    @staticmethod
    def load_both_data(symbol):  # 0003 (DEPRECATED: CSV 파일 대신 Binance API 사용)
        """
        DEPRECATED: 이제 Binance Futures API로 실시간 데이터를 가져옵니다.
        이 함수는 하위 호환성을 위해 유지되지만 사용되지 않습니다.
        """
        # /app/data 디렉토리에서 심볼명을 파일명에 포함하여 로드
        df_path = Path("/app/data", f"{symbol}_{DF_PATH}")
        raw_df_path = Path("/app/data", f"{symbol}_{RAW_DF_PATH}")

        df = Linker._open_csv(df_path)
        raw_df = Linker._open_csv(raw_df_path)
        df.index = pd.to_datetime(df.index)
        raw_df.index = pd.to_datetime(raw_df.index)

        return df, raw_df

    @staticmethod
    def save_both_data(symbol, df, raw_df, header = False):  # 0007
        # /app/data 디렉토리에 심볼명을 파일명에 포함하여 저장
        df_path = Path("/app/data", f"{symbol}_{DF_PATH}")
        raw_df_path = Path("/app/data", f"{symbol}_{RAW_DF_PATH}")

        df.to_csv(df_path, header = header)
        raw_df.to_csv(raw_df_path, header = header)

    @staticmethod
    def _open_csv(path):  # 0004
        df = pd.read_csv(path, index_col=0)
        return df

    @staticmethod
    def _open_json(path):  # 0002
        with open(path, "r") as f:
            best_hp = json.load(f)
        return best_hp

    @staticmethod
    def load_model(params, features) -> Tuple[TftDeepMomentumNetworkModel, Any]:  # 0005
        dmn = TftDeepMomentumNetworkModel(
            project_name="basic",
            hp_directory=Path(HYPERPARAMETER_PATH),
            hp_minibatch_size=[BATCH_SIZE],
            **params,
            **features.input_params,
            **{
                "column_definition": features.get_column_definition(),
                "num_encoder_steps": 0,
                "stack_size": 1,
                "num_heads": 4,
            },
        )
        model = dmn.load_model(params)
        model.load_weights(str(Path("ai_engine/model", MODEL_CHECKPOINT_PATH)))

        return dmn, model

    @staticmethod
    def load_features(df, params) -> ModelFeatures:  # 0006
        features = ModelFeatures(
            train_df=df,
            test_df=df,
            total_time_steps=params["total_time_steps"],
            changepoint_lbws=None,
            train_valid_sliding=False,
            transform_real_inputs=False,
            train_valid_ratio=0.9,
            split_tickers_individually=True,
            lags=None,
            asset_class_dictionary=ASSET_CLASS_MAPPING,  # type: ignore
            static_ticker_type_feature=True,
        )

        return features
