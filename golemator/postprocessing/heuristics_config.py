STANDARD_DATE_FORMAT = "%d-%m-%Y"

ALLOWED_MONEY_FORMATS = [
    "xx.xx",
    "xx,xx",
    "xx,xxx.xx",
    "xx.xxx,xx",
    "xx,xxx,xxx.xx",
]


EURO_PLN_SUFFICES = [
    "euro",
    "eur",
    "pln",
    "zlotych",
    "złotych",
    "złotego",
    "zlotego",
    "złotych",
    "zlotych",
    "złoty",
    "zloty",
    "złote",
    "zł",
    "zl",
]

ALLOWED_DATE_FORMATS = [
    "%d-%m-%Y",
    "%d.%m.%Y",
    "%d/%m/%Y",
    "%d%m%Y",
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%Y.%m.%d",
    "%Y%m%d",
]

VALID_COMPANY_SUFFIXES = [
    # Polish suffixes
    "s.c.",
    "s. c.",
    "sp. z o.o.",
    "sp. z.o.o.",
    "S.A.",
    "S. A.",
    "sp.k.",
    "sp. k.",
    "sp.j.",
    "sp. j.",
    "sp.p.",
    "sp. p.",
    "sp.k.a.",
    "sp. k.a.",
    "sp. k. a.",
    "sp.k. a.",
    # International suffixes
    "LLC",
    "Inc.",
    "Ltd.",
    "PLC",
    "GmbH",
    "AG",
    "SARL",
    "Oy",
    "AS",
    "AB",
    "NV",
    "BV",
    "S.à r.l.",
    "K.K.",
    "Pte. Ltd.",
]

DIGITS = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9"}
COMMAS = {",", "."}

COMMON_COMPANY_SUFFIX_MISTAKE_MAPPING = {
    "Sp. zo.o.": "Sp. z o.o.",
    "Sp. zo.o": "Sp. z o.o.",
    "Sp. z o. a.": "Sp. z o.o.",
    "z o. a": "z o.o.",
}

INVALID_HYPHENS = ["- ", " -"]


DATE_FORMAT_REGEX = {
    "%d-%m-%Y": r"^\d{2}-\d{2}-\d{4}$",
    "%d.%m.%Y": r"^\d{2}\.\d{2}\.\d{4}$",
    "%d/%m/%Y": r"^\d{2}/\d{2}/\d{4}$",
    "%d%m%Y": r"^\d{2}\d{2}\d{4}$",
    "%Y-%m-%d": r"^\d{4}-\d{2}-\d{2}$",
    "%Y/%m/%d": r"^\d{4}/\d{2}/\d{2}$",
    "%Y.%m.%d": r"^\d{4}\.\d{2}\.\d{2}$",
    "%Y%m%d": r"^\d{4}\d{2}\d{2}$",
}
