import hashlib
import os
from typing import List

from golemator.utils.config import LOGGER_LEVEL
from golemator.generator.ner_generator import NerDataGenerator
from golemator.utils.enums import DictKeys, FileExtensions
from golemator.utils.file_ops import load_json, save_json, save_txt
from golemator.utils.log_formatter import init_logger
from golemator.document.image.generator import DocumentGenerator
from PIL import Image
from tqdm.autonotebook import tqdm

logger = init_logger(logger_level=LOGGER_LEVEL)


def _find_project_root() -> str:
    """Walk up from this file's directory looking for pyproject.toml."""
    current = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isfile(os.path.join(current, "pyproject.toml")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return ""


PROJECT_ROOT = _find_project_root()
TEMPLATES_DIR = os.path.join(PROJECT_ROOT, "templates") if PROJECT_ROOT else ""


class ImageDocumentWrapper:
    def __init__(self, config) -> None:
        # Resolve path_to_templates:
        #  - absolute path   -> use as-is
        #  - relative path   -> resolve relative to the project root
        #  - not provided    -> default to <project_root>/templates/
        path_to_txt_templates = config.get(DictKeys.PATH_TO_TEMPLATES)

        if path_to_txt_templates and os.path.isabs(path_to_txt_templates):
            resolved = path_to_txt_templates
        elif path_to_txt_templates:
            if not PROJECT_ROOT:
                raise FileNotFoundError(
                    "Cannot resolve relative templates path: project root "
                    "not found (no pyproject.toml in parent directories). "
                    "Please provide an absolute path_to_templates in your config."
                )
            resolved = os.path.normpath(
                os.path.join(PROJECT_ROOT, path_to_txt_templates)
            )
        else:
            resolved = TEMPLATES_DIR

        if not resolved or not os.path.isdir(resolved):
            raise FileNotFoundError(
                f"Templates directory not found: {resolved!r}. "
                f"Provide an absolute path_to_templates in your config."
            )
        config[DictKeys.PATH_TO_TEMPLATES] = resolved
        self.templates_dir = resolved

        # initialize the data generator and document generator
        self.generator = NerDataGenerator(config)
        self.document_generator = DocumentGenerator()

    def save_images_to_pdf(self, images: List[Image.Image], output_path: str):
        """
        Saves a list of PIL Image objects to a single PDF file.

        :param images: List of PIL Image objects.
        :param output_path: Path to the output PDF file.
        """
        if not images:
            raise ValueError("The images list is empty. Provide at least one image.")

        # Convert all images to RGB
        images_converted = [img.convert("RGB") for img in images]

        # Save the first image and append the rest
        first_image, *remaining_images = images_converted
        first_image.save(output_path, save_all=True, append_images=remaining_images)
        logger.info(f"PDF saved successfully as '{output_path}'.")

    def hash_txt_content(self, txt):
        """
        Hash the text content using md5

        Args:
            txt (str): Text content to hash

        Returns:
            str: Hashed text content
        """
        return hashlib.md5(txt.encode()).hexdigest()

    def _create_folders(self, save_folder, subfolders):
        """
        Create the folders if they do not exist

        Args:
            save_folder (str): Path to the main folder
            subfolders (List[str]): List of subfolders to create

        Returns:
            None
        """
        folders = [os.path.join(save_folder, folder) for folder in subfolders]

        # Create the folder if it does not exist
        for folder in folders:
            if not os.path.exists(folder):
                os.makedirs(folder)

        return folders

    def generate_data_and_documents(
        self,
        dest_ext: str = "pdf",
        save_folder="output",
        simulate_empty_fields=False,
    ):
        """
        Generate data and documents for the given data generator and document generator

        Args:
            dest_ext (str): Output format to save the generated documents. One of 'pdf', 'img'. Default is 'pdf'
            save_folder (str): Path to the folder to save the generated documents. Default is 'output'
            simulate_empty_fields (bool): Flag to simulate empty fields in the generated documents. Default is False


        Returns:
            None
        """

        templates_dir = self.templates_dir
        logger.info(f"Templates dir: {templates_dir}")

        # Create the folders if they do not exist
        folders = self._create_folders(
            save_folder,
            [
                "images",
                "pdf",
                "txt",
                "json",
                "test_cases",
            ],
        )
        (
            save_folder_images,
            save_folder_pdf,
            save_folder_txt,
            save_folder_json,
            save_folder_test_cases,
        ) = folders

        # Generate the sample data
        sample_data = self.generator.generate()
        logger.debug(f"Sample data: {sample_data}")

        # Add the path to the coordinate templates to the sample data
        # In the unified structure, coordinates are at templates/<doc_type>/coordinates/<name>.json
        # The file_name column contains e.g. 'de_minimis_1.txt' - we need to find the doc_type
        # and template name from it
        def _resolve_coordinate_path(file_name):
            template_base = file_name.split(".txt")[0]
            # Search for the coordinate JSON in all doc_type subfolders
            for doc_type in os.listdir(templates_dir):
                coord_path = os.path.join(
                    templates_dir,
                    doc_type,
                    "coordinates",
                    template_base + FileExtensions.JSON,
                )
                if os.path.exists(coord_path):
                    return coord_path
            # Fallback: try direct path (for backward compatibility)
            return os.path.join(
                templates_dir,
                "coordinates",
                template_base + FileExtensions.JSON,
            )

        sample_data[DictKeys.COORDINATE_TEMPLATE_PATH] = sample_data["file_name"].apply(
            _resolve_coordinate_path
        )

        for i, row in tqdm(sample_data.iterrows(), total=len(sample_data)):

            # Load the coordinate info and update the path to photos
            coordinate_info_path = row[DictKeys.COORDINATE_TEMPLATE_PATH]
            coordinate_info = load_json(coordinate_info_path)
            original_path_to_photos = coordinate_info[DictKeys.PAGE_PATH_FOLDER]
            # Resolve image path relative to the coordinate JSON's directory
            coord_dir = os.path.dirname(coordinate_info_path)
            path_to_photos = os.path.normpath(
                os.path.join(coord_dir, original_path_to_photos)
            )
            coordinate_info[DictKeys.PAGE_PATH_FOLDER] = path_to_photos

            logger.debug(f"Row: {row}")
            # retrieve metadata, template and filename
            metadata = row[DictKeys.METADATA]
            template = row[DictKeys.TEMPLATE]
            filename = row[DictKeys.FILE_NAME]
            filename = filename.split(FileExtensions.TXT)[0]

            # simulate empty fields in 25% of rows (replace 33% of metadata values in that row with empty strings)
            if simulate_empty_fields:
                if i % 4 == 0:
                    filename = filename + "_empty"
                    # remove some metadata 33% (replace values with empty strings)
                    for j, (key, value) in enumerate(metadata.items()):
                        if j % 3 == 0:
                            spaces = " " * len(
                                value
                            )  # has to be the same length as the original value for the document generator to work
                            logger.debug(
                                f"key: {key}, value: {value}, spaces: {spaces}"
                            )
                            metadata[key] = spaces

            # generate the document pages
            pages = self.document_generator.generate_document(
                coordinate_info,
                metadata,
                draw_rectangles=False,
                template_to_fill=template,
            )

            # retrieve the images and text, and used entity dict
            images = pages[DictKeys.IMAGE_LIST]
            text = pages[DictKeys.FILLED_TEMPLATE]
            used_entity_json = pages[DictKeys.USED_ENTITY_DICT]

            # strip values in used_entity_json from spaces
            for key, value in used_entity_json.items():
                if isinstance(value, str):
                    used_entity_json[key] = value.strip()

            # remove multiple spaces in text
            text = " ".join(text.split())

            # hash the text content
            doc_id = self.hash_txt_content(text)
            json_content_with_id = used_entity_json.copy()
            json_content_with_id[DictKeys.ID] = doc_id

            # save the generated data and documents
            new_dict = {
                DictKeys.ID: doc_id + "_empty",
                DictKeys.TEXT: text,
                DictKeys.ORIGINAL_DATA: json_content_with_id,
                DictKeys.ENTITIES: used_entity_json,
                DictKeys.TEMPLATE_NAME: filename.split(FileExtensions.TXT)[0],
                DictKeys.UNFILLED_TEMPLATE: template,
            }

            # save the images
            if dest_ext == "img":

                for j, image in enumerate(images):
                    path = os.path.join(
                        save_folder_images,
                        f"{filename}"
                        + "_row_"
                        + str(i)
                        + "_page_"
                        + str(j)
                        + FileExtensions.PNG,
                    )
                    image.save(path)

            # save the pdf
            if dest_ext == "pdf":
                path = os.path.join(
                    save_folder_pdf,
                    f"{filename}" + "_row_" + str(i) + FileExtensions.PDF,
                )
                self.save_images_to_pdf(images, path)

            # save the text
            save_txt(
                text,
                os.path.join(
                    save_folder_txt,
                    f"{filename}" + "_row_" + str(i) + FileExtensions.TXT,
                ),
            )

            # save the json of the used entities
            save_json(
                used_entity_json,
                os.path.join(
                    save_folder_json,
                    f"{filename}"
                    + "_row_"
                    + str(i)
                    + "_used_entity_dict"
                    + FileExtensions.JSON,
                ),
            )

            # save the json of test cases
            save_json(
                new_dict,
                os.path.join(
                    save_folder_test_cases,
                    f"{filename}"
                    + "_row_"
                    + str(i)
                    + "_test_cases"
                    + FileExtensions.JSON,
                ),
            )
