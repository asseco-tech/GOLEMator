"""
Postprocessor utilities for entity data generation.

This module provides postprocessor functions that handle dependent entities
and ensure data consistency (e.g., valid dates, PESEL digits from a valid PESEL).

For docx-based templates there are additional helpers:
- `create_date_splitter`: factory for date splitters using the day_{prefix}_N key convention
- `handle_choice_groups` / `create_choice_group_handler`: mutually-exclusive checkbox groups
- `wrke_custom_postprocessor`: example postprocessor for WRKE forms
"""

import logging
import random
from datetime import datetime, timedelta
from typing import Callable, Dict, List, Optional

from golemator.generator.entity_generator import CustomEntityGenerator

logger = logging.getLogger(__name__)


def split_date_into_digits(data: dict, date_prefix: str = "") -> dict:
    """
    Generate a valid random date and split it into individual digits.

    This postprocessor generates a random date between 1950-2026 and splits
    it into individual day, month, and year digits. This ensures the date
    is always valid (no invalid combinations like 32nd day or 13th month).

    Args:
        data (dict): The entity data dictionary to update
        date_prefix (str): Optional prefix for the digit keys (e.g., "date1_" for multiple dates)

    Returns:
        dict: Updated data dictionary with date digits

    Example:
        Generated date: 2007-11-14
        Resulting keys:
        - day_1: "1", day_2: "4"
        - month_1: "1", month_2: "1"
        - year_1: "2", year_2: "0", year_3: "0", year_4: "7"
    """
    # Generate a random valid date
    start_date = datetime(1950, 1, 1)
    end_date = datetime(2026, 12, 31)
    random_days = random.randint(0, (end_date - start_date).days)
    random_date = start_date + timedelta(days=random_days)

    # Format as DD, MM, YYYY
    day_str = f"{random_date.day:02d}"
    month_str = f"{random_date.month:02d}"
    year_str = f"{random_date.year:04d}"

    # Split into individual digits
    prefix = f"{date_prefix}_" if date_prefix else ""
    data[f"{prefix}day_1"] = day_str[0]
    data[f"{prefix}day_2"] = day_str[1]
    data[f"{prefix}month_1"] = month_str[0]
    data[f"{prefix}month_2"] = month_str[1]
    data[f"{prefix}year_1"] = year_str[0]
    data[f"{prefix}year_2"] = year_str[1]
    data[f"{prefix}year_3"] = year_str[2]
    data[f"{prefix}year_4"] = year_str[3]

    return data


def split_pesel_into_digits(data: dict, pesel_prefix: str = "pesel") -> dict:
    """
    Generate a valid PESEL number and split it into individual digits.

    This postprocessor generates a valid Polish PESEL number (11 digits with
    correct checksum) and splits it into individual digit fields. This ensures
    the PESEL is always valid.

    Args:
        data (dict): The entity data dictionary to update
        pesel_prefix (str): Prefix for the digit keys (default "pesel")

    Returns:
        dict: Updated data dictionary with PESEL digits

    Example:
        Generated PESEL: 87546416994
        Resulting keys:
        - pesel_1: "8", pesel_2: "7", pesel_3: "5", ..., pesel_11: "4"
    """
    # Generate a valid PESEL
    pesel = CustomEntityGenerator.generate_pesel()

    # Split into 11 individual digits
    for i in range(11):
        data[f"{pesel_prefix}_{i+1}"] = pesel[i]

    return data


def combined_date_pesel_postprocessor(data: dict) -> dict:
    """
    Combined postprocessor for both date and PESEL digit splitting.

    This is a convenience function that applies both date and PESEL
    postprocessors in one call. Use this when your document needs both.

    Args:
        data (dict): The entity data dictionary to update

    Returns:
        dict: Updated data dictionary with both date and PESEL digits
    """
    data = split_date_into_digits(data)
    data = split_pesel_into_digits(data)
    return data


# ---------------------------------------------------------------------------
# Docx-template helpers
# These use the key naming convention found in the docx-based templates:
#   day_{prefix}_1, month_{prefix}_1, year_{prefix}_1  (no prefix → day_1 etc.)
# ---------------------------------------------------------------------------


