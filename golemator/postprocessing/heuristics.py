import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Union

from golemator.postprocessing.heuristics_config import (
    ALLOWED_MONEY_FORMATS,
    COMMAS,
    COMMON_COMPANY_SUFFIX_MISTAKE_MAPPING,
    DATE_FORMAT_REGEX,
    DIGITS,
    EURO_PLN_SUFFICES,
    INVALID_HYPHENS,
    STANDARD_DATE_FORMAT,
    VALID_COMPANY_SUFFIXES,
)
from golemator.utils.enums import DocumentJsonKeys

logger = logging.getLogger(__name__)


class HeuristicPostprocessor:
    def __init__(self):
        self.heuristics_map = {
            "kwota": [self._process_money_amount],
            "data": [self._process_date],
            "nip": [self._process_nip],
            "nazwa": [
                self._remove_multiple_spaces,
                self._process_company_hyphens,
                self._process_company_suffix,
                self._process_spaces_between_lower_case_letters_company,
            ],
        }
        self.heuristic_functions_map = {
            "_process_money_amount": self._process_money_amount,
            "_process_date": self._process_date,
            "_process_nip": self._process_nip,
            "_remove_multiple_spaces": self._remove_multiple_spaces,
            "_process_company_hyphens": self._process_company_hyphens,
            "_process_company_suffix": self._process_company_suffix,
            "_process_spaces_between_lower_case_letters_company": self._process_spaces_between_lower_case_letters_company,
        }

    def _remove_multiple_spaces(self, text: str) -> str:
        """
        Remove multiple spaces from a string.

        Args:
            text (str): The text to be processed.

        Returns:
            str: The processed text.
        """

        if not isinstance(text, str):
            logger.error(f"Expected text to be of type str, got {type(text)}")
            return text

        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def _process_spaces_between_lower_case_letters_company(
        self, text: str
    ) -> str:
        """
        Remove spaces between lowercase letters in a string.

        Args:
            text (str): The text to be processed.

        Returns:
            str: The processed text.
        """

        if not isinstance(text, str):
            logger.error(f"Expected text to be of type str, got {type(text)}")
            return text

        if text.isupper():
            return text

        # Extract the suffix from the text if there is one

        suffix = None
        for company_suffix in VALID_COMPANY_SUFFIXES:
            if text.endswith(company_suffix):
                suffix = company_suffix
                break

        # Remove the suffix from the text
        text_no_suffix = text

        if suffix:
            text_no_suffix = text_no_suffix[: -len(suffix)].strip()

        # Remove spaces between lowercase letters
        text_no_suffix = re.sub(
            r"(?<=[a-ząćęłńóśżź])\s+(?=[a-ząćęłńóśżź])",
            "",
            text_no_suffix,
            flags=re.UNICODE,
        )

        # Add the suffix back to the text
        if suffix:
            text = f"{text_no_suffix} {suffix}"

        return text.strip()

    def _extract_allowed_chars(self, pattern: str) -> list:
        """
        Extract allowed characters from a regex pattern.
        """
        # Replace character classes with actual characters
        pattern = pattern.replace(r"\d", "0123456789")
        # Remove quantifiers like {2}, {4}, etc., and anchors
        pattern = re.sub(r"\{\d+(,\d*)?\}|\^|\$", "", pattern)
        # Collect unique characters
        allowed_chars = sorted(set(re.findall(r"[^\[\]]", pattern)))
        return allowed_chars

    def _process_date(self, text: Union[str, datetime]) -> datetime:
        """
        Heuristic to process date. Attempt to convert the date to a standard format.

        Args:
            text (Union[str, datetime]): The date to be processed.

        Returns:
            text (Union[str, datetime]): The processed date if successful, else the original date.
        """

        # Attempt to convert the date to a standard format. (dd-mm-yyyy)

        logger.debug(f"Starting processing date: {text}")

        for format_, regex_ in DATE_FORMAT_REGEX.items():
            allowed_chars = self._extract_allowed_chars(regex_)
            logger.debug(
                f"Allowed chars: {allowed_chars} for format: {format_}"
            )

            # Filter input to only include allowed characters
            sanitized_text = "".join(
                char for char in text if char in allowed_chars
            )
            logger.debug(
                f"Sanitized text: {sanitized_text} for format: {format_}"
            )
            try:
                processed_date = datetime.strptime(sanitized_text, format_)
                logger.debug(
                    f"Converted date: {processed_date} with format: {format_}"
                )
                # Convert to standard format
                return processed_date.strftime(STANDARD_DATE_FORMAT)
            except ValueError as e:
                logger.debug(
                    f"Failed to convert date: {sanitized_text} with format: {format_}"
                )
                logger.debug(e)

        # Return original text if no format matched
        return text

    def _convert_to_number(self, text: str) -> Union[float, int]:
        """
        Convert the text to float. If the float is an integer, convert it to an integer.
        If the conversion fails, return the original text.

        Args:
            text (str): The text to be converted to a number.

        Returns:
            Union[float, int]: The converted number if successful, else the original text.
        """

        try:
            logger.debug(f"Converting money amount '{text}' to float")
            text = float(text)

            # if possible, convert the float to an integer
            if text - int(text) == 0:
                logger.debug(f"Converting money amount '{text}' to integer")
                return str(int(text))

            return f"{text:.2f}"
        except ValueError as e:
            logger.error(
                f"Failed to convert money amount '{text}' to float: {e}"
            )
            return text

    def _process_money_amount(self, text: str) -> Union[float, int]:
        """
        Heuristic to process money amount. Attempt to convert the money amount to a standard format.

        The standard format is xx.xx, no thousand separators. For example, "1,000.50" or "1.000,50"
        should be converted to "1000.50".

        Args:
            text (str): The money amount to be processed.

        Returns:
            Union[float, int]: The processed money amount if successful, else return the original money amount.
        """
        chars = DIGITS.union(COMMAS)

        if not isinstance(text, str):
            logger.error(f"Expected text to be of type str, got {type(text)}")
            return text

        # keep only the allowed characters
        logger.debug(f"Keeping only the allowed characters: {chars}")
        text = "".join([char for char in text if char in chars]).strip()
        logger.debug(f"Removed invalid characters, resulting in: {text}")

        if text == "":
            logger.error("Expected text to be a non-empty string")
            return text

        # make sure the text contains only digits, commas, and dots
        for char in text:
            if char not in chars:
                logger.error(
                    f"Expected text to contain only digits, commas, and dots, got {char}' in '{text}'. Allowing characters: {chars}"
                )
                return text

        text = text.strip()
        separators = []
        for idx, char in enumerate(text):
            if char in COMMAS:
                separators.append((idx, char))

        if not separators:
            text = self._convert_to_number(text)
            return text

        last_idx, last_sep = separators[-1]

        number_after_last_sep = text[last_idx + 1 :]

        error_template = "Expected the number of thousand separators to be equal to the number of separators minus one, got {} and {}. Check the number: {}. Allowing formats: {}"

        decimal_separator = (
            last_sep if len(number_after_last_sep) <= 2 else None
        )
        thousand_separators = (
            [sep for idx, sep in separators if sep != decimal_separator]
            if decimal_separator
            else [sep for idx, sep in separators]
        )

        expected_count = (
            len(separators) - 1 if decimal_separator else len(separators)
        )
        if len(thousand_separators) != expected_count:
            logger.error(
                error_template
                % (
                    len(thousand_separators),
                    len(separators),
                    text,
                    ALLOWED_MONEY_FORMATS,
                )
            )
            return text

        logger.debug(f"Decimal separator: {decimal_separator}")
        logger.debug(f"Thousand separators: {thousand_separators}")

        # Remove thousand separators
        if thousand_separators:
            for sep in thousand_separators:
                text = text.replace(sep, "")

        # Replace the decimal separator
        if decimal_separator:
            text = text.replace(decimal_separator, ".")

        # Convert the text to a float
        text = self._convert_to_number(text)

        return text

    def _process_nip(self, text: str) -> str:
        """
        Heuristic to process NIP. Remove all non-digit characters from the NIP.

        Args:
            text (str): The NIP to be processed.

        Returns:
            str: The processed NIP.
        """

        chars = DIGITS

        if not isinstance(text, str):
            error = f"Expected text to be of type str, got {type(text)}"
            logger.error(error)
            return text

        # keep only the allowed characters
        # remove all non-digit characters
        text = "".join([char for char in text if char in chars])

        return text

    def _process_company_suffix(
        self, company_name: str, fix_common_mistakes=False
    ) -> str:
        """
        Corrects the suffix in a company name by adding a missing period if needed.

        Args:
            company_name (str): The company name to check and correct.
            fix_common_mistakes (bool): Whether to fix common mistakes in the company name. Defaults to False.

        Returns:
            str: The company name with a corrected suffix.
        """
        valid_suffixes = VALID_COMPANY_SUFFIXES
        for suffix in valid_suffixes:
            if company_name.lower().endswith(suffix.rstrip(".").lower()):
                if not company_name.endswith(suffix):
                    return company_name + "."
                return company_name

        if fix_common_mistakes:
            for (
                mistake,
                correction,
            ) in COMMON_COMPANY_SUFFIX_MISTAKE_MAPPING.items():
                if mistake.lower() in company_name.lower():
                    return company_name.replace(mistake, correction)

        return company_name

    def _process_company_hyphens(self, company_name: str) -> str:
        """
        Corrects the hyphens in a company name by replacing them with a standard hyphen.
        replaces "- " and " -" with "-".
        does not replace " - " with "-".

        Args:
            company_name (str): The company name to check and correct.

        Returns:
            str: The company name with corrected hyphens.
        """

        # find the invalid hyphens and 2 letters before and after the hyphen
        invalid_hyphens_wrapped = []
        for invalid_hyphen in INVALID_HYPHENS:
            invalid_hyphens_wrapped += [
                f"{company_name[i-2:i+3]}"
                for i in range(2, len(company_name) - 2)
                if invalid_hyphen in company_name[i - 2 : i + 3]
            ]

        # remove substrings that dont start with a letter and end with a letter
        invalid_hyphens_wrapped = [
            hyphen
            for hyphen in invalid_hyphens_wrapped
            if hyphen[0].isalpha() and hyphen[-1].isalpha()
        ]

        # remove substrings that have " - "
        invalid_hyphens_wrapped = [
            hyphen for hyphen in invalid_hyphens_wrapped if " - " not in hyphen
        ]

        corrected_invalid_hyphens = {}
        # replace the invalid hyphens in the list with the correct ones
        for invalid_hyphen_sample in invalid_hyphens_wrapped:
            for invalid_hyphen in INVALID_HYPHENS:
                if invalid_hyphen in invalid_hyphen_sample:
                    corrected_invalid_hyphens[invalid_hyphen_sample] = (
                        invalid_hyphen_sample.replace(invalid_hyphen, "-")
                    )

        for key, value in corrected_invalid_hyphens.items():
            company_name = company_name.replace(key, value)

        return company_name

    def _process_value_recursively(
        self, value: Any, heuristics: List[callable]
    ) -> Any:
        """
        Process a value recursively using the given heuristics.
        Handles nested dictionaries and lists by applying heuristics to leaf values.

        Args:
            value (Any): The value to be processed
            heuristics (List[callable]): List of heuristic functions to apply

        Returns:
            Any: The processed value
        """
        if isinstance(value, dict):
            return {
                k: self._process_value_recursively(v, heuristics)
                for k, v in value.items()
            }
        elif isinstance(value, list):
            return [
                self._process_value_recursively(item, heuristics)
                for item in value
            ]
        else:
            # Apply each heuristic function to the value
            processed_value = value

            for heuristic in heuristics:
                processed_value = heuristic(processed_value)
                logger.debug(
                    f"Applied {heuristic.__name__} to value, result: {processed_value}"
                )

            return processed_value

    def process_entity(self, entity: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the entity using the heuristics.
        Handles both simple values and complex nested structures (dictionaries and lists).

        Args:
            entity (Dict[str, Any]): The entity to be processed.

        Returns:
            entity (Dict[str, Any]): The processed entity.
        """
        entity_value = entity.get(DocumentJsonKeys.VALUE.value)
        entity_name = entity.get(DocumentJsonKeys.NAME.value)
        logger.debug(
            f"Start processing heuristically entity: {entity_name} with value: {entity_value}"
        )

        # Check if there's a prefix in the heuristics map that matches the entity name
        for key, heuristics in self.heuristics_map.items():
            if key in entity_name:
                # Process the entity value (handling nested structures if needed)
                entity_value = self._process_value_recursively(
                    entity_value, heuristics
                )

        logger.debug(
            f"Processed heuristically entity: {entity_name} with value: {entity_value}"
        )
        entity[DocumentJsonKeys.VALUE.value] = entity_value

        return entity
