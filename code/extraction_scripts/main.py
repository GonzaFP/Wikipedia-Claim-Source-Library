import argparse
import re

from extraction_scripts.claim_citation_extractor import ClaimCitationExtractor


def main():
    article_title, wiki_lang,revision_id = get_cli_args()
    rev_id = int(revision_id)
    file_name = re.sub(r'[\\/:*?"<>|\s]+', '_', article_title)
    extractor = ClaimCitationExtractor(article_title,rev_id,wiki_lang)
    extractor.export_to_csv(
    f'{file_name}_single_citation_claims.csv',
    f'{file_name}_multiple_citation_claims.csv'
    )

def get_cli_args():
    parser = argparse.ArgumentParser(description='Run the script with title of the article and  wiki lang')
    parser.add_argument("article_title", help="Article title")
    parser.add_argument("wiki_lang", help="wiki language")
    parser.add_argument("revision_id", help="Revision id")
    args = parser.parse_args()
    return [args.article_title,args.wiki_lang,args.revision_id]

if __name__=='__main__':
    main()