import unittest
from unittest.mock import patch

from errors.api_error import ApiError
from extraction_scripts.get_revision_html_with_citations import (
    GetRevisionHtmlWithCitations,
)

PATCH_TARGET = 'extraction_scripts.get_revision_html_with_citations.ArticleContent'
class TestGetRevisionHtmlWithCitations(unittest.TestCase):
    @patch(PATCH_TARGET)
    def test__revision_meta_no_error(self,mock_article_content):
        # creating an instance of Article (self.article_content)
        article_content = mock_article_content.return_value
        fake_data = {
                'timestamp':'12-03-2002',
                'page_id':12345,
                'title': 'New Zealand'
            }
        article_content.revision_meta.return_value = fake_data

        revision = GetRevisionHtmlWithCitations(article_title='New Zealand', rev_id=123, wiki_lang='en')
        self.assertEqual(revision.timestamp,'12-03-2002')
        self.assertEqual(revision.page_id, 12345)
        self.assertEqual(revision.revision_title, 'New Zealand')

    @patch(PATCH_TARGET)
    def test__revision_meta_raises_error(self,mock_article_content):
        # creating an instance of WikiApi (self.article_content)
        article_content = mock_article_content.return_value

        article_content.revision_meta.return_value = None


        with self.assertRaises(ValueError):
            GetRevisionHtmlWithCitations(article_title='New Zealand', rev_id=123, wiki_lang='en')


    @patch(PATCH_TARGET)
    def test__validate_revision_accepts_underscores_as_spaces(self,mock_article_content):
        article_content = mock_article_content.return_value
        article_content.revision_meta.return_value = {'timestamp':'24-12-2022', 'page_id':1234, 'title': 'New_Zealand_English'}
        GetRevisionHtmlWithCitations(article_title='New Zealand English', rev_id=123, wiki_lang='en')

    @patch(PATCH_TARGET)
    def test__validate_revision_rejects_different_titles(self,mock_article_content):
        article_content = mock_article_content.return_value
        article_content.revision_meta.return_value = {'timestamp':'24-12-2022', 'page_id':1234, 'title': 'American pika'}

        with self.assertRaises(ValueError) as msg:
            GetRevisionHtmlWithCitations(article_title='New Zealand English', rev_id=123, wiki_lang='en')

        message = str(msg.exception)
        self.assertIn('American pika', message)
        self.assertIn('New Zealand English', message)

    @patch(PATCH_TARGET)
    def test__validate_revision_ignores_case_and_spaces(self, mock_article_content):
        article_content = mock_article_content.return_value
        article_content.revision_meta.return_value = {
            'timestamp': '24-12-2022', 'page_id': 1234, 'title': 'new zealand english'}

        GetRevisionHtmlWithCitations(article_title='  New Zealand English ', rev_id=123, wiki_lang='en')


    @patch(PATCH_TARGET)
    def test__generate_html_sets_correct_html(self,mock_article_content):
        article_content = mock_article_content.return_value
        article_content.revision_html.return_value = {'html':'<p>This is html</p>'}
        article_content.revision_meta.return_value ={
                'timestamp':'12-03-2002',
                'page_id':12345,
                'title': 'New Zealand English'
            }
        revision = GetRevisionHtmlWithCitations(article_title=' New Zealand English', rev_id=123, wiki_lang='en')
        self.assertEqual(revision.html,'<p>This is html</p>')


    @patch(PATCH_TARGET)
    def test__generate_html_sets_None(self,mock_article_content):
        article_content = mock_article_content.return_value
        article_content.revision_html.return_value = None
        article_content.revision_meta.return_value ={
                'timestamp':'12-03-2002',
                'page_id':12345,
                'title': 'New Zealand English'
            }
        revision = GetRevisionHtmlWithCitations(article_title=' New Zealand English', rev_id=123, wiki_lang='en')
        self.assertIsNone(revision.html)

if __name__ == '__main__':
    unittest.main()

