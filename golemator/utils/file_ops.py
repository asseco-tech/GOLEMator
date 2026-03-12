import json
import logging
import os
import pickle
import uuid
from itertools import islice
from typing import Any, Dict, Iterable

import numpy as np
import pandas as pd
import yaml
from golemator.utils.config import LOGGER_LEVEL

logger = logging.getLogger(__name__)
logger.setLevel(LOGGER_LEVEL)


def save_txt(data: str, file_path: str) -> None:
    logger.debug(f"Saving data to {file_path}")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(data)
    logger.debug(f"Data saved successfully to {file_path}")


def read_file_to_df(
    filepath: str, usecols: list = None, delimiter: str = ",", nrows: int = None
) -> pd.DataFrame:
    logger.debug(f"read_file: {filepath = }")

    ALLOWED_EXTENSIONS = {
        ".csv": lambda x: pd.read_csv(
            x, usecols=usecols, delimiter=delimiter, nrows=nrows
        ),
        ".json": lambda x: pd.read_json(x, nrows=nrows),
        ".parquet": lambda x: pd.read_parquet(x, columns=usecols),
        ".pickle": lambda x: pd.read_pickle(x),
        ".xlsx": lambda x: pd.read_excel(x, usecols=usecols, nrows=nrows),
        ".xls": lambda x: pd.read_excel(x, usecols=usecols, nrows=nrows),
        ".table": lambda x: pd.read_table(
            x, usecols=usecols, delimiter=delimiter, nrows=nrows
        ),
        ".txt": lambda x: pd.read_csv(
            x, usecols=usecols, delimiter=delimiter, nrows=nrows
        ),
    }

    if not os.path.exists(filepath):
        logger.error(f"File not found: {filepath}")
        raise FileNotFoundError(f"File not found: {filepath}")

    _, ext = os.path.splitext(filepath)

    if ext not in ALLOWED_EXTENSIONS:
        logger.error(f"Unsupported file format: {ext}")
        raise ValueError(f"Unsupported file format: {ext}")

    df = ALLOWED_EXTENSIONS[ext](filepath)
    logger.debug(f"Data loaded successfully with shape: {df.shape}")

    return df


def save_df_to_file(
    df: pd.DataFrame, filepath: str, delimiter: str = ",", index: bool = False
):
    logger.debug(f"save_df_to_file: {filepath = }")

    ALLOWED_EXTENSIONS = {
        ".csv": lambda x: df.to_csv(x, sep=delimiter, index=index),
        ".json": lambda x: df.to_json(x, orient="records", lines=True),
        ".parquet": lambda x: df.to_parquet(x, index=index),
        ".pickle": lambda x: df.to_pickle(x),
        ".xlsx": lambda x: df.to_excel(x, index=index),
        ".xls": lambda x: df.to_excel(x, index=index),
        ".table": lambda x: df.to_csv(x, sep=delimiter, index=index),
        ".txt": lambda x: df.to_csv(x, sep=delimiter, index=index),
    }

    _, ext = os.path.splitext(filepath)

    if ext not in ALLOWED_EXTENSIONS:
        logger.error(f"Unsupported file format: {ext}")
        raise ValueError(f"Unsupported file format: {ext}")

    ALLOWED_EXTENSIONS[ext](filepath)
    logger.debug(f"Data saved successfully to {filepath}")


def load_json(file_path: str) -> dict:
    logger.debug(f"Loading JSON file: {file_path}")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"JSON file not found: {file_path!r}") from None
    logger.debug(f"JSON file loaded successfully.")
    return data


def save_json(data: dict, file_path: str) -> None:
    logger.debug(f"Saving JSON file: {file_path}")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    logger.debug(f"JSON file saved successfully.")


def load_pickle(file_path: str) -> any:
    logger.debug(f"load_pickle: {file_path = }")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Pickle file not found: {file_path!r}")
    with open(file_path, "rb") as f:
        loaded_data = pickle.load(f)
    return loaded_data


def save_pickle(data: any, file_path: str) -> None:
    logger.debug(f"save_pickle: {file_path = }")
    with open(file_path, "wb") as f:
        pickle.dump(data, f)
    logger.debug(f"Data saved successfully to {file_path}")


def save_numpy(data: any, file_path: str) -> None:
    logger.debug(f"save_numpy: {file_path = }")
    with open(file_path, "wb") as f:
        np.save(f, data)
    logger.debug(f"Data saved successfully to {file_path}")


def load_yaml(file_path: str) -> dict:
    logger.debug(f"load_yaml: {file_path = }")
    try:
        with open(file_path, "r") as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Config file not found: {file_path!r}") from None
    logger.debug(f"YAML file loaded successfully.")
    return data


def save_yaml(data: dict, file_path: str) -> None:
    logger.debug(f"save_yaml: {file_path = }")
    with open(file_path, "w") as f:
        yaml.dump(data, f)
    logger.debug(f"YAML file saved successfully.")


def save_csv(df: pd.DataFrame, file_path: str) -> None:
    logger.debug(f"Saving data to {file_path}")
    df.to_csv(file_path, index=False)
    logger.debug(f"Data saved successfully to {file_path}")


def save_metadata(metadata: Dict[str, Any], metadata_dir: str) -> None:
    uuid_val = metadata.get("uuid")
    if not uuid_val:
        logger.error("UID not found in metadata. Cannot save metadata.")
        return

    version = metadata.get("version", 1)
    base_filename = f"{uuid_val}.json"
    metadata_file = os.path.join(metadata_dir, base_filename)

    while os.path.exists(metadata_file):
        files = [
            f for f in os.listdir(metadata_dir) if f.startswith(f"{uuid_val}__V")
        ]
        if files:
            last_version = max(
                int(f.split("__V")[-1].split(".json")[0]) for f in files
            )
            version = last_version + 1
        metadata["version"] = version
        metadata_file = os.path.join(metadata_dir, f"{uuid_val}__V{version}.json")

    logger.debug(f"Saving metadata to {metadata_file}")
    with open(metadata_file, "w") as f:
        json.dump(metadata, f, indent=4)
    logger.debug("Metadata saved successfully.")


def get_next_uuid(metadata_dir: str) -> str:
    try:
        existing_files = [
            f for f in os.listdir(metadata_dir) if f.endswith(".json")
        ]
        existing_uuids = [f.split("__")[0] for f in existing_files]
        new_uuid = str(uuid.uuid4())
        while new_uuid in existing_uuids:
            new_uuid = str(uuid.uuid4())
        return new_uuid
    except FileNotFoundError:
        return str(uuid.uuid4())


def batch_text_data(iterable: Iterable, n: int) -> Iterable:
    if n < 1:
        raise ValueError("n must be at least one")
    it = iter(iterable)
    while batch := tuple(islice(it, n)):
        yield batch


def decode_stream(stream, stop_tokens: str = ["<eos>", "<end_of_turn>"]):
    for s in stream:
        try:
            s = s.decode("utf-8")
        except UnicodeDecodeError:
            yield " "
        else:
            if s.strip() in stop_tokens:
                break
            else:
                yield s
