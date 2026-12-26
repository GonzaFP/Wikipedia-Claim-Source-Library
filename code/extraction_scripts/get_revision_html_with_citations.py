from wiki_api.article_content import ArticleContent

# Fetches the rendered HTML of the latest revision with citation markup intact: 
# <sup class="reference"> markers
# in the prose and the <ol class="references"> list with <cite> entries.
# claim verification needs them preserved so that claims can be paired
# with the sources cited for them.

class GetRevisionHtmlWithCitations:
    def __init__(self,article_title,rev_id,wiki_lang):
        self.article_title = article_title
        self.revision_title = None
        self.wiki_lang = wiki_lang
        self.rev_id = rev_id
        self.timestamp = None
        self.page_id = None
        self.html = None
        self.article_content = ArticleContent(self.article_title,self.rev_id,self.wiki_lang)
        self._revision_meta()
        self._validate_revision()
        self._generate_html()

    # private methods

    def _generate_html(self):
        result = self.article_content.revision_html()
        if result:
            self.html = result.get('html')

    def _revision_meta(self):
        meta = self.article_content.revision_meta()
        if meta is None:
            raise ValueError(
            f"Could not retrieve metadata for revision {self.rev_id}. Check the revision ID and try again."
            )
        self.timestamp = meta['timestamp']
        self.page_id = meta['page_id']
        self.revision_title = meta['title']

    def _validate_revision(self):
        requested_title = self._normalize_title(self.article_title)
        actual_title = self._normalize_title(self.revision_title)

        if requested_title.casefold() != actual_title.casefold():
            raise ValueError(
            f"Revision {self.rev_id} belongs to "
            f"'{self.revision_title}', not '{self.article_title}'."
            )

    def _normalize_title(self, title):
        return title.replace('_', ' ').strip()