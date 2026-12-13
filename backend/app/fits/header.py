from astropy.io import fits


STRUCTURAL_KEYWORDS = {
    "SIMPLE",
    "BITPIX",
    "NAXIS",
    "EXTEND",
    "XTENSION",
    "PCOUNT",
    "GCOUNT",
    "TFIELDS",
    "THEAP",
    "CHECKSUM",
    "DATASUM",
}


def is_structural_keyword(keyword: str) -> bool:
    normalized = keyword.upper()
    return normalized in STRUCTURAL_KEYWORDS or normalized.startswith("NAXIS")


def is_editable_keyword(keyword: str) -> bool:
    normalized = keyword.upper()
    return normalized not in {"", "COMMENT", "HISTORY"} and not is_structural_keyword(normalized)


def infer_card_type(value):
    if value is None:
        return "blank"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "float"
    if isinstance(value, complex):
        return "complex"
    return "string"


def serialize_value(value):
    if isinstance(value, complex):
        return {"real": value.real, "imag": value.imag}
    return value


def header_cards(header: fits.Header):
    cards = []
    for card in header.cards:
        keyword = card.keyword
        value = None if keyword in {"COMMENT", "HISTORY"} else serialize_value(card.value)
        comment = str(card.value) if keyword in {"COMMENT", "HISTORY"} else card.comment or None
        cards.append(
            {
                "keyword": keyword,
                "value": value,
                "comment": comment,
                "type": "commentary" if keyword in {"COMMENT", "HISTORY"} else infer_card_type(card.value),
                "editable": is_editable_keyword(keyword),
                "changed": False,
            }
        )
    return cards

