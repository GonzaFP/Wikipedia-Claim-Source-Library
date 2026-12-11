from wiki_api.article_content import ArticleContent

# Fetches the rendered HTML of the latest revision with citation markup intact: 
# <sup class="reference"> markers
# in the prose and the <ol class="references"> list with <cite> entries.
# claim verification needs them preserved so that claims can be paired
# with the sources cited for them.

class GetRevisionHtmlWithCitations:
    def __init__(self,article_title,wiki_lang='en'):
        self.article_title = article_title
        self.wiki_lang = wiki_lang
        self.article_content = ArticleContent(self.article_title,self.wiki_lang)
        self.rev_id = None
        self.timestamp = None
        self.html = None
        self._generate_html()

    # private methods

    def _generate_html(self):
        revision = self.article_content.latest_revision()
        if not revision:
            return
        self.rev_id = revision.get('rev_id')
        self.timestamp = revision.get('timestamp')
        self.html = self._fetch_revision_html(self.rev_id)

    def _fetch_revision_html(self,rev_id):
        result = self.article_content.revision_html(rev_id)
        return result.get('html')



