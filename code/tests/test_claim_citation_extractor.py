import csv
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import call, patch

from extraction_scripts.claim_citation_extractor import ClaimCitationExtractor

PATCH_TARGET = 'extraction_scripts.claim_citation_extractor.GetRevisionHtmlWithCitations'
class TestClaimCitationExtractor(unittest.TestCase):
    def load_fixture(self,name):
        FIXTURES = Path(__file__).parent / 'fixtures'
        return (FIXTURES / name).read_text(encoding='utf-8')

    def read_csv(self, path):
        with open(path, newline='', encoding='utf-8-sig') as f:
            return list(csv.DictReader(f))


    @patch(PATCH_TARGET)
    def test__extract_html(self,mock_get_revision):

        get_revision = mock_get_revision.return_value
        get_revision.html = self.load_fixture('en_American_pika_1389932614.html')
        get_revision.timestamp = '2026-01-01T00:00:00Z'
        get_revision.page_id = 12345
        extractor = ClaimCitationExtractor(article_title='American pika', rev_id=1389932614, wiki_lang='en')

        self.assertEqual(extractor.timestamp,'2026-01-01T00:00:00Z')
        self.assertEqual(extractor.page_id,12345)

        # check that the html was parsed
        paragraph = extractor.article_html.select_one('p')
        self.assertIsNotNone(paragraph)
        self.assertEqual(paragraph.get_text(strip=True), "testing123")

    @patch(PATCH_TARGET)
    def test__extract_html_raises_ValueError_when_no_html(self, mock_get_revision):
        get_revision = mock_get_revision.return_value
        get_revision.html = None

        with self.assertRaises(ValueError) as msg:
            ClaimCitationExtractor(article_title='New Zealand English', rev_id=123, wiki_lang='en')

        message = str(msg.exception)
        self.assertIn('New Zealand English', message)
        self.assertIn('en', message)

    @patch(PATCH_TARGET)
    def test__extract_citations(self,mock_get_revision):
        get_revision = mock_get_revision.return_value
        get_revision.html = self.load_fixture('en_American_pika_1389932614.html')

        extractor = ClaimCitationExtractor(article_title='American pika', rev_id=1389932614, wiki_lang='en')

        citations = {citation.ref_id: citation for citation in extractor.citations}
        citation = citations['cite_note-Richardson-10']

        self.assertIn('Richardson, John (1829). Fauna Boreali-Americana', citation.cite_text)
        self.assertEqual(citation.urls, ['https://archive.org/stream/faunaborealiamer01rich#page/n323/mode/2up/search/princeps'])
    
        self.assertEqual(citation.archive_urls,[])
        self.assertFalse(citation.unresolved)

        # <style> tags were removed
        self.assertNotIn('<style', citation.cite_html)
        self.assertEqual(len(extractor.citations),42)



    @patch(PATCH_TARGET)
    def test__extract_citations_no_references(self, mock_get_revision):
        get_revision = mock_get_revision.return_value
        get_revision.html = "<p>Html with no citations</p>"

        extractor = ClaimCitationExtractor(article_title='American pika', rev_id=1389932614, wiki_lang='en')
        self.assertEqual(extractor.citations,[])

    @patch(PATCH_TARGET)
    def test__extract_claims_removes_non_prose(self,mock_get_revision):
        get_revision = mock_get_revision.return_value
        get_revision.html = self.load_fixture('en_American_pika_1389932614.html')

        extractor = ClaimCitationExtractor(article_title='American pika', rev_id=1389932614, wiki_lang='en')

        elements = extractor.article_html.select('table, figure, ol.references')
        self.assertEqual(len(elements),0)

    @patch(PATCH_TARGET)
    def test__extract_claims_updates_paragraphs_list(self,mock_get_revision):
        get_revision = mock_get_revision.return_value
        get_revision.html = self.load_fixture('en_American_pika_1389932614.html')

        extractor = ClaimCitationExtractor(article_title='American pika', rev_id=1389932614, wiki_lang='en')

        sentences = []
        for items in extractor.paragraphs:
            for item in items:
                sentences.append(item['sentence'])
    
        self.assertIn(
            'American pikas use two foraging strategies: direct consumption of food (feeding) '
            'and caching vegetation in "haypiles" for winter use (haying).',
            sentences
        )


    @patch(PATCH_TARGET)
    def test__extract_claims_updates_claims_list(self,mock_get_revision):
        get_revision = mock_get_revision.return_value
        get_revision.html = self.load_fixture('en_American_pika_1389932614.html')

        extractor = ClaimCitationExtractor(article_title='American pika', rev_id=1389932614, wiki_lang='en')

        sentence = (
                    'It is native to the mountainous regions of western North America, '
                    'typically inhabiting rocky slopes and talus fields '
                    'at or above the tree line.'
                )

        context = (
                    'The American pika (Ochotona princeps) is a small, '
                    'herbivorous mammal of the family Ochotonidae, closely related to '
                    'rabbits and hares (order Lagomorpha). It is native to the mountainous regions '
                    'of western North America, typically inhabiting rocky slopes and talus '
                    'fields at or above the tree line.'
                )

        matched_claims = [claim for claim in extractor.claims if claim.sentence == sentence]
        self.assertEqual(len(matched_claims), 1)

        claim = matched_claims[0]
        self.assertEqual(claim.ref_ids, ['cite_note-6'])
        self.assertEqual(claim.context, context)


    @patch(PATCH_TARGET)
    def test__extract_claims_with_multiple_citations(self,mock_get_revision):
        get_revision = mock_get_revision.return_value
        get_revision.html = self.load_fixture('en_American_pika_1389932614.html')

        extractor = ClaimCitationExtractor(article_title='American pika', rev_id=1389932614, wiki_lang='en')

        sentence = (
                    'American pikas primarily inhabit scree and talus fields, '
                    'often surrounded by alpine vegetation, and are also '
                    'found in piles of broken rock.'
                )

        matched_claims = [claim for claim in extractor.claims if claim.sentence == sentence]
        self.assertEqual(len(matched_claims), 1)

        claim_ref_ids = matched_claims[0].ref_ids

        self.assertCountEqual(claim_ref_ids, ['cite_note-Smith-13', 'cite_note-Hafner1993-14'])

    @patch(PATCH_TARGET)
    def test__extract_claims_skips_sentences_with_no_citations(self,mock_get_revision):
        get_revision = mock_get_revision.return_value
        get_revision.html = self.load_fixture('en_American_pika_1389932614.html')

        extractor = ClaimCitationExtractor(article_title='American pika', rev_id=1389932614, wiki_lang='en')
        sentence = (
                'Predators of the American pika include eagles, hawks, coyotes, '
                'bobcats, foxes, and weasels.'
            )

        all_sentences = [item['sentence'] for paragraph in extractor.paragraphs for item in paragraph]
        claim_sentences = [claim.sentence for claim in extractor.claims]
        self.assertIn(sentence, all_sentences)
        self.assertNotIn(sentence, claim_sentences)

    @patch(PATCH_TARGET)
    def test_export_to_csv(self,mock_get_revision):
        mock_get_revision.return_value.html = '<p></p>'
        extractor = ClaimCitationExtractor(article_title='Test', rev_id=1, wiki_lang='en')

        extractor.citations = [
            SimpleNamespace(ref_id='ref-1', cite_text='Book A',
                            urls=['https://a.com', 'https://a2.com'],
                            archive_urls=['https://web.archive.org/a']),
            SimpleNamespace(ref_id='ref-2', cite_text='Book B', urls=[], archive_urls=[]),
        ]
        extractor.claims = [
            SimpleNamespace(sentence='One source.', context='Context 1', ref_ids=['ref-1']),
            SimpleNamespace(sentence='Two sources.', context='Context 2', ref_ids=['ref-1', 'ref-2']),
        ]

        with tempfile.TemporaryDirectory() as folder:
            single_path = Path(folder) / 'single.csv'
            multiple_path = Path(folder) / 'multiple.csv'
            extractor.export_to_csv(single_path, multiple_path)
            single_rows = self.read_csv(single_path)
            multiple_rows = self.read_csv(multiple_path)

        self.assertEqual(single_rows, [{
            'claim_id': '1',
            'claim': 'One source.',
            'context': 'Context 1',
            'cited_source': 'Book A',
            'source_url': 'https://a.com | https://a2.com',
            'archive_url': 'https://web.archive.org/a',
        }])

        self.assertEqual(len(multiple_rows), 2)
        self.assertEqual([row['claim_id'] for row in multiple_rows], ['2', '2'])
        self.assertEqual([row['cited_source'] for row in multiple_rows], ['Book A', 'Book B'])
        self.assertEqual(multiple_rows[1]['source_url'], '')


if __name__ == '__main__':
    unittest.main()