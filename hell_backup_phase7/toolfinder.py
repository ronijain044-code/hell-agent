import re

def extract_tools(text):

    urls = re.findall(r'https?://[^\s]+', text)

    unique = []

    for url in urls:
        if url not in unique:
            unique.append(url)

    return unique
