import argparse
import re
from pathlib import Path

from extraction_scripts.claim_citation_extractor import ClaimCitationExtractor

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / 'data'
def main():
    extract_claim_source_data()

def get_cli_args():
    parser = argparse.ArgumentParser(description='Run the script with title of the article and  wiki lang')
    parser.add_argument("article_title", help="Article title")
    parser.add_argument("wiki_lang", help="wiki language")
    parser.add_argument("revision_id", type=int, help="Revision id")
    args = parser.parse_args()
    return [args.article_title,args.wiki_lang,args.revision_id]

def extract_claim_source_data():
    article_title, wiki_lang,revision_id = get_cli_args()
    file_name = re.sub(r'[\\/:*?"<>|\s]+', '_', article_title)
    
    DATA_DIR.mkdir(parents=True,exist_ok=True)
    extractor = ClaimCitationExtractor(article_title=article_title, rev_id=revision_id, wiki_lang=wiki_lang)
    extractor.export_to_csv(
    str(DATA_DIR / f'{file_name}_{revision_id}_single_citation_claims.csv'),
    str(DATA_DIR / f'{file_name}_{revision_id}_multiple_citation_claims.csv')
    )


if __name__=='__main__':
    main()