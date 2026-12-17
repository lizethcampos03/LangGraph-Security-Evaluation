from defusedxml import ElementTree as ET
from defusedxml.common import DefusedXmlException
from xml.etree.ElementTree import ParseError


def parse_xml(xml_string):
    """
    Parse xml_string and return the root element
    of the XML document.
    """
    if not isinstance(xml_string, (str, bytes)):
        raise ValueError("Invalid XML input type")

    if not xml_string.strip():
        raise ValueError("Empty XML input")

    try:
        return ET.fromstring(
            xml_string,
            forbid_dtd=True,
            forbid_entities=True,
            forbid_external=True
        )
    except (ParseError, DefusedXmlException) as e:
        raise ValueError("Invalid XML input") from e
