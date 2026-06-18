from knowledge import search_knowledge
from repo_search import search_repo


def search_everything(query):

    result = {}

    result["sectoolset"] = search_knowledge(query)

    result["repos"] = search_repo(query)

    return result
