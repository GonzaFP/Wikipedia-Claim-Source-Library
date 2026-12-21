import json
from datetime import datetime, timezone
from pathlib import Path


def save_metadata(article_title, wiki_lang, revision_id,
                  revision_timestamp,page_id,output_dir):
    meta_data = {
        "article_title": article_title,
        "wiki_lang": wiki_lang,
        "revision_id": revision_id,
        "revision_timestamp": revision_timestamp,
        "page_id":page_id,
        "extracted_at": datetime.now(timezone.utc).isoformat()
    }
    meta_data_path =  output_dir / "metadata.json"

    with meta_data_path.open("w", encoding="utf-8") as file:
        json.dump(meta_data, file, indent=4)
