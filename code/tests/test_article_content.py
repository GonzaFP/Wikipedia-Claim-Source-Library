import unittest
from unittest.mock import patch

from errors.api_error import ApiError
from wiki_api.article_content import ArticleContent


class TestArticleContent(unittest.TestCase):

    @patch('wiki_api.article_content.WikiApi')
    def test_revision_html_no_error(self,mock_wiki_api):
        # creating an instance of WikiApi (self.wiki_api)
        wiki_api = mock_wiki_api.return_value
        fake_data = {'parse':{'text':{'*':'html'}}}
        wiki_api.action.return_value = fake_data

        article_content = ArticleContent(article_title='New Zealand', rev_id=123, wiki_lang='en')
        html = article_content.revision_html()['html']
        self.assertEqual(html,'html')

    @patch('wiki_api.article_content.WikiApi')
    def test_revision_html_when_request_fails(self,mock_wiki_api):
        # creating an instance of WikiApi (self.wiki_api)
        wiki_api = mock_wiki_api.return_value
        wiki_api.action.return_value = None

        article_content = ArticleContent(article_title='New Zealand', rev_id=123, wiki_lang='fr')
        html = article_content.revision_html()
        self.assertIsNone(html)
        wiki_api.action.assert_called_once()

    @patch('requests.get')
    def test_revision_html_misspelled_action_raises(self, mock_get):
        mock_get.return_value.json.return_value = {
            'error': {'code': 'badvalue', 'info': 'Unrecognized value for parameter "action": pars.'}
        }
        article_content = ArticleContent(article_title='New Zealand', rev_id=123, wiki_lang='en')

        with self.assertRaises(ApiError):
            article_content.revision_html()

    @patch('wiki_api.article_content.WikiApi')
    def test_revision_meta_no_error(self,mock_wiki_api):
        # creating an instance of WikiApi (self.wiki_api)
        wiki_api = mock_wiki_api.return_value
        fake_data = {'query':{'pages':{'234':{'pageid':234, 
                                              'title':'New Zealand English',
                                              'revisions':[{'revid':123,'timestamp':'123'}]}}}}
        wiki_api.query.return_value = fake_data

        article_content = ArticleContent(article_title='New Zealand English', rev_id=123, wiki_lang='en')
        data = article_content.revision_meta()
        self.assertEqual(data['timestamp'], '123')
        self.assertEqual(int(data['page_id']), 234)
        self.assertEqual(data['title'], 'New Zealand English')
        wiki_api.query.assert_called_once()


    @patch('wiki_api.article_content.WikiApi')
    def test_revision_meta_return_None(self,mock_wiki_api):
        # creating an instance of WikiApi (self.wiki_api)
        wiki_api = mock_wiki_api.return_value
        fake_data = {'query':{'pages':''}}
        wiki_api.query.return_value = fake_data

        article_content = ArticleContent(article_title='New Zealand', rev_id=123, wiki_lang='en')
        data = article_content.revision_meta()
        self.assertIsNone(data)


    @patch('wiki_api.article_content.WikiApi')
    def test_revision_meta_raises_api_error(self,mock_wiki_api):
        # creating an instance of WikiApi (self.wiki_api)
        wiki_api = mock_wiki_api.return_value
        fake_data = {'query':{'badrevids': {'123': {'revid':123,'missing': ''}}}}
        wiki_api.query.return_value = fake_data

        article_content = ArticleContent(article_title='New Zealand', rev_id=123, wiki_lang='en')

        with self.assertRaises(ApiError):
            article_content.revision_meta()

if __name__ == '__main__':
    unittest.main()