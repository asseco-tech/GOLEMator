import random
import string
from typing import List, Tuple


class RandomOcrErrorsGenerator:
    def __init__(self) -> None:
        self.random_input_map = {
            "nazwa_": [
                {
                    "function": self.input_random_chars,
                    "params": {
                        "chars": string.ascii_letters + string.digits,
                        "max_num_chars": 5,
                    },
                },
                {
                    "function": self.input_random_spaces,
                    "params": {"max_num_spaces": 5},
                },
            ],
            "nip_": [
                {
                    "function": self.input_random_chars,
                    "params": {
                        "chars": string.ascii_letters,
                        "max_num_chars": 5,
                    },
                },
                {
                    "function": self.input_random_spaces,
                    "params": {"max_num_spaces": 5},
                },
            ],
        }

    def input_random_spaces(self, text: str, max_num_spaces: int = 2):
        """
        Add random spaces to the text

        Args:
            text: str: Text to modify
            max_num_spaces: int: Maximum number of spaces to add

        Returns:
            str: Modified text
        """

        if isinstance(text, int):
            text = str(text)

        num_spaces = random.choices(
            range(1, max_num_spaces + 1),
            weights=[1 / (i + 1) for i in range(max_num_spaces)],
            k=1,
        )[0]

        modified_text = list(text)

        indices = random.choices(range(len(text)), k=num_spaces)
        for index in indices:
            modified_text.insert(index, " ")

        return "".join(modified_text)

    def input_random_chars(
        self, text: str, chars: List[str], max_num_chars: int = 2
    ):
        """
        Add random characters to the text

        Args:
            text: str: Text to modify
            chars: List[str]: List of characters to add
            max_num_chars: int: Maximum number of characters to add

        Returns:
            str: Modified text
        """
        if isinstance(text, int):
            text = str(text)

        num_chars = random.choices(
            range(1, max_num_chars + 1),
            weights=[1 / (i + 1) for i in range(max_num_chars)],
            k=1,
        )[0]

        modified_text = list(text)

        indices = random.choices(range(len(text)), k=num_chars)
        for index in indices:
            modified_text.insert(index, random.choice(chars))

        return "".join(modified_text)

    def process_entity(self, text: str, name: str):
        """
        Process entity based on the random_input_map

        Args:
            text: str: Text to modify
            name: str: Entity name

        Returns:
            str: Modified text
        """

        for key, value in self.random_input_map.items():
            if key in name:
                for item in value:
                    text = item["function"](text, **item["params"])
        return text
