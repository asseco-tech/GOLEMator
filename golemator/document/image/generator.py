import os
import random
import string
from typing import Any, Callable, Dict, List, Tuple

from golemator.utils.config import LOGGER_LEVEL
from golemator.utils.enums import (
    AllowedDrawTypes,
    CoordinatesMode,
    DictKeys,
    DocumentGeneratorDefaults,
    TickSymbols,
)
from golemator.utils.fonts import DEFAULT_FONT
from golemator.utils.log_formatter import init_logger
from golemator.document.image.drawer import Drawer
from PIL import Image

logger = init_logger(logger_level=LOGGER_LEVEL)


class SafeFormatter(string.Formatter):
    def get_value(self, key, args, kwargs):
        # Return the value from kwargs if the key exists, otherwise return an empty string
        return str(kwargs.get(key, ""))


class DocumentGenerator:
    """
    Class for generating documents from images and input data.
    Please note that the pages are 0-indexed (important for the page_number field in the JSON).
    """

    def __init__(self):
        """Constructor of the class"""
        self.formatter = SafeFormatter()
        self.drawer = Drawer()
        self._type_handlers: Dict[str, Callable] = {
            AllowedDrawTypes.EMPTY.value: self._handle_type_empty,
            AllowedDrawTypes.TEXT.value: self._handle_type_text_or_rectangle,
            AllowedDrawTypes.RECTANGLES.value: self._handle_type_text_or_rectangle,
            AllowedDrawTypes.COMPLEX.value: self._handle_type_complex_wrapper,
            AllowedDrawTypes.LIST.value: self._handle_type_list,
            AllowedDrawTypes.CHOICE.value: self._handle_type_choice,
        }

    def _handle_type_complex(
        self,
        added_contents: List[Image.Image],
        information: Dict[Any, Any],
        entity_metadata: Dict[Any, Any],
        font_path: str = DEFAULT_FONT,
        draw_rectangles: bool = True,
    ) -> List[Image.Image]:
        """
        Handle type complex

        Args:
            added_contents (List[Image.Image]): List of images with content added to pages
            information (Dict[Any, Any]): Information about the entity
            entity_metadata (Dict[Any, Any]): Metadata of the entity
            font_path (str, optional): Path to the font file. Defaults to "arial.ttf".
            draw_rectangles (bool, optional): Draw rectangles. Defaults to True.

        Returns:
            List[Image.Image]: List of images with content added to pages
        """

        logger.debug(
            f"Enter _handle_type_complex with parameters: {information, entity_metadata, font_path, draw_rectangles}"
        )
        subinfo = information.get(DictKeys.SUBFIELDS)
        text = entity_metadata.get(information.get(DictKeys.NAME))
        logger.debug(f"Text: {text}")
        logger.debug(f"Subinfo: {subinfo}")
        for information in subinfo:
            page_number = information.get(DictKeys.PAGE_NUMBER)
            image = added_contents[page_number]

            logger.debug(f"Subfield: {information}, text: {text}")
            x1, y1, x2, y2 = information.get(DictKeys.COORDINATES)
            char_range = information.get(DictKeys.CHAR_RANGE)
            subtext = text[char_range[0] : char_range[1] + 1]

            logger.debug(f"Cooordinates: {x1, y1, x2, y2}")
            logger.debug(f"Text: {text}")
            logger.debug(f"Char range: {char_range}")
            logger.debug(f"Subtext: {subtext}")

            added_contents[page_number] = self.drawer.put_type_text_type_rectangle(
                image,
                information,
                subtext,
                font_path=font_path,
                draw_rectangles=draw_rectangles,
            )

        return added_contents

    def _handle_type_empty(
        self,
        added_contents: List[Image.Image],
        used_entity_dict: Dict[str, Any],
        information: Dict[Any, Any],
        entity_metadata: Dict[Any, Any],
        font_path: str,
        draw_rectangles: bool,
    ) -> Tuple[List[Image.Image], Dict[str, Any]]:
        """Handle empty type — no drawing needed."""
        logger.debug("Empty type, skipping")
        return added_contents, used_entity_dict

    def _handle_type_text_or_rectangle(
        self,
        added_contents: List[Image.Image],
        used_entity_dict: Dict[str, Any],
        information: Dict[Any, Any],
        entity_metadata: Dict[Any, Any],
        font_path: str,
        draw_rectangles: bool,
    ) -> Tuple[List[Image.Image], Dict[str, Any]]:
        """Handle text and rectangle types."""
        name = information.get(DictKeys.NAME)
        page_number = information.get(DictKeys.PAGE_NUMBER)
        text = entity_metadata.get(name)

        used_entity_dict[name] = text

        draw_text = text
        draw_type = information.get(DictKeys.TYPE)
        if draw_type == AllowedDrawTypes.RECTANGLES.value:
            n_rectangles = information.get(DictKeys.N_RECTANGLES)
            if n_rectangles and text and len(text) != n_rectangles:
                used_entity_dict[f"{name}__before_adjustment"] = text
                draw_text = text.replace(" ", "")
                if len(draw_text) > n_rectangles:
                    draw_text = draw_text[:n_rectangles]
                elif len(draw_text) < n_rectangles:
                    draw_text = draw_text.ljust(n_rectangles)
                used_entity_dict[f"{name}__after_adjustment"] = draw_text
                logger.warning(
                    f"OCR-modified text for '{name}' has {len(text)} chars but "
                    f"field expects {n_rectangles} rectangles — adjusted for "
                    f"drawing ('{text}' -> '{draw_text}')"
                )

        logger.debug(f"Page number: {page_number}, text: {text}")
        image = added_contents[page_number]
        added_contents[page_number] = self.drawer.put_type_text_type_rectangle(
            image,
            information,
            draw_text,
            font_path=font_path,
            draw_rectangles=draw_rectangles,
        )
        return added_contents, used_entity_dict

    def _handle_type_complex_wrapper(
        self,
        added_contents: List[Image.Image],
        used_entity_dict: Dict[str, Any],
        information: Dict[Any, Any],
        entity_metadata: Dict[Any, Any],
        font_path: str,
        draw_rectangles: bool,
    ) -> Tuple[List[Image.Image], Dict[str, Any]]:
        """Handle complex type — delegates subfield drawing to _handle_type_complex."""
        name = information.get(DictKeys.NAME)
        text = entity_metadata.get(name)
        used_entity_dict[name] = text

        added_contents = self._handle_type_complex(
            added_contents,
            information,
            entity_metadata,
            font_path=font_path,
            draw_rectangles=draw_rectangles,
        )
        return added_contents, used_entity_dict

    def _handle_type_list(
        self,
        added_contents: List[Image.Image],
        used_entity_dict: Dict[str, Any],
        information: Dict[Any, Any],
        entity_metadata: Dict[Any, Any],
        font_path: str,
        draw_rectangles: bool,
    ) -> Tuple[List[Image.Image], Dict[str, Any]]:
        """Handle list type — iterates over subfields."""
        logger.debug("List type")
        subfields = information.get(DictKeys.SUBFIELDS)
        for subfield_information in subfields:
            logger.debug(f"Subfield: {subfield_information}")
            added_contents, new_used_entities = self._dispatch_draw_type(
                added_contents,
                used_entity_dict,
                subfield_information,
                entity_metadata,
                font_path=font_path,
                draw_rectangles=draw_rectangles,
            )
            used_entity_dict.update(new_used_entities)
        return added_contents, used_entity_dict

    def _handle_type_choice(
        self,
        added_contents: List[Image.Image],
        used_entity_dict: Dict[str, Any],
        information: Dict[Any, Any],
        entity_metadata: Dict[Any, Any],
        font_path: str,
        draw_rectangles: bool,
    ) -> Tuple[List[Image.Image], Dict[str, Any]]:
        """Handle choice type — picks a random option."""
        logger.debug("Choice type")
        options = information.get(DictKeys.OPTIONS)
        picked_option_information = random.choice(options)
        logger.debug(f"Picked option: {picked_option_information}")

        added_contents, new_used_entities = self._dispatch_draw_type(
            added_contents,
            used_entity_dict,
            picked_option_information,
            entity_metadata,
            font_path=font_path,
            draw_rectangles=draw_rectangles,
        )
        used_entity_dict.update(new_used_entities)
        return added_contents, used_entity_dict

    def _dispatch_draw_type(
        self,
        added_contents: List[Image.Image],
        used_entity_dict: Dict[str, Any],
        information: Dict[Any, Any],
        entity_metadata: Dict[Any, Any],
        font_path: str = DEFAULT_FONT,
        draw_rectangles: bool = True,
    ) -> Tuple[List[Image.Image], Dict[str, Any]]:
        """
        Dispatch to the appropriate handler based on the draw type.

        Args:
            added_contents (List[Image.Image]): List of images with content added to pages
            used_entity_dict (Dict[str, Any]): Used entity dictionary
            information (Dict[Any, Any]): Information about the entity
            entity_metadata (Dict[Any, Any]): Metadata of the entity
            font_path (str, optional): Path to the font file. Defaults to "arial.ttf".
            draw_rectangles (bool, optional): Draw rectangles. Defaults to True.

        Returns:
            Tuple[List[Image.Image], Dict[str, Any]]: Updated contents and entity dict
        """
        draw_type = information.get(DictKeys.TYPE)
        handler = self._type_handlers.get(draw_type)

        if handler is None:
            logger.debug("Type not recognized")
            logger.debug(
                f"Allowed types: {AllowedDrawTypes.TEXT.value, AllowedDrawTypes.RECTANGLES.value, AllowedDrawTypes.COMPLEX.value, AllowedDrawTypes.LIST.value}"
            )
            return added_contents, used_entity_dict

        logger.debug(
            f"Enter _dispatch_draw_type with parameters: {information, entity_metadata, font_path, draw_rectangles}"
        )
        added_contents, used_entity_dict = handler(
            added_contents,
            used_entity_dict,
            information,
            entity_metadata,
            font_path,
            draw_rectangles,
        )
        logger.debug("-" * 100)
        return added_contents, used_entity_dict

    def generate_document(
        self,
        coordinate_info: Dict[Any, Any],
        entity_metadata: Dict[Any, Any],
        coordinates_mode=CoordinatesMode.ABSOLUTE,
        font_path=DEFAULT_FONT,
        draw_rectangles=True,
        template_to_fill=None,
        return_used_entity_dict=True,
    ) -> List[Image.Image]:
        """
        Generate document from image and input data.

        Args:
            coordinate_info (Dict[Any, Any]): Coordinates of the data
            entity_metadata (Dict[Any, Any]): Metadata of the entity
            coordinates_mode (str, optional): Mode of coordinates ("percent" or "absolute"). Defaults to "absolute". NOTE: "percent" mode is not implemented yet.
            font_path (str, optional): Path to the font file. Defaults to "arial.ttf"
            draw_rectangles (bool, optional): Draw rectangles. Defaults to True.
            template_to_fill ([type], optional): Template to fill. Defaults to None.
            return_used_entity_dict (bool, optional): Return used entity dictionary. Defaults to True.

        Returns:
            Tuple[List[Image.Image], Dict[str, Any]]: List of images with content added to pages, used entity dictionary
        """

        # assert that if return_filled_template is True, return_used_entity_dict is True

        ## TODO implement conversion of percent to absolute coordinates
        if coordinates_mode == CoordinatesMode.PERCENT:
            raise NotImplementedError(
                "Conversion of percent to absolute coordinates is not implemented yet."
            )

        number_of_pages = coordinate_info.get(DictKeys.N_PAGES)
        logger.debug(f"Number of pages: {number_of_pages}")

        page_path_folder = coordinate_info.get(DictKeys.PAGE_PATH_FOLDER)

        page_path_list = coordinate_info.get(DictKeys.PAGE_PATH_LIST)
        page_path_list = [
            os.path.join(page_path_folder, page) for page in page_path_list
        ]

        entities_list = coordinate_info.get(DictKeys.ENTITIES_LIST)

        used_entity_dict = {}

        image_list = []
        original_pages = [
            Image.open(page_path).convert(DocumentGeneratorDefaults.IMAGE_MODE)
            for page_path in page_path_list
        ]
        added_contents = [
            Image.new(
                DocumentGeneratorDefaults.IMAGE_MODE,
                page.size,
                (255, 255, 255, 0),
            )
            for page in original_pages
        ]

        for information in entities_list:
            draw_type = information.get(DictKeys.TYPE)
            logger.debug(f"Draw type: {draw_type}")
            added_contents, new_used_entities = self._dispatch_draw_type(
                added_contents,
                used_entity_dict,
                information,
                entity_metadata,
                font_path=font_path,
                draw_rectangles=draw_rectangles,
            )
            used_entity_dict.update(new_used_entities)

        for original_page, added_content in zip(original_pages, added_contents):
            # add added_content to original_page (on top of it)
            original_page.paste(added_content, (0, 0), added_content)
            image_list.append(original_page)

        # fill the {} fields in the template

        logger.debug("-" * 100)
        logger.debug(f"Template to fill: {template_to_fill}")
        logger.debug("-" * 100)
        logger.debug(f"Used entity dictionary: {used_entity_dict}")
        logger.debug("-" * 100)

        return_dict = {
            DictKeys.IMAGE_LIST: image_list,
        }

        if template_to_fill:
            logger.debug("Filling the template")
            logger.debug(f"Template to fill: {template_to_fill}")
            logger.debug(f"Used entity dictionary: {used_entity_dict}")
            filled_template = self.formatter.format(
                template_to_fill, **used_entity_dict
            ).rstrip(TickSymbols.TICK_X)

            return_dict.update({DictKeys.FILLED_TEMPLATE: filled_template})

        # Remove tick from the dictionary after template filling but before returning
        if "tick" in used_entity_dict:
            used_entity_dict.pop("tick")

        for key in entity_metadata.keys():
            if key not in used_entity_dict:
                used_entity_dict[key] = ""

        if return_used_entity_dict:
            return_dict.update({DictKeys.USED_ENTITY_DICT: used_entity_dict})

        return return_dict
