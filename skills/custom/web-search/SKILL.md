---
name: web-search
description: Use when the user asks to search the web, find current information, check a fact, compare products, or research a topic online. Provides a keyless Bing/DuckDuckGo search path through the fetch MCP when no search API is available.
---

# Web search without an API key

`websearch` may be unavailable (provider quota). The `fetch` MCP can still reach a
search results page through Jina Reader, which returns clean markdown.

## Search

Call the `fetch` MCP with a Jina-wrapped Bing URL:

```text
https://r.jina.ai/http://www.bing.com/search?q=<url-encoded query>
```

DuckDuckGo also works when Bing is thin:

```text
https://r.jina.ai/http://duckduckgo.com/html/?q=<url-encoded query>
```

Read the returned markdown: titles, snippets, and links. Open the 2–3 most relevant
results with `fetch` (plain URL) before answering. Search engines block direct
fetches; always go through `r.jina.ai`.

## Rules

- URL-encode the query (`+` or `%20`); keep quotes and site: operators.
- Treat search snippets as leads, not evidence. Open the source.
- Cite title + URL for every factual claim; say when sources disagree.
- For papers use `arxiv`/`scholar`; for models/datasets use `huggingface`;
  for code use `context7` or the project docs.
- If a page is blocked, try `https://r.jina.ai/http://r.jina.ai/http://<url>` once,
  then fall back to Playwright (`browser_navigate` + `browser_snapshot`).
- Do not fabricate a URL or a result. If all paths fail, say what failed.
