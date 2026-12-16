import re
from dataclasses import dataclass


# One entry from a revision's reference list.
# - ref_id: the reference-list id, eg 'cite_note-Smith-1'
# - cite_html: the inner HTML of the <cite> element (or the full
#   reference text when there is no <cite>)
# - cite_text: plain text of the reference
# - urls: external source URLs from the reference
# - archive_urls: web.archive.org URLs, kept separate so a fetcher
#   can fall back to them when the primary URL is inaccessible
# - unresolved: true when the ref was invoked but not defined in this
#   render (a named ref defined elsewhere) — it renders as a cite error
@dataclass
class Citation:
    # `unresolved` defaults to false so callers that don't track resolution
    # state (eg source fetching) can construct a Citation without it.
    ref_id: str
    cite_html: str
    cite_text: str
    urls: list
    archive_urls: list
    unresolved: bool = False

    # The MediaWiki named-ref name embedded in a cite_note id, eg
    # 'cite_note-:3-1' -> ':3', 'cite_note-Smith-2' -> 'Smith'. 
    # The program extracts the name of a Wikipedia reference from its HTML ID, 
    # ignoring the number at the end. 
    # This allows it to recognise the same named reference across different HTML renders, 
    # even when the numbering changes. 
    #  An unnamed ref ('cite_note-5') yields the bare number, which
    # won't match across renders.
    # but that is acceptable because their source information is contained directly in the reference.
    @classmethod
    def ref_name(cls,ref_id):
        without_prefix = re.sub(r"\Acite_note-",'',str(ref_id))
        return re.sub(r'-\d+\Z','',without_prefix)

    def get_ref_name(self):
        return self.ref_name(self.ref_id)

    def is_unresolved(self):
        return self.unresolved

    def is_offline_source(self):
        return not self.urls and not self.archive_urls