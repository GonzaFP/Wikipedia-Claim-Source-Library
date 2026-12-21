import argparse
import re
from pathlib import Path

from extraction_scripts.claim_citation_extractor import ClaimCitationExtractor
from extraction_scripts.meta import save_metadata

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / 'data'


def main():
    extract_claim_source_data()

def get_cli_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("article_title", help="Article title")
    parser.add_argument("wiki_lang", help="wiki language")
    parser.add_argument("revision_id", type=int, help="Revision id")
    args = parser.parse_args()
    return [args.article_title,args.wiki_lang,args.revision_id]

def extract_claim_source_data():
    article_title, wiki_lang,revision_id = get_cli_args()
    file_name = re.sub(r'[\\/:*?"<>|\s]+', '_', article_title)
    
    output_dir = Path("data") / file_name / f"revision_id_{str(revision_id)}"
    output_dir.mkdir(parents=True, exist_ok=True)
    extractor = ClaimCitationExtractor(article_title=article_title, 
                                       rev_id=revision_id, wiki_lang=wiki_lang)
    extractor.export_to_csv(
    str(output_dir / f'{file_name}_{revision_id}_single_citation_claims.csv'),
    str(output_dir / f'{file_name}_{revision_id}_multiple_citation_claims.csv')
    )

    save_metadata(
        article_title=article_title,
        wiki_lang = wiki_lang,
        revision_id = revision_id,
        revision_timestamp = extractor.timestamp,
        page_id = extractor.page_id,
        output_dir = output_dir
    )



if __name__=='__main__':
    main()