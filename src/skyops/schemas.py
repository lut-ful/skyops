"""columns names and the pander schema for raw c-mapss rows"""

# against train_FD001, train_FD004 and test_FD002, and all three pass validation:
from pathlib import Path
import pandas as pd
import pandera.pandas as pa

RAW_COLS = (
    ["engine_id", "cycle"]
    + [f"op_setting_{i}" for i in range(1, 4)]
    + [f"sensor_{i}" for i in range(1, 22)]
)


RAW_SCHEMA = pa.DataFrameSchema(
    {
        "engine_id": pa.Column(int, pa.Check.ge(1)),
        "cycle": pa.Column(int, pa.Check.ge(1)),
        **{f"op_setting_{i}": pa.Column(float) for i in range(1, 4)},
        **{f"sensor_{i}": pa.Column(float) for i in range(1, 22)},
    },
    strict=True,
    ordered=True,
    coerce=True,
    unique=["engine_id", "cycle"],
)


def read_raw(path: Path) -> pd.DataFrame:
    """Read one whitespace-separated C-MAPSS file and validate it."""
    df = pd.read_csv(path, sep=r"\s+", header=None, names=RAW_COLS)
    return RAW_SCHEMA.validate(df)