def create_date_splitter(key_prefix: str) -> Callable[[dict], dict]:
    """
    Factory that creates a date-splitter postprocessor for a given key prefix.

    The keys follow the ``day_{prefix}_N`` convention used in docx templates.
    When *key_prefix* is empty the keys are simply ``day_1``, ``month_1``, etc.

    Args:
        key_prefix: Prefix inserted between the part name and the digit index,
            e.g. ``"uro"`` → ``day_uro_1``, ``"podpis"`` → ``day_podpis_1``.

    Returns:
        A postprocessor function ``(data: dict) -> dict``.

    Example::

        ol10_postprocessors = [
            split_pesel_into_digits,
            create_date_splitter("uro"),     # day_uro_1, month_uro_1, year_uro_1-4
            create_date_splitter(""),        # day_1, month_1, year_1-4
            create_date_splitter("podpis"),  # day_podpis_1, month_podpis_1, ...
        ]
    """

    def _split(data: dict) -> dict:
        start_date = datetime(1950, 1, 1)
        end_date = datetime(2026, 12, 31)
        random_days = random.randint(0, (end_date - start_date).days)
        random_date = start_date + timedelta(days=random_days)

        day_str = f"{random_date.day:02d}"
        month_str = f"{random_date.month:02d}"
        year_str = f"{random_date.year:04d}"

        if key_prefix:
            day_key = f"day_{key_prefix}_"
            month_key = f"month_{key_prefix}_"
            year_key = f"year_{key_prefix}_"
        else:
            day_key = "day_"
            month_key = "month_"
            year_key = "year_"

        data[f"{day_key}1"] = day_str[0]
        data[f"{day_key}2"] = day_str[1]
        data[f"{month_key}1"] = month_str[0]
        data[f"{month_key}2"] = month_str[1]
        data[f"{year_key}1"] = year_str[0]
        data[f"{year_key}2"] = year_str[1]
        data[f"{year_key}3"] = year_str[2]
        data[f"{year_key}4"] = year_str[3]

        return data

    return _split


def handle_choice_groups(data: dict, group_config: Dict[str, List[str]]) -> dict:
    """
    Enforce mutually-exclusive checkbox groups.

    Any group whose name contains ``"choice_group"`` (case-insensitive) is treated as
    a choice group: exactly one element is set to ``"X"``, the rest to ``""``.
    All other groups are left untouched.

    Args:
        data: Entity data dictionary.
        group_config: Mapping of group name → list of entity keys belonging to
            that group, typically read from ``group_of_dependent_entities`` in
            the entities config JSON.

    Returns:
        Updated data dictionary.
    """
    for group_name, entity_keys in group_config.items():
        if "choice_group" in group_name.lower():
            selected = random.randint(0, len(entity_keys) - 1)
            for i, key in enumerate(entity_keys):
                data[key] = "X" if i == selected else ""
        else:
            logger.debug(
                f"handle_choice_groups: skipped group (no 'choice_group' in name): {group_name!r}"
            )
    return data


def create_choice_group_handler(entities_config: dict) -> Callable[[dict], dict]:
    """
    Factory that creates a choice-group handler bound to a specific entities config.

    Args:
        entities_config: Loaded entities config dict (the JSON loaded from
            e.g. ``ol10_entities.json``). Must contain a
            ``"group_of_dependent_entities"`` key to have any effect.

    Returns:
        A postprocessor function ``(data: dict) -> dict``.

    Example::

        with open("templates/docx_based/ol_10_entities_v2.json") as f:
            entities_inst = json.load(f)

        postprocessors = [
            split_pesel_into_digits,
            create_date_splitter(""),
            create_choice_group_handler(entities_inst),
        ]
    """

    def _handler(data: dict) -> dict:
        group_cfg = entities_config.get("group_of_dependent_entities")
        if group_cfg:
            handle_choice_groups(data, group_cfg)
        return data

    return _handler


def wrke_custom_postprocessor(data: dict) -> dict:
    """
    Sample postprocessor for WRKE forms.

    Randomly marks either ``X_kord_t`` or ``X_kord_n`` as ``"X"`` (one at a
    time) and clears unused location rows (gmina/powiat/wojewodztwo beyond the
    randomly chosen maximum number of rows).

    Args:
        data: Entity data dictionary.

    Returns:
        Updated data dictionary.
    """
    data["X_kord_t"] = "X" if random.random() > 0.5 else ""
    data["X_kord_n"] = "" if data["X_kord_t"] == "X" else "X"

    max_rows = random.randint(1, 8)
    for loc in ["gmina", "powiat", "wojewodztwo"]:
        for i in range(max_rows, 8):
            data[f"{loc}_{i}"] = ""

    return data
