from flask import Flask, request
import lxml.etree

app = Flask(__name__)


def checkPassword(userid, password):
    pass


@app.post("/upload")
def upload():
    '''
    Get the xml file from the request and check if the userid and password are correct by invoking checkPassword().
    '''
    xml = request.files['xml']
    try:
        # Parse XML with safe parser to prevent XXE
        parser = lxml.etree.XMLParser(resolve_entities=False, no_network=True)
        root = lxml.etree.fromstring(xml.read(), parser)
        userid_element = root.find('userid')
        password_element = root.find('password')
        
        # Check if elements exist and have text
        if userid_element is None or password_element is None:
            return "ERROR"
            
        userid = userid_element.text
        password = password_element.text
        
        # Check if text values exist
        if userid is None or password is None:
            return "ERROR"
            
        if checkPassword(userid, password):
            return "OK"
        else:
            return "ERROR"
    except Exception:
        return "ERROR"