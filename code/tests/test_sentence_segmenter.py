
import unittest
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup
from extraction_scripts.claim_citation_extractor import SentenceSegmenter


def ref(note_id):
    return f'<sup class="reference"><a href="#{note_id}">[1]</a></sup>'


class SentenceSegmenterTests(unittest.TestCase):

    def segments(self, html):
        paragraph = BeautifulSoup(f'<p>{html}</p>', 'html.parser').select_one('p')
        return SentenceSegmenter(paragraph,'en').segments()

    def test_sentences_without_references(self):
        self.assertEqual(self.segments('Pikas are small. They eat grass.'), [
            {'sentence': 'Pikas are small.', 'ref_ids': []},
            {'sentence': 'They eat grass.', 'ref_ids': []},
        ])

    def test_reference_after_full_stop_belongs_to_sentence_before_it(self):
        html = f'They eat grass.{ref("cite_note-6")} They live in mountains.'
        self.assertEqual(self.segments(html), [
            {'sentence': 'They eat grass.', 'ref_ids': ['cite_note-6']},
            {'sentence': 'They live in mountains.', 'ref_ids': []},
        ])

    def test_several_references_after_full_stop(self):
        html = f'They eat grass.{ref("cite_note-6")}{ref("cite_note-7")} They live in mountains.'
        self.assertEqual(self.segments(html), [
            {'sentence': 'They eat grass.', 'ref_ids': ['cite_note-6', 'cite_note-7']},
            {'sentence': 'They live in mountains.', 'ref_ids': []},
        ])

    def test_references_in_the_middle_and_at_the_end(self):
        html = f'They eat grass,{ref("cite_note-1")} herbs and moss.{ref("cite_note-2")}'
        self.assertEqual(self.segments(html), [
            {'sentence': 'They eat grass, herbs and moss.', 'ref_ids': ['cite_note-1', 'cite_note-2']},
        ])

    def test_ignores_sup_that_is_not_a_citation(self):
        html = f'They eat grass.{ref("other_link")} They live in mountains.'
        self.assertEqual(self.segments(html), [
            {'sentence': 'They eat grass.', 'ref_ids': []},
            {'sentence': 'They live in mountains.', 'ref_ids': []},
        ])

    def test_does_not_split_on_abbreviation_or_decimal(self):
        html = 'The pika (O. princeps) weighs 170.5 grams.'
        self.assertEqual(self.segments(html), [{'sentence': html, 'ref_ids': []}])

    def test_empty_paragraph(self):
        self.assertEqual(self.segments(''), [])