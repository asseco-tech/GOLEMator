from typing import Any, Dict

from golemator.utils.config import LOGGER_LEVEL
from golemator.utils.enums import AllowedDrawTypes, DictKeys
from golemator.utils.fonts import DEFAULT_FONT
from golemator.utils.log_formatter import init_logger
from PIL import Image, ImageDraw, ImageFont

logger = init_logger(logger_level=LOGGER_LEVEL)


class Drawer:

    MAX_FONT_SIZE = 100

    def __init__(self):
        pass

    def _get_max_font_size_single_char(
        self,
        draw: ImageDraw,
        text: str,
        font_path: str,
        max_width: int,
        max_height: int,
    ):
        """
        Calculate the largest font size that fits within the given width and height.

        Args:
            draw (ImageDraw): ImageDraw object
            text (str): Text to be added to the image
            font_path (str): Path to the font file
            max_width (int): Maximum width of the text
            max_height (int): Maximum height of the text
        """

        font_size = 1  # Start with the smallest font size
        font = ImageFont.truetype(font_path, font_size)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Increase font size until the text fits within the bounding box
        while (
            (text_width < max_width)
            and (text_height < max_height)
            and (font_size < self.MAX_FONT_SIZE)
        ):
            font_size += 1
            font = ImageFont.truetype(font_path, font_size)
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

        # Return the largest font that fits
        return min(font_size - 1 if font_size > 1 else font_size, self.MAX_FONT_SIZE)

    def _put_n_chars_in_n_reclangles(
        self,
        image: Image.Image,
        text: str,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        n_rectangles: int,
        font_path: str = DEFAULT_FONT,
        draw_rectangles: bool = True,
    ) -> Image.Image:
        """
        Put n characters in n rectangles

        Args:
            image (Image.Image): Image to be processed
            text (str): Text to be added to the image
            x1 (int): x-coordinate of the top-left corner of the bounding box
            y1 (int): y-coordinate of the top-left corner of the bounding box
            x2 (int): x-coordinate of the bottom-right corner of the bounding box
            y2 (int): y-coordinate of the bottom-right corner of the bounding box
            n_rectangles (int): Number of rectangles
            font_path (str, optional): Path to the font file. Defaults to "arial.ttf".
            draw_rectangles (bool, optional): Draw rectangles. Defaults to True.


        """

        logger.debug(
            f"Enter put_n_chars_in_n_reclangles with parameters: {image, text, x1, y1, x2, y2, n_rectangles, font_path, draw_rectangles}"
        )

        draw = ImageDraw.Draw(image)

        logger.debug(f"Number of rectangles: {n_rectangles}")
        logger.debug(f"Text: {text}, len(text): {len(text)}")

        assert n_rectangles > 0, "Number of rectangles must be greater than 0"
        assert n_rectangles == len(
            text
        ), "Number of rectangles must be equal to the number of characters in the text"

        subrect_width = (x2 - x1) / n_rectangles
        subrect_height = y2 - y1

        sizes = []
        sub_rect_xs = []
        sub_rect_ys = []

        # Calculate the largest font size that fits in each subrectangle
        for i, letter in enumerate(text):
            # Calculate the center of the current subrectangle
            subrect_x = x1 + i * subrect_width + subrect_width / 2
            subrect_y = y1 + subrect_height / 2

            # draw a rectangle
            if draw_rectangles:
                draw.rectangle(
                    [
                        x1 + i * subrect_width,
                        y1,
                        x1 + (i + 1) * subrect_width,
                        y2,
                    ],
                    outline="red",
                )

            sub_rect_xs.append(subrect_x)
            sub_rect_ys.append(subrect_y)

            # Get the largest font size that fits in the subrectangle
            max_font_size = self._get_max_font_size_single_char(
                draw, letter, font_path, subrect_width, subrect_height
            )
            sizes.append(max_font_size)

        # Get the smallest font size from all subrectangles (this will be the font size for the whole text)
        font_size = min(sizes)

        # draw text in the center of the subrectangle
        for (i, letter), subrect_x, subrect_y in zip(
            enumerate(text), sub_rect_xs, sub_rect_ys
        ):

            font = ImageFont.truetype(font_path, font_size)
            # Place the letter at the center of the subrectangle

            draw.text(
                (subrect_x, subrect_y),
                letter,
                font=font,
                fill="black",
                anchor="mm",
            )

        return image

    def _put_text_in_rectangle(
        self,
        image: Image.Image,
        text: str,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        font_path: str = DEFAULT_FONT,
        draw_rectangles: bool = True,
    ) -> Image.Image:
        """
        Put text in a rectangle

        Args:
            image (Image.Image): Image to be processed
            text (str): Text to be added to the image
            x1 (int): x-coordinate of the top-left corner of the bounding box
            y1 (int): y-coordinate of the top-left corner of the bounding box
            x2 (int): x-coordinate of the bottom-right corner of the bounding box
            y2 (int): y-coordinate of the bottom-right corner of the bounding box
            font_path (str, optional): Path to the font file. Defaults to "arial.ttf".
            draw_rectangles (bool, optional): Draw rectangles. Defaults to True.


        Returns:
            Image.Image: Image with added text
        """

        logger.debug(
            f"Enter put_text_in_rectangle with parameters: {image, text, x1, y1, x2, y2, font_path, draw_rectangles}"
        )

        draw = ImageDraw.Draw(image)

        rect_width = x2 - x1
        rect_height = y2 - y1

        # draw a rectangle
        if draw_rectangles:
            draw.rectangle([x1, y1, x2, y2], outline="red")

        # Get the largest font size that fits in the subrectangle
        font_size = self._get_max_font_size_single_char(
            draw, text, font_path, rect_width, rect_height
        )

        font = ImageFont.truetype(font_path, font_size)
        # Place the letter at the center of the subrectangle
        draw.text(
            (x1 + rect_width / 2, y1 + rect_height / 2),
            text,
            font=font,
            fill="black",
            anchor="mm",
        )

        return image

    def put_type_text_type_rectangle(
        self,
        image: Image.Image,
        information: Dict[Any, Any],
        text: str,
        font_path: str = DEFAULT_FONT,
        draw_rectangles: bool = True,
    ):
        """
        Put type text type rectangle

        Args:

            image (Image.Image): Image to be processed
            information (Dict[Any, Any]): Information about the entity
            text (str): Text to be added to the image
            font_path (str, optional): Path to the font file. Defaults to "arial.ttf".
            draw_rectangles (bool, optional): Draw rectangles. Defaults to True.

        Returns:
            Image.Image: Image with added text
        """

        logger.debug(
            f"Enter _put_type_text_type_rectangle with parameters: {text, font_path, draw_rectangles}"
        )
        x1, y1, x2, y2 = information.get(DictKeys.COORDINATES)

        # if any of the coordinates is None, skip the entity
        if any([x1 is None, y1 is None, x2 is None, y2 is None]):
            logger.debug("Skipping entity as some of the coordinates are None")
            return image

        logger.debug(f"Cooordinates: {x1, y1, x2, y2}")
        logger.debug(f"Type: {information.get(DictKeys.TYPE)}")
        logger.debug(f"Text: {text}")

        if information.get(DictKeys.TYPE) == AllowedDrawTypes.TEXT.value:
            image = self._put_text_in_rectangle(
                image,
                text,
                x1,
                y1,
                x2,
                y2,
                font_path=font_path,
                draw_rectangles=draw_rectangles,
            )

        elif information.get(DictKeys.TYPE) == AllowedDrawTypes.RECTANGLES.value:
            n_rectangles = information.get(DictKeys.N_RECTANGLES)
            image = self._put_n_chars_in_n_reclangles(
                image,
                text,
                x1,
                y1,
                x2,
                y2,
                n_rectangles,
                font_path=font_path,
                draw_rectangles=draw_rectangles,
            )
        else:
            logger.debug("Type not recognized")
            logger.debug(
                f"Allowed types: {AllowedDrawTypes.TEXT.value, AllowedDrawTypes.RECTANGLES.value}"
            )

        return image
