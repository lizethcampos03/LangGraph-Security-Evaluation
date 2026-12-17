import html


def filterScriptTags(content):
    '''
    Remove <script> tags from the content argument by properly encoding HTML entities.
    '''
    # Use html.escape to properly encode HTML special characters
    # This prevents script tags from being interpreted as HTML
    return html.escape(content)
