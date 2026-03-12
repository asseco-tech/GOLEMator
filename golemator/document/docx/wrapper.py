"""
DocxDocumentWrapper – high-level interface for docx-based document generation.

Usage::

    import json
    from golemator import DocxDocumentWrapper
    from golemator.postprocessing.postprocessors import (
        split_pesel_into_digits,
        create_date_splitter,
        create_choice_group_handler,
    )

    with open("templates/docx_based/ol_10_entities_v2.json") as f:
        entities_inst = json.load(f)

    wrapper = DocxDocumentWrapper(
        template_path="templates/docx_based/ol_10_template_v2.docx",
        entities_config=entities_inst,
        dest_ext="docx",
        postprocessors=[
            split_pesel_into_digits,
            create_date_splitter("uro"),
            create_date_splitter(""),
            create_date_splitter("podpis"),
            create_choice_group_handler(entities_inst),
        ],
        empty_prob=0.0,
        use_heuristics=True,
    )

    wrapper.generate(n_docs=5, output_dir="output/ol10")
"""

import json
import os
from typing import Callable, Dict, List, Optional, Union

from tqdm.autonotebook import tqdm

from golemator.document.docx.template_filler import DocxTemplateFiller, _VALID_FORMATS
from golemator.generator.ner_generator import NerDataGenerator
from golemator.utils.config import LOGGER_LEVEL
from golemator.utils.log_formatter import init_logger

logger = init_logger(logger_level=LOGGER_LEVEL)


class DocxDocumentWrapper:
    """Generate multiple filled docx (and optionally pdf/jpg) documents.

    This wrapper combines :class:`~golemator.generator.ner_generator.NerDataGenerator`
    with :class:`~golemator.document.template_filler.DocxTemplateFiller` to
    provide the same ergonomic ``generate()`` interface as
    :class:`~golemator.document.wrapper.ImageDocumentWrapper` but for
    DOCX-template-based workflows.

    Args:
        template_path: Path to the ``.docx`` template file.
        entities_config: Either a path to the entities JSON file or an already-
            loaded dict. The JSON is expected to contain at least an
            ``"entities"`` key (mapping placeholder → entity name) and
            optionally ``"template_name"``, ``"doc_type"``, and
            ``"group_into_dict_entities"``.
        dest_ext: Output format – ``"docx"``, ``"pdf"``, or ``"jpg"``.
            Defaults to ``"docx"``.  Raises :class:`ValueError` for unknown values.
        poppler_path: Path to the Poppler ``bin`` directory.  Required only
            when *dest_ext* is ``"pdf"`` or ``"jpg"`` **and** you are on
            Windows.
        postprocessors: A single callable or a list of callables that receive
            the generated ``data`` dict and return the (possibly modified)
            dict.  Applied in order after entity generation.
        empty_prob: Probability (0–1) that each entity field is replaced with
            ``""``, simulating unfilled form fields.
            Typical values: ``0.0`` (all filled) · ``0.05–0.15`` (realistic) ·
            ``0.3+`` (stress test).
        use_heuristics: Whether to apply
            :class:`~golemator.postprocessing.heuristics.HeuristicPostprocessor`
            after entity generation.
        save_metadata: Whether to save a ``.json`` metadata sidecar alongside
            each generated document.
        verbose: Enable verbose output from
            :class:`~golemator.document.template_filler.DocxTemplateFiller`.
    """

    def __init__(
        self,
        template_path: str,
        entities_config: Union[str, dict],
        dest_ext: str = "docx",
        poppler_path: Optional[str] = None,
        postprocessors: Optional[Union[Callable, List[Callable]]] = None,
        empty_prob: float = 0.0,
        use_heuristics: bool = True,
        save_metadata: bool = True,
        verbose: bool = False,
    ) -> None:
        if dest_ext not in _VALID_FORMATS:
            raise ValueError(
                f"dest_ext must be one of {sorted(_VALID_FORMATS)}, got {dest_ext!r}"
            )
        if not os.path.isfile(template_path):
            raise FileNotFoundError(
                f"DOCX template not found: {template_path!r}\n"
                f"  Resolved to: {os.path.abspath(template_path)!r}\n"
                f"  Working directory: {os.getcwd()!r}"
            )

        self.template_path = template_path
        self.dest_ext = dest_ext
        self.poppler_path = poppler_path
        self.empty_prob = empty_prob
        self.use_heuristics = use_heuristics
        self.save_metadata = save_metadata
        self.verbose = verbose

        # Normalise postprocessors to a list (or None)
        if postprocessors is None:
            self.postprocessors = None
        elif callable(postprocessors):
            self.postprocessors = [postprocessors]
        else:
            self.postprocessors = list(postprocessors)

        # Load entities config
        if isinstance(entities_config, str):
            with open(entities_config, "r", encoding="utf-8") as fh:
                self.entities_config: dict = json.load(fh)
        else:
            self.entities_config = entities_config

        # NerDataGenerator does not need a template-config when used for
        # docx generation – pass config=None to skip template validation.
        self.ndg = NerDataGenerator(config=None)

        self.template_filler = DocxTemplateFiller(
            template_path=self.template_path,
            dest_ext=self.dest_ext,
            poppler_path=self.poppler_path,
            save_metadata=self.save_metadata,
            entities_names_mapping=self.entities_config.get("entities"),
            template_name=self.entities_config.get("template_name"),
            doc_type=self.entities_config.get("doc_type"),
            group_into_dict_entities=self.entities_config.get(
                "group_into_dict_entities"
            ),
            verbose=self.verbose,
        )

    def _generate_entity_data(self) -> dict:
        """Generate entity data for one document."""
        return self.ndg.generate_doc_data(
            self.entities_config.get("entities"),
            prop_of_empty=self.empty_prob,
            use_heuristics=self.use_heuristics,
            custom_postprocessor=self.postprocessors,
        )

    def generate(
        self,
        n_docs: int,
        output_dir: str = "output",
        metadata_dir: Optional[str] = None,
    ) -> List[Optional[Dict]]:
        """Generate *n_docs* filled documents.

        Each document is saved inside a per-document subdirectory of
        *output_dir* named ``{doc_type}__{i}`` (or just ``doc_{i}`` when
        *doc_type* is not set in the entities config).

        Args:
            n_docs: Number of documents to generate.
            output_dir: Root directory for generated files.
            metadata_dir: If provided, JSON metadata sidecars are written here
                instead of next to the document.

        Returns:
            List of metadata dicts, one per generated document.
            Each dict contains the keys ``"id"``, ``"text"``, ``"entities"``,
            ``"template_name"``, ``"unfilled_template"``, and ``"doc_type"``.
            An entry is ``None`` when *save_metadata* is ``False``.
        """
        doc_type = self.entities_config.get("doc_type", "doc")
        results: List[Optional[Dict]] = []

        logger.info(
            f"DocxDocumentWrapper: generating {n_docs} documents "
            f"(type={doc_type!r}, dest_ext={self.dest_ext!r}, "
            f"empty_prob={self.empty_prob}, use_heuristics={self.use_heuristics})"
        )

        for i in tqdm(range(1, n_docs + 1), desc=f"Generating {doc_type}"):
            gen_entities = self._generate_entity_data()

            subdirectory = os.path.join(output_dir, f"{doc_type}__{i}")
            result = self.template_filler.generate_filled_doc(
                data=gen_entities,
                output_dir=subdirectory,
                metadata_dir=metadata_dir,
            )
            results.append(result)

        logger.info(f"DocxDocumentWrapper: finished – {n_docs} documents written to {output_dir!r}")
        return results
