import random
from typing import Any, Callable, Dict, List, Optional, Union

import pandas as pd
from golemator.utils.config import LOGGER_LEVEL
from golemator.postprocessing.heuristics import HeuristicPostprocessor
from golemator.generator.ocr_errors import RandomOcrErrorsGenerator
from golemator.generator.supported_entities import SupportedEntities
from golemator.templates_handler.handler import TemplateHandler
from golemator.utils.utils import read_entities, read_templates, stable_hash
from golemator.utils.enums import DictKeys, GenDFColumns
from golemator.utils.log_formatter import init_logger

logger = init_logger(logger_level=LOGGER_LEVEL)


class NerDataGenerator:

    def __init__(self, config, template_handler=None) -> None:
        """
        Args:
            config: YAML config dict for image/text workflows.
                    Pass ``None`` only when using DocxDataWrapper
                    (no template directory validation is performed).
            template_handler: Optional custom TemplateHandler instance.
        """
        if template_handler is None:
            template_handler = TemplateHandler()

        self.supported_entities = [entity.name for entity in SupportedEntities]
        self.config = config
        self.random_ocr_errors_generator = RandomOcrErrorsGenerator()
        self.hp = HeuristicPostprocessor()

        if template_handler.validate_templates(config):
            logger.debug("Templates validated successfully")

    def generate_a_document(
        self,
        template: str,
        entities_list: List[str],
        use_heuristics: bool = False,
    ) -> str:
        """
        Generate a document based on the template and entities_dict

        Args:
            template: str: Template string
            entities_list: List[str]: List of entities (strings)

        Returns:
            str: Generated document
            dict: Dictionary of entities
        """
        metadata = {}

        for entity_name in entities_list:

            entity_value = SupportedEntities.get_entity_by_name(entity_name).function()

            metadata[entity_name] = entity_value if entity_value is not None else ""

        if use_heuristics:
            metadata = self.perform_heuristics(metadata)

        return template.format(**metadata), metadata

    def perform_heuristics(self, extracted_entities: Dict[str, str]):
        """Perform heuristics on the extracted entities. It uses the HeuristicPostprocessor
        to process the entities.

        Args:
            extracted_entities (List[Dict[str, str]]): The extracted entities.

        Returns:
            List[Dict[str, str]]: The heuristically processed entities.
        """

        logger.debug(f"_perform_heuristics on {len(extracted_entities)} entities")

        processed_entities = {}

        for entity_name, entity_value in extracted_entities.items():

            processed_entities[entity_name] = self.hp.process_entity(
                {"name": entity_name, "value": entity_value}
            ).get("value", "")

        logger.debug(f"heuristically_processed_entities: {processed_entities}")
        return processed_entities

    def generate_doc_data(
        self,
        requested_entities: Union[List[str], Dict[str, Any]],
        prop_of_empty: Optional[float] = None,
        use_heuristics: bool = False,
        custom_postprocessor: Optional[
            Union[Callable[[dict], dict], List[Callable[[dict], dict]]]
        ] = None,
    ) -> Dict[str, Any]:
        """
        Generate data for the document

        Args:
            requested_entities: List[str]: List of entities
            prop_of_empty: Optional probability of empty fields
            use_heuristics: Whether to apply heuristic postprocessing
            custom_postprocessor: Single postprocessor function or list of
                postprocessor functions applied in order after heuristics.
                Recommended ordering:
                  1. digit-splitters (``split_pesel_into_digits``, ``create_date_splitter``)
                  2. choice-group handlers (``create_choice_group_handler``)
                  3. form-specific custom logic

        Returns:
            Dict[str, Any]: Dictionary of metadata
        """

        metadata = {}

        for entity_name in requested_entities:

            metadata[entity_name] = SupportedEntities.get_entity_by_name(
                entity_name
            ).function()

        if prop_of_empty is not None:

            for entity, value in metadata.items():
                if random.random() < prop_of_empty:
                    metadata[entity] = ""

        if use_heuristics:
            metadata = self.perform_heuristics(metadata)

        if custom_postprocessor:
            # Support both single postprocessor and list of postprocessors
            postprocessors = (
                custom_postprocessor
                if isinstance(custom_postprocessor, list)
                else [custom_postprocessor]
            )
            for postprocessor in postprocessors:
                metadata = postprocessor(metadata)

        return metadata

    def generate_document_with_ocr_error(
        self, template: str, generated_entities: Dict[str, Any]
    ) -> str:
        """
        Generate a document with OCR error

        Args:
            template: str: Template string
            generated_entities: Dict[str, Any]: Dictionary of entities

        Returns:
            str: Generated document with OCR error
        """
        generated_entities = generated_entities.copy()
        for entity_name, entity_value in generated_entities.items():
            generated_entities[entity_name] = (
                self.random_ocr_errors_generator.process_entity(
                    text=entity_value, name=entity_name
                )
            )

        return template.format(**generated_entities), generated_entities

    def get_entities_of_given_hash(
        self, hash_value: str, entities_dicts_list: Dict[str, Dict[str, str]]
    ) -> List[str]:
        """
        Get entities of given hash

        Args:
            hash_value: str: Hash of the document
            entities_dicts_list: Dict[str, Dict[str, str]]: Dictionary of entities

        Returns:
            List[str]: List of entities
        """
        for template in entities_dicts_list:
            if template.get(DictKeys.HASH) == hash_value:
                return template.get(DictKeys.ENTITIES)

    def get_filename_of_given_hash(
        self, hash_value: str, entities_dicts_list: Dict[str, Dict[str, str]]
    ) -> str:
        """
        Get filename of given hash

        Args:
            hash_value: str: Hash of the document
            entities_dicts_list: Dict[str, Dict[str, str]]: Dictionary of entities

        Returns:
            str: Filename
        """
        for template in entities_dicts_list:
            if template.get(DictKeys.HASH) == hash_value:
                return template.get(DictKeys.FILENAME)

    def get_row(
        self,
        text: str,
        metadata: Dict[str, Any],
        hash_value: str,
        is_valid: bool,
        is_ocr: bool,
        filename: str,
    ) -> pd.DataFrame:
        """
        Get a row for the DataFrame

        Args:
            text: str: Text of the document
            metadata: Dict[str, Any]: Metadata of the document
            hash_value: str: Hash of the document
            is_valid: bool: Is the document valid
            is_ocr: bool: Is the document OCR error
            filename: str: Filename of the document

        Returns:
            pd.DataFrame: DataFrame row
        """
        return pd.DataFrame(
            {
                GenDFColumns.TEXT_COL: [text],
                GenDFColumns.METADATA_COL: [metadata],
                GenDFColumns.HASH_COL: [hash_value],
                GenDFColumns.IS_VALID_COL: [is_valid],
                GenDFColumns.IS_OCR_COL: [is_ocr],
                GenDFColumns.FILENAME_COL: [filename],
            }
        )

    def generate(self) -> None:
        """
        Generate documents based on the config passed in the constructor
        """

        templates = read_templates(
            self.config.get(DictKeys.PATH_TO_TEMPLATES),
            use_templates=self.config.get(DictKeys.USE_TEMPLATES),
        )

        entities_dicts = read_entities(self.config.get(DictKeys.PATH_TO_TEMPLATES))
        probability_of_ocr = self.config.get(DictKeys.GENERATION_SETTINGS).get(
            DictKeys.PROBABILITY_OF_OCR
        )

        result_df = pd.DataFrame()

        for document_type in self.config.get(DictKeys.DOCUMENT_TYPES):
            templates_of_this_type = templates.get(document_type.get(DictKeys.TYPE))

            number_of_documents = document_type.get(DictKeys.NUMBER_TO_GENERATE)

            template_list = [
                {
                    DictKeys.HASH.value: stable_hash(template),
                    DictKeys.TEXT.value: template,
                    DictKeys.FILENAME.value: filename,
                }
                for filename, template in templates_of_this_type.items()
            ]
            for template in template_list:
                template[DictKeys.ENTITIES.value] = self.get_entities_of_given_hash(
                    template.get(DictKeys.HASH),
                    entities_dicts.get(document_type.get(DictKeys.TYPE)).get(
                        DictKeys.FILES
                    ),
                )

            for _ in range(number_of_documents):

                random_template = random.choice(template_list)

                random_template_hash = random_template.get(DictKeys.HASH)
                entities_list = random_template.get(DictKeys.ENTITIES)
                filename = random_template.get(DictKeys.FILENAME)
                template_text = random_template.get(DictKeys.TEXT)
                logger.debug(f"Template text: {template_text}")

                generated_document, generated_entities = self.generate_a_document(
                    template_text, entities_list
                )

                generated_row = self.get_row(
                    generated_document,
                    generated_entities,
                    random_template_hash,
                    True,
                    False,
                    filename,
                )
                logger.debug(f"Generated row: {generated_row}")
                generated_row[GenDFColumns.TEMPLATE_COL] = template_text

                result_df = pd.concat(
                    [
                        result_df,
                        generated_row,
                    ]
                )

                if random.random() < probability_of_ocr:
                    ocr_text, ocr_entities = self.generate_document_with_ocr_error(
                        template_text, generated_entities
                    )
                    ocr_error_row = self.get_row(
                        ocr_text,
                        ocr_entities,
                        random_template_hash,
                        True,
                        True,
                        filename,
                    )
                    ocr_error_row[GenDFColumns.TEMPLATE_COL] = template_text
                    result_df = pd.concat(
                        [
                            result_df,
                            ocr_error_row,
                        ]
                    )

        result_df.columns = [col for col in result_df.columns]
        return result_df.reset_index(drop=True)
