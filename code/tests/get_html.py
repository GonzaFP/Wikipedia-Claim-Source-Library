import sys
from pathlib import Path

from extraction_scripts.get_revision_html_with_citations import (
    GetRevisionHtmlWithCitations,
)

FIXTURES = Path(__file__).parent / 'fixtures'
# for purposes of testing
# Instead of copying an article's html from the browser's inspector, 
# This code to downloads the exact revision once and writes it to a file.
# Run it once from the top folder
# python code/tests/get_html.py "American pika" en 1389932614

def main():
    title, wiki_lang, rev_id = sys.argv[1], sys.argv[2], int(sys.argv[3])
    revision = GetRevisionHtmlWithCitations(article_title=title, rev_id=rev_id, wiki_lang=wiki_lang)


    FIXTURES.mkdir(exist_ok=True)
    name = f"{wiki_lang}_{title.replace(' ', '_')}_{rev_id}.html"
    (FIXTURES / name).write_text(revision.html, encoding='utf-8')


if __name__ == '__main__':
    main()