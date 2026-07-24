"""Minimal web UI for the search engine built on Python's stdlib http.server.

Run with:
    python3 -m src.webapp
then open http://localhost:8000 in a browser.
"""

import html
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from .corpus_gen import CORPUS_DIR, generate
from .index import build_index_from_dir
from .ranking import BM25Ranker, TfIdfRanker, format_results

PORT = int(os.environ.get("PORT", "8000"))

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>BM25 Search Engine</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 760px;
          color: #1b1b1b; }}
  h1 {{ font-size: 1.5rem; }}
  form {{ margin-bottom: 1.5rem; }}
  input[type=text] {{ padding: 0.5rem; width: 60%; font-size: 1rem; }}
  select, button {{ padding: 0.5rem; font-size: 1rem; }}
  .result {{ padding: 0.75rem 0; border-bottom: 1px solid #e2e2e2; }}
  .docid {{ font-weight: 600; }}
  .score {{ color: #666; font-size: 0.85rem; }}
  .snippet {{ color: #333; margin-top: 0.25rem; }}
  .meta {{ color: #888; font-size: 0.85rem; margin-bottom: 1rem; }}
</style>
</head>
<body>
<h1>Full Text Search Engine</h1>
<form method="get" action="/">
  <input type="text" name="q" value="{query}" placeholder="Search the corpus...">
  <select name="ranker">
    <option value="bm25" {bm25_selected}>BM25</option>
    <option value="tfidf" {tfidf_selected}>TF-IDF</option>
  </select>
  <button type="submit">Search</button>
</form>
<div class="meta">{meta}</div>
{results}
</body>
</html>
"""


class SearchHandler(BaseHTTPRequestHandler):
    index = None

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path not in ("/", "/search"):
            self.send_error(404)
            return
        params = parse_qs(parsed.query)
        query = params.get("q", [""])[0]
        ranker_name = params.get("ranker", ["bm25"])[0]

        results_html = ""
        meta = "Indexed {} documents.".format(self.index.num_docs)
        if query.strip():
            if ranker_name == "tfidf":
                ranker = TfIdfRanker(self.index)
            else:
                ranker = BM25Ranker(self.index)
            ranked = ranker.search(query, top_k=10)
            results = format_results(self.index, ranked, query)
            meta = "{} results for '{}' using {}.".format(
                len(results), query, ranker_name)
            parts = []
            for item in results:
                parts.append(
                    '<div class="result">'
                    '<span class="docid">{doc}</span> '
                    '<span class="score">score {score:.4f}</span>'
                    '<div class="snippet">{snippet}</div></div>'.format(
                        doc=html.escape(item["doc_id"]),
                        score=item["score"],
                        snippet=html.escape(item["snippet"]),
                    )
                )
            results_html = "".join(parts) or "<p>No matching documents.</p>"

        body = PAGE.format(
            query=html.escape(query),
            meta=html.escape(meta),
            results=results_html,
            bm25_selected="selected" if ranker_name == "bm25" else "",
            tfidf_selected="selected" if ranker_name == "tfidf" else "",
        )
        encoded = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, *args):
        pass  # keep the console quiet


def build_server():
    if not os.path.isdir(CORPUS_DIR) or not os.listdir(CORPUS_DIR):
        generate()
    SearchHandler.index = build_index_from_dir(CORPUS_DIR)
    return HTTPServer(("localhost", PORT), SearchHandler)


def main():
    server = build_server()
    print("Serving search UI at http://localhost:{} (Ctrl+C to stop)".format(PORT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
