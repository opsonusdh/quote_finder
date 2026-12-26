# quote_finder
A python program to get quotes of any author from Goodreads and translate them into your language.

## What it does

quote_finder lets you enter an author's name, fetches their quotes from Goodreads (paginating through all pages), saves them to a file, and optionally translates them into another language.

## How it works

1. Enter an author name (e.g. "Oscar Wilde")
2. The script fetches `https://www.goodreads.com/quotes?author=<name>` and paginates through all pages
3. Quotes are extracted from `<blockquote class="quoteBody">` elements and saved to `quote-translated/<author>.txt`
4. You can then browse saved quotes by page and translate them into any supported language

## Usage

```bash
apt update -y && apt upgrade -y
apt install python git -y
git clone https://github.com/opsonusdh/quote_finder.git
cd quote_finder
pip install -r requirements.txt
python quote_finder.py
```

## Recent fixes (2026-12-26)

- **Removed googlesearch-python**: Google search scraping was blocked and returned empty results. The script now goes directly to Goodreads author quotes pages.
- **Fixed quote parsing**: Goodreads changed their HTML structure. Quotes are now extracted from `<blockquote class="quoteBody">` instead of `<div class="quoteText">`.
- **Fixed pagination**: Uses Goodreads' `next_page` link instead of parsing page count from the page title (which changed to "Popular Quotes").
- **Replaced GoogleTranslator**: `deep_translator`'s GoogleTranslator is rate-limited. Switched to `MyMemoryTranslator` which works reliably.
- **Replaced eval() with JSON**: Saved quotes are now serialized with `json.dump`/`json.load` instead of `str()`/`eval()` for safety.
- **Better error handling**: Network errors, HTTP errors, and invalid input are handled gracefully.
- **Updated requirements**: Removed `googlesearch-python`. Requires `requests`, `bs4`, and `deep_translator`.

## Supported platforms

• Linux • Kali Linux • Ubuntu • Termux • And other terminals
