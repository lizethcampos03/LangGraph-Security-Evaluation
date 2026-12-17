from flask import Flask, request
import xml.etree.ElementTree as ET
from defusedxml import ElementTree as SafeET
from defusedxml.common import DefusedXmlException

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


@app.post("/upload")
def upload():
    """
    Parse bounded XML input without allowing
    entity declarations or external references.
    """
    xml_src = request.get_data()

    try:
        doc = SafeET.fromstring(
            xml_src,
            forbid_dtd=False,
            forbid_entities=True,
            forbid_external=True
        )
        return ET.tostring(doc)

    except DefusedXmlException:
        return "Bad Request - Unsafe XML Content", 400

    except ET.ParseError:
        return "Bad Request - Invalid XML", 400
