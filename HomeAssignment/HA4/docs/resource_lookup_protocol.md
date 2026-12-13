# External resource lookup protocol

## ImageSchemaNet / Framester

The ImageSchemaNet paper documents the Framester SPARQL endpoint and the `lexicalSenseActivation` / `necessarySP` query pattern. Each case query searches its declared `resource_query_terms`. A response with HTTP 200 and zero bindings is recorded as `success_no_matches`; it is not semantic evidence. A failed HTTP request is `unavailable_or_error`. The recorded batch contains 13 HTTP 200 no-match responses and one HTTP 400 error.

## FrameNet

FrameNet publishes its lexical-unit index as data. The maintained NLTK FrameNet reader identifies `https://framenet2.icsi.berkeley.edu/fnReports/data/luIndex.xml` and parses entries beneath `luIndex/lu`. NLTK's FrameNet methods operate on a locally installed corpus; NLTK itself and a FrameNet corpus are not installed in this environment. The earlier runner used the retired `https://framenet.icsi.berkeley.edu/fnReports/data/luIndex.xml` URL. A direct probe returned HTTP 200 with `text/html` and an HTML application shell, not XML. This explains the original `ParseError` for all 14 cases.

On 2026-12-13, the simulator fetched the official mirror's static `luIndex.xml` (`https://berkeleyfn.framenetbr.ufjf.br/fnReports/data/luIndex.xml`) and parsed 13,686 lexical units. The legacy ICSI URL returned an HTML shell, and the FrameSQL alternative timed out. Exact LU lemma matching ran for all 14 cases: every case has at least one exact LU; unmatched terms are recorded per case. All 14 per-case records use status `match`; no case is `no_match` or `unavailable_or_error`. No records are inferred from the HTML shell or from unrelated sources.

## Provenance and interpretation

`resource_lookup_results.csv` retains the exact SPARQL queries, request URLs, timestamps, HTTP codes and returned bindings, plus the 14 FrameNet per-case exact-lemma records with matched LU IDs/names/POS, frames, frame definitions, core FEs, unmatched terms, source URL, HTTP status, content type, SHA-256 and timestamp. The legacy ICSI URL HTML response and FrameSQL timeout are retained as historical notes. Search results are lexical/database evidence only. A matching LU or image schema may suggest a candidate source schema; it does not establish that the specific contextual use is metaphorical or that a node/edge mapping is correct. Human mapping review is pending.

References: [ImageSchemaNet paper](https://doi.org/10.3233/SW-223084), [Framester SPARQL endpoint](http://etna.istc.cnr.it/framester2/sparql), [FrameNet data page](https://berkeleyfn.framenetbr.ufjf.br/framenet_data), [NLTK FrameNet API](https://www.nltk.org/api/nltk.corpus.reader.framenet.html).
