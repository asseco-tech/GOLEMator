import logging
import os
import re
import time
from typing import Any, Dict, List, Optional

from golemator.utils.config import LOGGER_LEVEL
from golemator.generator.supported_entities import SupportedEntities
from golemator.utils.utils import read_entities, read_templates, stable_hash
from golemator.utils.enums import DefaultFiles, DictKeys, OutputFormats
from golemator.utils.file_ops import save_json

logger = logging.getLogger(__name__)
logger.setLevel(LOGGER_LEVEL)


class TemplateHandler:
    def __init__(self) -> None:
        self.supported_entities = [
            entity.regex or entity.name for entity in SupportedEntities
        ]

    def extract_entities_from_template(self, template: str) -> List[str]:
        """
        Extract all entities from the template

        Args:
            template: str: Template string

        Returns:
            List[str]: List of entities
        """
        return list(set(re.findall(r"\{(.*?)\}", template)))

    def validate_template_schema(self, template: str) -> bool:
        """
        Validate the template and entities_dict
        """
        # get all entities from the template (they are in the format {entity_name})
        defined_entities = self.extract_entities_from_template(template)

        for entity in defined_entities:
            # Check if entity matches any of the supported entities or their regex patterns
            for supported_entity in SupportedEntities:

                if supported_entity.get_entity_by_name(entity):
                    break

            else:

                logger.error(
                    f"Entity {entity} not supported (not in SupportedEntities) - please add it to SupportedEntities enum. Pick a function from CustomEntityGenerator (or create a new one)"
                )

                return False

        # all checks passed
        return True

    def get_missing_templates(
        self, templates: List[str], entities_dict: Dict[str, Any]
    ) -> bool:
        """
        Check if the templates are present in the entities_dict

        Args:
            templates: List[str]: List of templates
            entities_dict: Dict[str, Any]: Dictionary of entities
        """

        document_types = list(templates.keys())
        missing_templates_in_entities = {
            document_type: [] for document_type in document_types
        }

        error_flag = False
        for document_type in document_types:
            list_of_files = entities_dict.get(document_type).get(DictKeys.FILES)
            if not list_of_files:
                missing_templates_in_entities[document_type] = templates.get(
                    document_type
                )
                error_flag = True
                logger.warning(
                    f"No entity definitions found in entities.json for {document_type} — entities will be inferred from template placeholders"
                )
                continue
            hashes_in_entities = [
                document.get(DictKeys.HASH) for document in list_of_files
            ]
            for template in templates.get(document_type):
                template_text = templates.get(document_type).get(template)
                template_text_hash = stable_hash(template_text)

                if not template_text_hash in hashes_in_entities:
                    logger.error(
                        f"Template {template} is missing in entities (document type: {document_type}) - will be inferred from template"
                    )
                    missing_templates_in_entities[document_type].append(template)
                    error_flag = True

        return missing_templates_in_entities if error_flag else None

    def create_empty_records_for_missing_templates(
        self,
        templates,
        missing_templates: List[str],
        entities_dicts: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Create entities for missing templates
        """
        for document_type in missing_templates:
            for template in missing_templates.get(document_type):
                # add key if not present
                if DictKeys.FILES not in entities_dicts.get(document_type):
                    entities_dicts.get(document_type)[DictKeys.FILES] = []
                entities_dicts.get(document_type).get(DictKeys.FILES).append(
                    {
                        DictKeys.FILENAME.value: template,
                        DictKeys.HASH.value: stable_hash(
                            templates.get(document_type).get(template)
                        ),
                        DictKeys.TIMESTAMP.value: time.strftime(
                            OutputFormats.TIMESTAMP_FORMAT.value
                        ),
                    }
                )
        return entities_dicts

    def create_entities_for_empty_records(
        self,
        templates,
        entities_dicts: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Create entities for empty records
        """
        document_types = list(templates.keys())

        for document_type in document_types:
            for template in templates.get(document_type):
                template_text = templates.get(document_type).get(template)
                template_text_hash = stable_hash(template_text)

                for index, document in enumerate(
                    entities_dicts.get(document_type).get(DictKeys.FILES)
                ):
                    if document.get(DictKeys.HASH) == template_text_hash:
                        if DictKeys.ENTITIES.value not in document:
                            entities_dicts[document_type][DictKeys.FILES][index][
                                DictKeys.ENTITIES.value
                            ] = self.extract_entities_from_template(template_text)

        return entities_dicts

    def overwrite_entities_jsons(
        self, entities_dicts: Dict[str, Any], config: Dict[str, Any]
    ) -> None:
        """
        Overwrite the entities.json files with the new entities_dicts

        Args:
            entities_dicts: Dict[str, Any]: Dictionary of entities
            config: Dict[str, Any]: Configuration dictionary

        """
        for document_type in entities_dicts:
            save_json(
                entities_dicts.get(document_type),
                os.path.join(
                    config.get(DictKeys.PATH_TO_TEMPLATES),
                    document_type,
                    DefaultFiles.ENTITIES_JSON,
                ),
            )

    def validate_templates(
        self, config: Optional[Dict[str, Any]], create_for_missing: bool = True
    ) -> bool:
        """
        Validate all templates in the config.
        This also creates a dictionary of entities if a template has not one. (optional)

        Args:
            config: Dict[str, Any]: Configuration dictionary
            create_for_missing: bool: Create entities for missing templates (default: True)

        Returns:
            bool: True if all templates are valid, False otherwise
        """

        if config is None:
            logger.debug("No config provided - skipping validation")
            return True

        # reading data block ----------------------------------------------------
        templates = read_templates(
            config.get(DictKeys.PATH_TO_TEMPLATES),
            use_templates=config.get(DictKeys.USE_TEMPLATES),
        )
        entities_dicts = read_entities(config.get(DictKeys.PATH_TO_TEMPLATES))

        # -----------------------------------------------------------------------

        # validation block ------------------------------------------------------
        logger.info("Validating templates for correctness of schema")
        for document_type in templates:
            for template in templates.get(document_type):
                if not self.validate_template_schema(
                    templates.get(document_type).get(template)
                ):
                    logger.error(
                        f"Template {template} is invalid (document type: {document_type})"
                    )
                    raise ValueError(
                        f"Invalid template: {template} (document type: {document_type})"
                    )
        logger.info("All templates are valid in terms of schema correctness")

        logger.info(
            "Validating wether all templates are present in entities.json files"
        )
        missing_templates = self.get_missing_templates(templates, entities_dicts)
        if missing_templates:
            if not create_for_missing:
                logger.error(
                    "Missing templates in entities - either add them or set create_for_missing to True"
                )
                raise ValueError(f"Missing templates: {missing_templates}")

            else:
                logger.info("Creating entities for missing templates")
                entities_dicts = self.create_empty_records_for_missing_templates(
                    templates, missing_templates, entities_dicts
                )
                entities_dicts = self.create_entities_for_empty_records(
                    templates, entities_dicts
                )
                logger.info("Entities created for missing templates")
                self.overwrite_entities_jsons(entities_dicts, config)
                logger.info("Entities.json files updated")

        logger.info("All templates are present in entities")
        return True
