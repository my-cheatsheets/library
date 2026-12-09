# Wikipedia

Looks a term up on Wikipedia. It reads the page with the term as its title, following redirects. For an acronym, that's often a disambiguation page, which lists what it can stand for, so the whole list is shown. It also runs a full-text search. No credential is needed.

## Config

```json
"wikipedia": {
  "type": "wikipedia",
  "root": "https://en.wikipedia.org"
}
```

`root` is the wiki's address, with no path. Another language's Wikipedia, such as `https://de.wikipedia.org`, or another MediaWiki site with the same API at `/w/api.php`, works too.

## Searching

```bash
node <skill>/scripts/glossary.mjs find wikipedia "XS"
node <skill>/scripts/glossary.mjs find wikipedia --phrase "Xyz Service"
node <skill>/scripts/glossary.mjs read wikipedia "Xyz Service"
```

Each result's ref is its page title, for `read`, which gives the page's intro. Save the page title as the meaning's `--ref`, and its address as `--url`.

A disambiguation page can list many meanings. Save only the ones the user's question is about, or the most common, and say which you left out.

Write the synopsis in your own words: don't copy Wikipedia's sentences.
