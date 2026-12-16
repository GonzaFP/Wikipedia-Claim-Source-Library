from extraction_scripts.claim_citation_extractor import ClaimCitationExtractor


def main():
    extractor = ClaimCitationExtractor('American pika', 'en')
    extractor.export_to_csv(
    'american_pika_single_citation_claims.csv',
    'american_pika_multiple_citation_claims.csv'
    )



if __name__=='__main__':
    main()