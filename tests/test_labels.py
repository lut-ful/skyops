from pathlib import Path
import pandas as pd
import pytest

from skyops.labels import add_train_rul, read_test_rul , RUL_CAP

RAW = Path("data/raw/cmapss")


def make_engine(engine_id: int, n_cycles: int) -> pd.DataFrame:
    return pd.DataFrame({"engine_id": engine_id, "cycle": range(1, n_cycles + 1)})


def test_last_cycle_is_zero():
    df = add_train_rul(pd.concat([make_engine(1, 10), make_engine(2, 7)]))
    last_rows = df.groupby("engine_id").tail(1)
    assert (last_rows["rul"] == 0).all()


def test_rul_is_capped():
    df = add_train_rul(make_engine(1, 200))
    assert df["rul"].max() == RUL_CAP
    assert df.loc[df["cycle"] == 1, "rul"].item() == RUL_CAP


def test_rul_counts_down_by_one_below_cap():
    df = add_train_rul(make_engine(1, 200))
    below_cap = df[df["rul"] < RUL_CAP]["rul"]
    assert (below_cap.diff().dropna() == -1).all()


def test_engines_labelled_independently():
    df = add_train_rul(pd.concat([make_engine(1, 10), make_engine(2, 7)]))
    assert df.loc[df["engine_id"] == 2, "rul"].tolist() == [6, 5, 4, 3, 2, 1, 0]


def test_no_nans_with_non_default_index():
    # guards the groupby().max() vs transform("max") bug
    df = add_train_rul(make_engine(1, 5).set_index(pd.Index([100, 101, 102, 103, 104])))
    assert df["rul"].notna().all()


@pytest.mark.skipif(
    not (RAW / "RUL_FD001.txt").exists(), reason="C-MAPSS not downloaded"
)
def test_read_test_rul_fd001():
    rul = read_test_rul(RAW / "RUL_FD001.txt")
    assert len(rul) == 100
    assert rul.index[0] == 1
    assert rul.loc[1] == 112
