from enum import Enum


class AllowedDrawTypes(str, Enum):
    TEXT = "text"
    RECTANGLES = "rectangles"
    COMPLEX = "complex"
    CHOICE = "choice"
    LIST = "list"
    EMPTY = "empty"

    def __str__(self):
        return self.value


class CoordinatesMode(str, Enum):
    ABSOLUTE = "absolute"
    PERCENT = "percent"

    def __str__(self):
        return self.value


class DocumentGeneratorDefaults(str, Enum):
    FONT_PATH = "arial.ttf"
    IMAGE_MODE = "RGBA"

    def __str__(self):
        return self.value


class TickSymbols(str, Enum):
    """Symbols used for tick/checkbox generation."""

    TICK_X = "X"
    TICK_CHECKMARK = "\u2713"
    EMPTY = ""

    def __str__(self):
        return self.value


class GenDFColumns(str, Enum):
    TEXT_COL = "text"
    FILENAME_COL = "file_name"
    METADATA_COL = "metadata"
    HASH_COL = "hash"
    IS_VALID_COL = "isValid"
    IS_OCR_COL = "isOCRError"
    TEMPLATE_COL = "template"

    def __str__(self) -> str:
        return str.__str__(self)


class DictKeys(str, Enum):
    PATH_TO_TEMPLATES = "path_to_templates"
    DOCUMENT_TYPES = "document_types"
    FILES = "files"
    FILENAME = "filename"
    HASH = "hash"
    ENTITIES = "entities"
    GENERATION_SETTINGS = "generation_settings"
    NUMBER_TO_GENERATE = "number_to_generate"
    TYPE = "type"
    TEXT = "text"
    PROBABILITY_OF_OCR = "probability_to_generate_OCR_Error_rows"
    MAX_CHARACTERS_TO_CHANGE = "max_chars_to_change"
    TIMESTAMP = "timestamp"
    COORDINATES = "coordinates"
    VALUE = "value"
    NAME = "name"
    N_RECTANGLES = "n_rectangles"
    ENTITIES_LIST = "entities_list"
    IMAGES_LIST_ORDERED = "images_list_ordered"
    PAGE_PATH_LIST = "page_path_list"
    PAGE_PATH_FOLDER = "page_path_folder"
    PAGE_NUMBER = "page_number"
    N_PAGES = "number_of_pages"
    SUBFIELDS = "subfields"
    CHAR_RANGE = "char_range"
    OPTIONS = "options"
    COORDINATE_TEMPLATE_PATH = "coordinate_template_path"
    METADATA = "metadata"
    TEMPLATE = "template"
    FILE_NAME = "file_name"
    IMAGE_LIST = "image_list"
    FILLED_TEMPLATE = "filled_template"
    USED_ENTITY_DICT = "used_entity_dict"
    ID = "id"
    ORIGINAL_DATA = "original_data"
    TEMPLATE_NAME = "template_name"
    UNFILLED_TEMPLATE = "unfilled_template"
    USE_TEMPLATES = "use_templates"

    def __str__(self) -> str:
        return str.__str__(self)


class FileExtensions(str, Enum):
    JSON = ".json"
    TXT = ".txt"
    CSV = ".csv"
    PARQUET = ".parquet"
    YAML = ".yaml"
    PKL = ".pkl"
    PNG = ".png"
    JPG = ".jpg"
    PDF = ".pdf"

    def __str__(self) -> str:
        return str.__str__(self)


class PossibleValuesKeys(str, Enum):
    PODSTAWA_PRAWNA = "podstawa_prawna"
    KONCOWKI_PLN = "koncowki_pln"
    KONCOWKI_EURO = "koncowki_euro"
    FORMA_POMOCY = "forma_pomocy"
    SAMOCHODY = "samochody"
    UBEZPIECZYCIELE = "ubezpieczyciele"
    ORGAN_TOZSAMOSCI = "organ_tozsamosci"
    KM = "km"
    AKCESORIA_SAMOCHODOWE = "akcesoria_samochodowe"
    ELEMENTY_EKSPLOATACYJNE = "elementy_eksploatacyjne"
    STAN_SAMOCHODU = "stan_samochodu"
    RODZAJ_TOZSAMOSCI = "rodzaj_tozsamosci"
    SPOSOB_TRANSAKCJI = "sposob_transakcji"
    WOJEWODZTWO = "wojewodztwo"
    OPIS_CHOROBY = "opis_choroby"
    ROKOWANIE = "rokowanie"
    CHOROBA_PODSTAWOWA = "choroba_podstawowa"
    KODY_ICD10 = "kody_icd10"
    NAZWY_PLACOWEK = "nazwy_placowek"
    WYWIADY_MEDYCZNE = "wywiady_medyczne"
    WYKONANE_BADANIA = "wykonane_badania"
    BADANIA_RTG = "badania_rtg"
    ZASTOSOWANE_LECZENIE = "zastosowane_leczenie"
    ZALECENIA_LEKARSKIE = "zalecenia_lekarskie"
    NAZWA_PLACOWKI = "nazwa_placowki"
    OKOLICA_ZABIEGU = "okolica_zabiegu"
    RODZAJ_ZABIEGU = "rodzaj_zabiegu"
    GRUPA_KRWI = "grupa_krwi"

    def __str__(self) -> str:
        return str.__str__(self)


class DefaultFiles(str, Enum):
    TEMPLATES_JSON = "templates.json"
    USER_CONFIG_YAML = "user_config.yaml"
    ENTITIES_JSON = "entities.json"
    DEFAULT_POSSIBLE_ENTITIES_JSON = "default_possible_entities.json"
    GENERATED_DATASET = "generated_dataset"

    def __str__(self) -> str:
        return str.__str__(self)


class DefaultFolders(str, Enum):
    TXT = "txt"
    SAVE_FOLDER = "output"

    def __str__(self) -> str:
        return str.__str__(self)


class OutputFormats(str, Enum):
    CSV = "csv"
    PARQUET = "parquet"
    TIMESTAMP_FORMAT = "%Y-%m-%d_%H-%M-%S"

    def __str__(self) -> str:
        return str.__str__(self)


class DefaultValues(int, Enum):
    MIN_PRODUCTION_YEAR = 1980
    MAX_PRODUCTION_YEAR = 2022

    def __int__(self) -> int:
        return super().__int__()


class DocumentJsonKeys(str, Enum):
    RAW_DOC_ID = "raw_document_id"
    STATE = "state"
    SOURCE = "source"
    CLASS = "class"
    ENTITIES = "entities"
    NAME = "name"
    VALUE = "value"
    ERROR = "error"
    VALID = "valid"
    DOC_JSON = "doc_json"
    DOC_STATE = "document_state"
    DOC_CLASS = "doc_class"
    REQUIRED = "required"
    PROCESS_STATE_DATA = "process_state_data"
    IS_OUTLIER = "is_outlier"
    PROCESSED_REGIONS = "processed_regions"
    DOC_REGIONS = "document_regions"

    def __str__(self) -> str:
        return str.__str__(self)
