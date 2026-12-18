from errors.api_error import ApiError
from wiki_api.wiki_api import WikiApi


# communicates with the MediaWiki API to 
# retrieve information about Wikipedia articles and their revisions.
# Moves raw query logic into named methods to hide implementation details.
class ArticleContent:
    # API-level errors (bad params, missing/suppressed content) should surface
    # to the caller; transient transport errors (429 rate-limits, timeouts,
    # connection failures) are retried with backoff
    @staticmethod
    def BUBBLE_API_ERRORS(e):
        return isinstance(e, ApiError)

    def __init__(self,article_title,wiki_lang):
        self.wiki_lang = wiki_lang
        self.article_title = article_title
        self.wiki_api = WikiApi(self.wiki_lang)
        self.headers = {
                    "User-Agent": "ClaimSourceLibrary/1.0 (example@email.com)"
                    }
        

    # ---- Revision Metadata ----

    # Returns the latest revision ID for the article +title+, page_id and its timestamp.
    def latest_revision(self):
        params = {
        'action': 'query',
        "format": "json",
        'prop': 'revisions',
        'titles': self.article_title,
        "rvprop": "ids|timestamp"
        }

        try:
            data = self.wiki_api.query(params,self.headers)
            page = data.get('query',{}).get('pages')
            page_id = list(page.keys())[0]
            revision = page[page_id]['revisions'][0]
            return {'rev_id':revision['revid'], 'timestamp':revision['timestamp'], 'page_id':page_id}
        except Exception as e:
            return None

    # ---- Rendered HTML ----

    # Returns HTML rendering and metadata for a specific revision.
    # Returns a dict: { html:,}
    def revision_html(self,rev_id):
        params = { "action": "parse", "format": "json",'oldid': rev_id}
        data = self.wiki_api.action(params, self.headers, ArticleContent.BUBBLE_API_ERRORS)
        if data is None:
            return {}
        return {
            'html': data.get('parse').get('text').get('*')
            }