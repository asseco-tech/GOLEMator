import hashlib
import logging
import os
import random
import time
from typing import Any, Dict, List

import pandas as pd
from faker import Faker
from golemator.utils.config import LOGGER_LEVEL
from golemator.utils.enums import DefaultFiles, DefaultFolders, OutputFormats
from golemator.utils.file_ops import load_json, save_json

logger = logging.getLogger(__name__)
logger.setLevel(LOGGER_LEVEL)


def stable_hash(value: Any) -> str:
    """
    Create a stable hash of a value

    Args:
        value: Any: Value to hash

    Returns:
        str: Hash of the value
    """
    return hashlib.sha256(str(value).encode()).hexdigest()


def read_templates(
    path_to_templates: str, use_templates: Dict[str, List[str]] = None
) -> Dict[str, Dict[str, str]]:
    """
    Read all templates from the path_to_templates directory

    Args:
        path_to_templates: str: Path to the templates directory

    Returns:
        Dict[str, Dict[str, str]]: Dictionary of templates

    """

    templates = {}

    if use_templates is None:
        use_templates = {}

    for document_type in os.listdir(path_to_templates):
        doc_type_path = os.path.join(path_to_templates, document_type)
        if not os.path.isdir(doc_type_path):
            continue
        if document_type.startswith("_"):
            continue

        templates[document_type] = {}

        for template in os.listdir(
            os.path.join(path_to_templates, document_type, DefaultFolders.TXT)
        ):

            doc_filter = use_templates.get(document_type)
            if doc_filter is not None and template not in doc_filter:
                continue

            with open(
                os.path.join(
                    path_to_templates,
                    document_type,
                    DefaultFolders.TXT,
                    template,
                ),
                "r",
                encoding="utf-8",
            ) as file:
                templates[document_type][template] = file.read()
    return templates


def read_entities(path_to_templates: str) -> Dict[str, Dict[str, str]]:
    """
    Read all entities from the path_to_templates directory

    Args:
        path_to_templates: str: Path to the templates directory

    Returns:
        Dict[str, Dict[str, str]]: Dictionary of entities

    """

    entities_dicts = dict()

    for document_type in os.listdir(path_to_templates):
        doc_type_path = os.path.join(path_to_templates, document_type)
        if not os.path.isdir(doc_type_path):
            continue
        if document_type.startswith("_"):
            continue

        path = os.path.join(
            path_to_templates, document_type, DefaultFiles.ENTITIES_JSON
        )
        if not os.path.exists(path):
            file = {}
            save_json(file, path)
            logger.info(
                f"Created an empty {DefaultFiles.ENTITIES_JSON} file for {document_type} in {path} as it did not exist."
            )
            entities_dicts[document_type] = file
        else:
            file = load_json(path)
            entities_dicts[document_type] = file

    return entities_dicts


def randomly_change_n_chars(text: str, fake: Faker, n_chars_change_max: int = 3) -> str:
    """
    Randomly changes n_chars characters in a string. Includes numbers.

    Args:
        text (str): The text to change.
        fake (Faker): A Faker instance.
        n_chars_change_max (int): The maximum number of characters to change.

    Returns:
        str: The string with n_chars characters changed.
    """

    try:
        text = str(text)
    except Exception:
        pass
    assert isinstance(text, str) and len(text) > 0, "text must be a non-empty string"

    assert (
        isinstance(n_chars_change_max, int) and n_chars_change_max > 0
    ), "n_chars must be a positive integer"

    n_chars_change = random.randint(1, n_chars_change_max)
    n_chars_change = min(n_chars_change, len(text))

    if n_chars_change < 0:
        raise ValueError(
            f"Number of characters to change ({n_chars_change}) must be non-negative."
        )

    if n_chars_change > len(text):
        raise ValueError(
            f"fNumber of characters to change ({n_chars_change}) exceeds the length of the text ({len(text)})."
        )

    def change_char(c):

        if c.isalpha():
            return fake.random_letter()
        elif c.isdigit():
            return fake.random_digit()
        else:
            return c

    positions_to_change = random.sample(range(len(text)), n_chars_change)
    new_text = "".join(
        [
            str(change_char(c)) if i in positions_to_change else c
            for i, c in enumerate(text)
        ]
    )

    return new_text


def replace_placeholders(text: str, replacements: dict, verbose: bool = False) -> str:
    """
    Replaces placeholders in the format {placeholder} in the given text with corresponding values from the replacements dictionary.

    Args:
        text (str): The text with placeholders.
        replacements (dict): A dictionary with placeholders as keys and their corresponding values as values.
        verbose (bool, optional): If True, prints the text before and after replacements. Defaults to False.

    Returns:
        str: The text with placeholders replaced with values
    """  # noqa: E501
    if verbose:
        print(f"Text before replacements: {text}")
        print(f"Replacements to apply: {replacements}")
    return text.format(**replacements)


def save_df_as(
    df: pd.DataFrame,
    file_path: str = DefaultFolders.SAVE_FOLDER,
    file_name: str = DefaultFiles.GENERATED_DATASET,
    file_format: str = OutputFormats.PARQUET,
):
    """
    Saves the data to a file. Either in JSON, CSV or Parquet format. Defaults to Parquet.

    Args:
        df (pd.DataFrame): The data to save.
        file_path (str, optional): Output directory. Relative paths are resolved
            against the current working directory at call time — prefer absolute
            paths for reproducibility. Defaults to ``"output"``.
        file_name (str, optional): The name of the file. Defaults to "fake_data".
        file_format (str, optional): The format of the file. Defaults to "parquet".
    """  # noqa: E501

    assert isinstance(df, pd.DataFrame), "df must be a pandas DataFrame"
    assert not df.empty, "df cannot be empty"

    assert isinstance(file_path, str), "file_path must be a string"
    assert isinstance(file_name, str), "file_name must be a string"

    supported_formats = [f.value for f in OutputFormats]

    assert isinstance(file_format, str), "format must be a string"
    assert (
        file_format in supported_formats
    ), f"format must be one of the following: {supported_formats}"

    os.makedirs(file_path, exist_ok=True)

    current_time = time.strftime(OutputFormats.TIMESTAMP_FORMAT.value)

    file_path_file_name = os.path.join(
        file_path, f"{file_name}_{current_time}.{file_format}"
    )

    for column in df.columns:
        if isinstance(df[column].iloc[0], dict):
            df[column] = df[column].astype(str)

    if file_format == OutputFormats.CSV.value:
        df.to_csv(file_path_file_name, index=False)
    elif file_format == OutputFormats.PARQUET.value:
        df.to_parquet(file_path_file_name, index=False, engine="pyarrow")
    logger.info(f"Dataset saved to {file_path_file_name}")
