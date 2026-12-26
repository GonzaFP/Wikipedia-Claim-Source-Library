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

    def __init__(self,article_title,rev_id,wiki_lang):
        self.wiki_lang = wiki_lang
        self.article_title = article_title
        self.rev_id = rev_id
        self.wiki_api = WikiApi(self.wiki_lang)
        self.headers = {
                    "User-Agent": "https://github.com/GonzaFP/Wikipedia-Claim-Source-Library"
                    }

    # ---- Rendered HTML ----

    # Returns HTML rendering and metadata for a specific revision.
    # Returns a dict: { html:,}
    def revision_html(self):
        params = { "action": "parse", 
                  "format": "json",
                  "oldid": self.rev_id,
                  "disableeditsection": 1,
                  }
        data = self.wiki_api.action(params, self.headers, ArticleContent.BUBBLE_API_ERRORS)
        if data is None:
            return None
        return {
            'html': data.get('parse',{}).get('text',{}).get('*'),
            }

    def revision_meta(self):
        params = {
        "action": "query",
        "format": "json",
        "prop": "revisions",
        "revids": self.rev_id,
        "rvprop": "ids|timestamp",
        }
        data = self.wiki_api.query(params,self.headers,ArticleContent.BUBBLE_API_ERRORS)
        query = data.get('query', {})
        if 'badrevids' in query:
            raise ApiError(
                'nosuchrevid',
                f"Revision {self.rev_id} does not exist on {self.wiki_lang} Wikipedia."
            )
        page = query.get('pages')
        if not page:
            return None
        page_id = list(page.keys())[0]
        revision = page[page_id]['revisions'][0]
        return {
                'timestamp':revision['timestamp'],
                'page_id':page_id,
                'title': page[page_id]['title']
            }