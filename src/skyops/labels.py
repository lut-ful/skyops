"""remaining useful life labels for the c-mapss dataset"""

import pandas as pd
from pathlib import Path

# Cap RUL at 125 (piecewise-linear target).
# Early in life an engine's sensors barely change: in FD001, exhaust temp (sensor_4)
# drifts only ~2.5 °R across all rows with RUL > 125, then rises ~18 °R over the
# last 125 cycles. Rows at RUL 300 and RUL 180 look the same, so an uncapped target
# makes the model fit noise. Capping labels everything above 125 as "healthy" and
# focuses learning on the degradation phase, where maintenance decisions happen.
# 125 is a community convention (credited to Heimes, PHM08), not a NASA/aviation
# rule; ~120-130 is common. Apply to TRAIN labels only; test RUL stays uncapped.
# Tunable: try 115/125/135 and compare RMSE in MLflow
RUL_CAP = 125


def add_train_rul(df: pd.DataFrame) -> pd.DataFrame:
    """Add remaining useful life labels to the training dataframe."""
    last_cycles = df.groupby("engine_id")["cycle"].transform("max")
    rul = (last_cycles - df["cycle"]).clip(upper=RUL_CAP)
    return df.assign(rul=rul)


def read_test_rul(path: Path) -> pd.DataFrame:
    """Read the test RUL file and return a dataframe with engine_id and rul columns."""
    rul = pd.read_csv(path, header=None, names=["rul"])["rul"]
    rul.index = pd.RangeIndex(1, len(rul) + 1, name="engine_id")
    return rul
