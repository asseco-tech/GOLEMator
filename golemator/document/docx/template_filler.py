import json
import os
import platform
import subprocess
import tempfile
import threading
from copy import deepcopy
from typing import Dict, List, Optional

from docx import Document
from golemator.utils.file_ops import save_json
from markitdown import MarkItDown
from pdf2image import convert_from_path

_VALID_FORMATS = {"docx", "pdf", "jpg", "json"}


class DocxTemplateFiller:
    # Use thread-local storage for the markdown converter
    _thread_local = threading.local()

    @classmethod
    def get_md(cls):
        """Get a thread-local MarkItDown instance."""
        if not hasattr(cls._thread_local, "md"):
            cls._thread_local.md = MarkItDown()
        return cls._thread_local.md

    def __init__(
        self,
        template_path: str,
        dest_ext: str = "docx",
        poppler_path: str = None,
        save_metadata: bool = True,
        entities_names_mapping: Optional[Dict[str, str]] = None,
        doc_type: Optional[str] = None,
        template_name: Optional[str] = None,
        group_into_dict_entities: Optional[Dict[str, Dict[int, str]]] = None,
        save_md_file: bool = False,
        verbose: bool = False,
    ):
        """
        Initialize the TemplateFiller class.

        Args:
            template_path: The path to the DOCX template.
            dest_ext: The destination format. Default is 'docx'.
            poppler_path: The path to the poppler binaries. Required for converting to PDF.
            save_metadata: Whether to save metadata about the generated document. Default is False.
            entities_names_mapping: Optional mapping for entity names.
            doc_type: The type of the document. Optional.
            template_name: The name of the template. Optional
        """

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
        self.template_path = os.path.abspath(template_path)

        # Lazily load unfilled template to avoid issues with multiprocessing
        self._unfilled_template = None

        self.dest_ext = dest_ext
        self.poppler_path = poppler_path

        self.doc_type = doc_type
        self.template_name = template_name
        self.entities_names_mapping = entities_names_mapping
        self.save_metadata = save_metadata
        self.group_into_dict_entities = group_into_dict_entities
        self.save_md_file = save_md_file
        self.verbose = verbose

    @property
    def unfilled_template(self):
        """Lazy load unfilled template to support multiprocessing."""
        if self._unfilled_template is None:
            self._unfilled_template = (
                self.get_md().convert(source=self.template_path).text_content
            )
        return self._unfilled_template

    def _prepare_metadata_entities(self, data: Dict[str, str]) -> Dict[str, str]:
        """
        Prepare metadata entities.

        Args:
            data: A dictionary containing the data to fill in the template.

        Returns:
            A dictionary containing the metadata entities.
        """
        return DocxTemplateFiller.map_entities_names(
            self.make_dict_groups(data), self.entities_names_mapping
        )

    def get_metadata(self, doc_path: str, data: Dict[str, str]) -> Dict:
        """
        Save metadata about the generated document to a JSON file.

        This method extracts text from the document and saves it along with
        template data and other metadata in a JSON file with the same name
        as the document but with a .json extension.

        Args:
            doc_path: Path to the document whose metadata should be saved
            data: A dictionary containing the data used to fill the template

        Returns:
            A dictionary containing the metadata
        """
        doc_basename = os.path.basename(doc_path)
        doc_name_without_ext = os.path.splitext(doc_basename)[0]

        # Create a fresh MarkItDown instance for each operation
        md = self.get_md()

        metadata = {
            "id": doc_name_without_ext,
            "text": md.convert(source=doc_path).text_content,
            "entities": self._prepare_metadata_entities(data),
            "template_name": self.template_name,
            "unfilled_template": self.unfilled_template,
            "doc_type": self.doc_type,
        }

        return metadata

    def make_dict_groups(self, data: Dict[str, str]) -> Dict[str, str]:
        """
        Group entities into dictionaries.

        Args:
            entities: A dictionary containing the entities.
            group_into_dict_entities: A dictionary containing the groups to create.

        Returns:
            A dictionary with the grouped entities.
        """
        data_grouped = deepcopy(data)

        if self.group_into_dict_entities is None:
            return data

        for (
            grouped_entity_name,
            entities_to_group,
        ) in self.group_into_dict_entities.items():
            data_grouped[grouped_entity_name] = {
                entity_idx: data_grouped.pop(entity_name)
                for entity_idx, entity_name in entities_to_group.items()
            }

        return data_grouped

    @staticmethod
    def map_entities_names(
        data: Dict[str, str], mapping: Dict[str, str]
    ) -> Dict[str, str]:
        """
        Map entity names to the desired format.

        Args:
            data: A dictionary containing the data to fill in the template.
            mapping: A dictionary containing the mapping of entity names.

        Returns:
            A dictionary with the mapped entity names.
        """
        if mapping is None:
            return data

        return {mapping.get(k, k): v for k, v in data.items()}

    def replace_placeholders_in_paragraph(
        self, paragraph, data: Dict[str, str]
    ) -> None:
        """
        Replace placeholders in a paragraph with actual data.
        Handles both simple and split placeholders.

        Args:
            paragraph: The paragraph object from python-docx.
            data: A dictionary containing the data to fill in the template.
        """
        # Get the full paragraph text
        full_text = paragraph.text

        # Check if any placeholder exists
        needs_replacement = False
        new_text = full_text

        for key, value in data.items():
            placeholder = f"{{{key}}}"
            if placeholder in new_text:
                if self.verbose:
                    print(
                        f"[DEBUG] Replacing {placeholder} with '{value}' in paragraph"
                    )
                new_text = new_text.replace(placeholder, str(value))
                needs_replacement = True

        # If we replaced something, update the paragraph
        if needs_replacement:
            # Keep only the first run and remove all others
            while len(paragraph.runs) > 1:
                paragraph._element.remove(paragraph.runs[-1]._element)

            # Set the text in the first run
            if paragraph.runs:
                paragraph.runs[0].text = new_text
            else:
                paragraph.add_run(new_text)

    def replace_placeholders_in_table_cell_xml(
        self, cell, data: Dict[str, str]
    ) -> None:
        """
        Replace placeholders in table cell at XML level.
        This handles cases where placeholders are split across multiple text elements.

        Args:
            cell: The table cell object from python-docx.
            data: A dictionary containing the data to fill in the template.
        """
        # Get the cell's XML element
        cell_elem = cell._element
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

        # Get all paragraphs in this cell
        for para_elem in cell_elem.findall(".//w:p", ns):
            # Get all runs in this paragraph
            runs = para_elem.findall(".//w:r", ns)

            # Collect all text from runs
            text_elements = []
            for run in runs:
                for text_elem in run.findall(".//w:t", ns):
                    text_elements.append(text_elem)

            # Build the full text
            full_text = "".join([t.text or "" for t in text_elements])

            # Check if we need to replace anything
            needs_replacement = False
            for key in data.keys():
                if f"{{{key}}}" in full_text:
                    needs_replacement = True
                    break

            if needs_replacement:
                # Replace all placeholders in the full text
                new_text = full_text
                for key, value in data.items():
                    placeholder = f"{{{key}}}"
                    new_text = new_text.replace(placeholder, str(value))

                # Clear all existing text elements
                for text_elem in text_elements:
                    text_elem.text = ""

                # Put the new text in the first text element
                if text_elements:
                    text_elements[0].text = new_text

    def replace_placeholders_in_table(self, table, data: Dict[str, str]) -> None:
        """
        Replace placeholders in a table with actual data.

        Args:
            table: The table object from python-docx.
            data: A dictionary containing the data to fill in the template.
        """
        for row in table.rows:
            for cell in row.cells:
                # Replace in all paragraphs in the cell
                for paragraph in cell.paragraphs:
                    self.replace_placeholders_in_paragraph(paragraph, data)

                # Handle nested tables
                for nested_table in cell.tables:
                    self.replace_placeholders_in_table(nested_table, data)

    def replace_placeholders_in_shapes(self, element, data: Dict[str, str]) -> None:
        """
        Replace placeholders in shapes (text boxes, etc.) with actual data.
        Uses direct XML manipulation for elements not accessible via python-docx.

        Args:
            element: The document element or part containing shapes.
            data: A dictionary containing the data to fill in the template.
        """
        try:
            # Get the element's body/XML element
            if hasattr(element, "_element"):
                # Header/Footer objects have _element attribute
                body_element = element._element
            elif hasattr(element, "element"):
                body_element = (
                    element.element.body
                    if hasattr(element.element, "body")
                    else element.element
                )
            else:
                body_element = element

            # Check if body_element has findall method
            if not hasattr(body_element, "findall"):
                if self.verbose:
                    print(
                        f"[DEBUG] Skipping shapes in {type(element).__name__} - no findall method"
                    )
                return

            # Define namespaces for different text box formats
            nsmap = {
                "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
                "v": "urn:schemas-microsoft-com:vml",
                "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
                "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
                "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
                "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
            }

            # XPath patterns to find all text box types, including AlternateContent
            textbox_xpaths = [
                ".//w:txbxContent",  # Standard text boxes
                ".//v:textbox//w:txbxContent",  # VML text boxes
                ".//wps:txbx//w:txbxContent",  # Word 2010+ text boxes
                ".//w14:textbox//w:txbxContent",  # Word 2010+ alternative format
                ".//mc:AlternateContent//w:txbxContent",  # AlternateContent text boxes
                ".//mc:Choice//w:txbxContent",  # Choice branch
                ".//mc:Fallback//w:txbxContent",  # Fallback branch
            ]

            # Direct XML text replacement - find all w:t elements in text boxes
            for xpath in textbox_xpaths:
                try:
                    # Use findall instead of xpath for python-docx compatibility
                    # Convert xpath to findall pattern
                    findall_pattern = xpath.replace(".", "").replace(
                        "//",
                        ".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}",
                    )
                    findall_pattern = findall_pattern.replace(
                        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}v:",
                        "{urn:schemas-microsoft-com:vml}",
                    )
                    findall_pattern = findall_pattern.replace(
                        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}wps:",
                        "{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}",
                    )
                    findall_pattern = findall_pattern.replace(
                        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}w14:",
                        "{http://schemas.microsoft.com/office/word/2010/wordml}",
                    )
                    findall_pattern = findall_pattern.replace(
                        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}mc:",
                        "{http://schemas.openxmlformats.org/markup-compatibility/2006}",
                    )

                    # For AlternateContent, we need to search differently
                    if "AlternateContent" in xpath:
                        # Find all paragraphs in AlternateContent
                        ns_w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
                        ns_mc = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"

                        alt_contents = body_element.findall(
                            f".//{ns_mc}AlternateContent", nsmap
                        )

                        if self.verbose:
                            print(
                                f"[DEBUG] Found {len(alt_contents)} AlternateContent elements"
                            )

                        for alt_content in alt_contents:
                            # Find all paragraphs within this AlternateContent
                            para_elements = alt_content.findall(f".//{ns_w}p", nsmap)

                            for para_elem in para_elements:
                                # Get all text from this paragraph
                                text_elems = para_elem.findall(f".//{ns_w}t", nsmap)
                                full_text = "".join([t.text or "" for t in text_elems])

                                # Check if any placeholder needs replacement
                                needs_replacement = False
                                new_text = full_text

                                for key, value in data.items():
                                    placeholder = f"{{{key}}}"
                                    if placeholder in new_text:
                                        if self.verbose:
                                            print(
                                                f"[DEBUG] Replacing {placeholder} with '{value}' in AlternateContent paragraph"
                                            )
                                        new_text = new_text.replace(
                                            placeholder, str(value)
                                        )
                                        needs_replacement = True

                                # If replacement needed, update the paragraph
                                if needs_replacement:
                                    # Remove all runs except the first
                                    runs = para_elem.findall(f".//{ns_w}r", nsmap)
                                    for run in runs[1:]:
                                        run.getparent().remove(run)

                                    # Update the first run's text
                                    if runs:
                                        # Clear existing text elements in first run
                                        for t in runs[0].findall(f".//{ns_w}t", nsmap):
                                            t.getparent().remove(t)

                                        # Add new text element
                                        from lxml import etree

                                        new_t = etree.Element(f"{ns_w}t")
                                        new_t.text = new_text
                                        runs[0].append(new_t)
                except Exception as e:
                    if self.verbose:
                        print(f"[DEBUG] Error processing textbox xpath {xpath}: {e}")
                    pass
        except Exception as e:
            if self.verbose:
                print(f"[DEBUG] Error processing shapes: {e}")
            pass

    def fill_template(self, doc, data: Dict[str, str]) -> None:
        """
        Fill the DOCX template with data.

        Args:
            doc: The document to fill
            data: A dictionary containing the data to fill in the template.
        """
        # Reverse the entities mapping for template filling
        # entities_names_mapping maps: placeholder -> entity_name
        # data has keys as: entity_name -> value
        # We need: placeholder -> value

        template_data = {}
        if self.entities_names_mapping:
            # Create reverse mapping: entity_name -> placeholder
            reverse_mapping = {v: k for k, v in self.entities_names_mapping.items()}

            # Convert data keys from entity names to placeholders
            for entity_name, value in data.items():
                placeholder = reverse_mapping.get(entity_name, entity_name)
                template_data[placeholder] = value

            if self.verbose:
                print(
                    f"[DEBUG] Reverse mapping created: {len(reverse_mapping)} mappings"
                )
                print(
                    f"[DEBUG] Template data keys (first 10): {list(template_data.keys())[:10]}"
                )
        else:
            template_data = data

        # Now replace using the correct placeholder keys

        # Process ALL paragraphs (including those in shapes) via XML
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

        # Find all paragraphs in the entire document
        all_paras_xml = doc._element.findall(".//w:p", ns)
        if self.verbose:
            print(f"[DEBUG] Found {len(all_paras_xml)} total paragraphs in document")

        # Wrap each XML paragraph and process
        from docx.text.paragraph import Paragraph

        for para_xml in all_paras_xml:
            para_obj = Paragraph(para_xml, doc)
            self.replace_placeholders_in_paragraph(para_obj, template_data)

        # Process all tables INCLUDING nested ones via XML
        all_tables_xml = doc._element.findall(".//w:tbl", ns)

        # Process each table by wrapping XML element
        from docx.table import Table

        for table_xml in all_tables_xml:
            table_obj = Table(table_xml, doc)
            for row in table_obj.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        self.replace_placeholders_in_paragraph(paragraph, template_data)

        # Fill text boxes and other shapes in the main document body
        self.replace_placeholders_in_shapes(doc, template_data)

        # Fill sections (headers and footers)
        for section in doc.sections:
            # Fill header paragraphs and tables
            for paragraph in section.header.paragraphs:
                self.replace_placeholders_in_paragraph(paragraph, template_data)
            for table in section.header.tables:
                self.replace_placeholders_in_table(table, template_data)
            # Fill shapes in header
            self.replace_placeholders_in_shapes(section.header, template_data)

            # Fill footer paragraphs and tables
            for paragraph in section.footer.paragraphs:
                self.replace_placeholders_in_paragraph(paragraph, template_data)
            for table in section.footer.tables:
                self.replace_placeholders_in_table(table, template_data)
            # Fill shapes in footer
            self.replace_placeholders_in_shapes(section.footer, template_data)

    def save_docx(self, doc, path: str) -> None:
        """
        Save the filled DOCX document.

        Args:
            doc: The document to save
            path: The path to save the DOCX document.
        """
        # Ensure directory exists
        os.makedirs(os.path.dirname(path), exist_ok=True)
        doc.save(path)

    def save_md(self, docx_path: str) -> None:
        """
        Save the filled MD document.

        Args:
            doc: The document to save
            path: The path to save the MD document.
        """
        md_path = docx_path.replace(".docx", ".md")
        os.makedirs(os.path.dirname(md_path), exist_ok=True)
        with open(md_path, "w", encoding="utf-8") as md_file:
            md_file.write(self.get_md().convert(docx_path).markdown)

    def convert_to_pdf(self, docx_path: str, pdf_path: str) -> None:
        """
        Convert DOCX to PDF using platform-appropriate method.
        - Windows: Uses docx2pdf (requires Microsoft Word)
        - Linux/Mac: Uses LibreOffice headless mode

        Args:
            docx_path: The path to the DOCX document.
            pdf_path: The path to save the PDF document.
        """
        system = platform.system()

        if system == "Windows":
            # Use direct COM automation on Windows to avoid docx2pdf's tqdm progress bar
            import time

            # Convert path to absolute path
            docx_path = os.path.abspath(docx_path)
            pdf_path = os.path.abspath(pdf_path)

            max_retries = 2
            for attempt in range(max_retries):
                try:
                    # Use direct COM automation without tqdm
                    import win32com.client

                    word = win32com.client.Dispatch("Word.Application")
                    word.Visible = False

                    try:
                        doc = word.Documents.Open(docx_path)
                        doc.SaveAs(pdf_path, FileFormat=17)  # 17 = wdFormatPDF
                        doc.Close()
                    finally:
                        word.Quit()

                    break  # Success, exit retry loop
                except Exception as e:
                    if attempt < max_retries - 1:
                        # Word COM is stuck, kill processes and retry
                        print(
                            f"Word COM error detected (attempt {attempt + 1}/{max_retries}). Restarting Word..."
                        )
                        try:
                            subprocess.run(
                                [
                                    "powershell",
                                    "-Command",
                                    "Get-Process WINWORD -ErrorAction SilentlyContinue | Stop-Process -Force",
                                ],
                                capture_output=True,
                                timeout=10,
                            )
                            time.sleep(2)  # Give processes time to fully terminate
                        except Exception as kill_error:
                            print(
                                f"Warning: Could not kill Word processes: {kill_error}"
                            )
                        # Retry conversion
                        continue
                    else:
                        # Final retry failed
                        raise
        else:
            # Use LibreOffice on Linux/Mac
            output_dir = os.path.dirname(pdf_path)

            # On macOS the Homebrew cask installs the binary inside the .app bundle,
            # not on PATH.  Try common locations before falling back to "libreoffice".
            _LIBREOFFICE_CANDIDATES = [
                "libreoffice",
                "soffice",  # Homebrew on macOS puts this on PATH
                "/Applications/LibreOffice.app/Contents/MacOS/soffice",
                "/opt/homebrew/bin/soffice",
            ]

            def _find_libreoffice() -> str:
                import shutil

                for candidate in _LIBREOFFICE_CANDIDATES:
                    if shutil.which(candidate) or os.path.isfile(candidate):
                        return candidate
                return _LIBREOFFICE_CANDIDATES[
                    0
                ]  # will produce a clear FileNotFoundError

            # LibreOffice converts to the same directory with the same name
            # So we need to handle the output location
            try:
                result = subprocess.run(
                    [
                        _find_libreoffice(),
                        "--headless",
                        "--convert-to",
                        "pdf",
                        "--outdir",
                        output_dir,
                        docx_path,
                    ],
                    capture_output=True,
                    text=True,
                    timeout=60,
                )

                if result.returncode != 0:
                    raise RuntimeError(
                        f"LibreOffice conversion failed: {result.stderr}"
                    )

                # LibreOffice creates the PDF with the same base name as the docx
                expected_pdf = os.path.join(
                    output_dir,
                    os.path.splitext(os.path.basename(docx_path))[0] + ".pdf",
                )

                # Rename if needed
                if expected_pdf != pdf_path and os.path.exists(expected_pdf):
                    os.rename(expected_pdf, pdf_path)

            except FileNotFoundError:
                raise RuntimeError(
                    "LibreOffice not found. Please install LibreOffice:\n"
                    "  Ubuntu/Debian/WSL : sudo apt-get install -y libreoffice\n"
                    "  macOS (Homebrew)  : brew install --cask libreoffice\n"
                    "On macOS the binary should be at "
                    "/Applications/LibreOffice.app/Contents/MacOS/soffice — "
                    "if it is missing, reinstall the cask."
                )
            except subprocess.TimeoutExpired:
                raise RuntimeError("LibreOffice conversion timed out after 60 seconds")

    def convert_to_jpg(self, pdf_path: str, jpg_output_dir: str) -> None:
        """
        Convert PDF to JPG.

        Args:
            pdf_path: The path to the PDF document.
            jpg_output_dir: The directory to save the JPG images.
        """
        images = convert_from_path(pdf_path, poppler_path=self.poppler_path)
        os.makedirs(jpg_output_dir, exist_ok=True)

        for i, image in enumerate(images, start=1):
            image.save(os.path.join(jpg_output_dir, f"{i}.jpg"))

    def generate_filled_doc(
        self, data: Dict[str, str], output_dir: str, metadata_dir: str = None
    ) -> Optional[Dict[str, str]]:
        """
        Fill the DOCX template with data and convert it to the destination format.

        Args:
            data: A dictionary containing the data to fill in the template.
            output_dir: The directory to save the generated files.

        Returns:
            Optional dictionary containing metadata about the generated document.
        """

        if metadata_dir is None:
            os.makedirs(os.path.join(os.getcwd(), output_dir), exist_ok=True)
        else:
            os.makedirs(os.path.join(os.getcwd(), metadata_dir), exist_ok=True)

        base_filename = os.path.basename(output_dir)
        json_metadata = None

        doc = Document(self.template_path)
        self.fill_template(doc, data)

        if self.dest_ext == "json":

            with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as temp_file:
                temp_docx_path = temp_file.name

            self.save_docx(doc, temp_docx_path)
            json_metadata = self.get_metadata(temp_docx_path, data)
            json_path = os.path.join(
                metadata_dir or output_dir, f"{base_filename}.json"
            )

            save_json(json_metadata, json_path)
            os.unlink(temp_docx_path)

            return json_metadata

        filled_docx_path = os.path.join(output_dir, f"{base_filename}.docx")
        self.save_docx(doc, filled_docx_path)

        if self.save_md_file:
            self.save_md(filled_docx_path)

        if self.save_metadata:
            json_metadata = self.get_metadata(filled_docx_path, data)
            json_path = os.path.join(output_dir, f"{base_filename}.json")
            save_json(json_metadata, json_path)
        # Convert to other formats if needed
        if self.dest_ext in ["pdf", "jpg"]:
            filled_pdf_path = filled_docx_path.replace(".docx", ".pdf")
            self.convert_to_pdf(filled_docx_path, filled_pdf_path)

            # Additional step for JPG conversion
            if self.dest_ext == "jpg":
                jpg_output_dir = os.path.join(output_dir, "images")
                self.convert_to_jpg(filled_pdf_path, jpg_output_dir)

        return json_metadata
