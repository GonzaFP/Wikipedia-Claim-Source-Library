from wiki_api.article_content import ArticleContent

# Fetches the rendered HTML of the latest revision with citation markup intact: 
# <sup class="reference"> markers
# in the prose and the <ol class="references"> list with <cite> entries.
# claim verification needs them preserved so that claims can be paired
# with the sources cited for them.

class GetRevisionHtmlWithCitations:
    def __init__(self,article_title,rev_id,wiki_lang):
        self.article_title = article_title
        self.wiki_lang = wiki_lang
        self.rev_id = rev_id
        self.article_content = ArticleContent(self.article_title,self.rev_id,self.wiki_lang)
        self.timestamp = None
        self.html = None
        self._generate_html()

    # private methods

    def _generate_html(self):
        result = self.article_content.revision_html()
        self.html = result.get('html')
