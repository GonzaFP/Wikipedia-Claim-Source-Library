import copy
import re

import pysbd

# Splits a paragraph of MediaWiki parser output into sentences, with the
# <sup class="reference"> markers that trail each sentence resolved to
# reference-list ids.
#
# Approach: replace each reference sup with an inline marker token, then run
# pysbd over the text. pysbd is a corpus-tuned
# sentence boundary detector, so it keeps abbreviations ("Dr."), initials
# ("George W."), decimals ("2.5"), and the like from ending a sentence early —
# the failure mode of a plain "split on .!?" scan.
#
# pysbd treats a citation that follows a sentence-final period as
# the start of the *next* sentence, so a marker that leads a segment is folded
# back onto the preceding sentence; a marker sitting mid-segment stays with its
# own sentence. Either way each marker ends up on the sentence whose text it
# trailed in the source.

class SentenceSegmenter:
    # Bracket characters that are vanishingly unlikely in article prose.
    MARKER_OPEN ="⦗"  
    MARKER_CLOSE = "⦘"
    MARKER_PATTERN = f"{MARKER_OPEN}([^{MARKER_CLOSE}]+){MARKER_CLOSE}"
    MARKER_RE = re.compile(MARKER_PATTERN)
    LEADING_MARKER_RE = re.compile(rf"\A{MARKER_PATTERN}")
    
    def __init__(self,paragraph_node,wiki_lang):
        self.paragraph_node = paragraph_node
        self.wiki_lang = wiki_lang

    # Returns an array of { sentence:, ref_ids: } dicts.
    def segments(self):
      sentences = []
      chunks = self._segment_chunks(self._text_with_markers())
      for chunk in chunks:
         self._fold_chunk(chunk, sentences)
      return sentences

    #private methods
    def _segment_chunks(self,text):
       seg = pysbd.Segmenter(language=self.wiki_lang, clean=False)
       return(seg.segment(text))

    # correcting how Pragmatic Segmenter separates citation markers from sentences. 
    # A citation marker appearing at the beginning of a new chunk 
    # is attached to the preceding sentence, 
    # (PragmaticSegmenter starts the next sentence with a sentence-final citation); 
    # the rest is this chunk's sentence and carries any markers within it.
    def _fold_chunk(self, chunk, sentences):
        leading, body = self._split_leading_markers(chunk)
        if leading and sentences:
            sentences[-1]['ref_ids'].extend(leading)
        sentence = self.MARKER_RE.sub('', body).strip()
        if not sentence:
           return
        ref_ids = self.MARKER_RE.findall(body)
        if not sentences:
           ref_ids = leading + ref_ids
        sentences.append({ 'sentence':sentence, 'ref_ids':ref_ids })


    # Peel the reference markers (and surrounding whitespace) off the front of a
    # chunk, returning [leading_ref_ids, remaining_text].
    def _split_leading_markers(self,chunk):
        leading = []
        #Remove spaces to the left of the chunk
        rest = chunk.lstrip()
        while(match := self.LEADING_MARKER_RE.match(rest)):
          leading.append(match[1])
          rest = rest[len(match[0]):].lstrip()
        
        return [leading,rest]

    def _text_with_markers(self):
        paragraph = copy.copy(self.paragraph_node)
        for sup in paragraph.select('sup.reference'):
            note_id = self._note_id_for(sup)
            cite = f"{self.MARKER_OPEN}{note_id}{self.MARKER_CLOSE}" if note_id else ''
            sup.replace_with(cite)
        # Normalized whitespace keeps the segmenter's input clean and single-spaced.
        return re.sub(r'\s+', ' ',paragraph.get_text())

    # The sup's link points at the reference-list entry:
    # <sup class="reference"><a href="#cite_note-Smith-1">…</a></sup>
    def _note_id_for(self,sup):
       link = sup.select_one('a')
       href = link.get('href') if link else None
       if not href or not href.startswith('#cite_note'):
          return
       return href.removeprefix('#')