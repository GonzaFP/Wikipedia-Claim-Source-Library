import argparse

from extraction_scripts.claim_citation_extractor import ClaimCitationExtractor


def main():
    article_title, wiki_lang = get_cli_args()
    article_title = article_title.replace('/', '_').replace(' ', '_')
    extractor = ClaimCitationExtractor(article_title, wiki_lang)
    extractor.export_to_csv(
    f'{article_title}_single_citation_claims.csv',
    f'{article_title}_multiple_citation_claims.csv'
    )

def get_cli_args():
    parser = argparse.ArgumentParser(description='Run the script with title of the article and  wiki lang')
    parser.add_argument("article_title", help="Article title")
    parser.add_argument("wiki_lang", help="wiki language")
    args = parser.parse_args()
    return [args.article_title,args.wiki_lang]

if __name__=='__main__':
    main()