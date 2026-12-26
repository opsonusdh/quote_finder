import requests
import os
import re
import time
import shutil
import sys
import json
from bs4 import BeautifulSoup as bs
from deep_translator import MyMemoryTranslator


headers = {
    'User-Agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.6943.89 Mobile Safari/537.36'
}
col = {
    'black': '\033[30m',
    'purple': '\033[95m',
    'cyan': '\033[96m',
    'blue': '\033[94m',
    'green': '\033[92m',
    'yellow': '\033[93m',
    'red': '\033[91m',
    'bold': '\033[1m',
    'underline': '\033[4m',
    'end': '\033[0m',
}

def color(text, *args):
    txt = ''
    args = list(args)
    if 'end' in args:
        end = True
        args.remove('end')
    else:
        end = False
    for i in args:
        txt += col[i]
    if end:
        return txt + text + col['end']
    else:
        return txt + text

# Language code mapping for MyMemoryTranslator (locale-based codes)
LANG_CODES = {
    'afrikaans': 'af-ZA', 'albanian': 'sq-AL', 'amharic': 'am-ET', 'arabic': 'ar-SA',
    'armenian': 'hy-AM', 'assamese': 'as-IN', 'azerbaijani': 'az-AZ', 'bambara': 'bm-ML',
    'basque': 'eu-ES', 'belarusian': 'be-BY', 'bengali': 'bn-IN', 'bhojpuri': 'bho-IN',
    'bosnian': 'bs-BA', 'bulgarian': 'bg-BG', 'catalan': 'ca-ES', 'cebuano': 'ceb-PH',
    'chinese simplified': 'zh-CN', 'chinese traditional': 'zh-TW', 'croatian': 'hr-HR',
    'czech': 'cs-CZ', 'danish': 'da-DK', 'dutch': 'nl-NL', 'english': 'en-GB',
    'esperanto': 'eo-EU', 'estonian': 'et-EE', 'filipino': 'fil-PH', 'finnish': 'fi-FI',
    'french': 'fr-FR', 'galician': 'gl-ES', 'georgian': 'ka-GE', 'german': 'de-DE',
    'greek': 'el-GR', 'gujarati': 'gu-IN', 'hausa': 'ha-NE', 'hebrew': 'he-IL',
    'hindi': 'hi-IN', 'hungarian': 'hu-HU', 'icelandic': 'is-IS', 'indonesian': 'id-ID',
    'irish': 'ga-IE', 'italian': 'it-IT', 'japanese': 'ja-JP', 'javanese': 'jv-ID',
    'kannada': 'kn-IN', 'kazakh': 'kk-KZ', 'khmer': 'km-KH', 'kinyarwanda': 'rw-RW',
    'korean': 'ko-KR', 'kurdish kurmanji': 'kmr-TR', 'kurdish sorani': 'ckb-IQ',
    'kyrgyz': 'ky-KG', 'lao': 'lo-LA', 'latvian': 'lv-LV', 'lithuanian': 'lt-LT',
    'macedonian': 'mk-MK', 'malagasy': 'mg-MG', 'malay': 'ms-MY', 'malayalam': 'ml-IN',
    'maltese': 'mt-MT', 'maori': 'mi-NZ', 'marathi': 'mr-IN', 'mongolian': 'mn-MN',
    'myanmar': 'my-MM', 'nepali': 'ne-NP', 'norwegian': 'nb-NO', 'pashto': 'ps-PK',
    'persian': 'fa-IR', 'polish': 'pl-PL', 'portuguese': 'pt-PT', 'punjabi': 'pa-IN',
    'romanian': 'ro-RO', 'russian': 'ru-RU', 'samoan': 'sm-WS', 'scots gaelic': 'gd-GB',
    'serbian latin': 'sr-Latn-RS', 'sinhala': 'si-LK', 'slovak': 'sk-SK', 'slovenian': 'sl-SI',
    'somali': 'so-SO', 'spanish': 'es-ES', 'sundanese': 'su-ID', 'swahili': 'sw-KE',
    'swedish': 'sv-SE', 'tagalog': 'tl-PH', 'tajik': 'tg-TJ', 'tamil': 'ta-IN',
    'telugu': 'te-IN', 'thai': 'th-TH', 'turkish': 'tr-TR', 'ukrainian': 'uk-UA',
    'urdu': 'ur-PK', 'uyghur': 'ug-CN', 'uzbek': 'uz-UZ', 'vietnamese': 'vi-VN',
    'welsh': 'cy-GB', 'xhosa': 'xh-ZA', 'yiddish': 'yi-YD', 'yoruba': 'yo-NG', 'zulu': 'zu-ZA',
}

def resolve_lang_code(name):
    """Convert a friendly language name to a MyMemory locale code."""
    key = name.strip().lower()
    return LANG_CODES.get(key, key)

def translate(lang_code, text):
    translator = MyMemoryTranslator(source='en-GB', target=lang_code)
    translation = translator.translate(text)
    translation = translation.replace('. ', '। ')
    if translation and translation[-1] == '.':
        fintr = list(str(translation))
        fintr[-1] = '।'
        translation = ''.join(fintr)
    return translation

def save_quote(quotes, title):
    if "quote-translated" not in os.listdir():
        os.system("mkdir quote-translated")
    safe_title = re.sub(r'[^\w\s-]', '', title).strip().replace(' ', '_')
    with open(f"quote-translated/{safe_title}.txt", "w") as file:
        json.dump(quotes, file, ensure_ascii=False, indent=2)

def chunk(input_list, chunk_size):
    if not input_list:
        return []
    return [input_list[i:i + chunk_size] for i in range(0, len(input_list), chunk_size)]

# Get quotes from Goodreads author quotes page
def retrieve_quotes(author_name):
    base_url = f"https://www.goodreads.com/quotes?author={author_name.replace(' ', '+')}"
    print(f"Fetching quotes for: {author_name}")
    print(f"URL: {base_url}")

    all_quotes = []
    page = 1
    start_time = time.time()

    while True:
        url = base_url if page == 1 else f"{base_url}&page={page}"
        try:
            r = requests.get(url, headers=headers, timeout=15)
            if r.status_code != 200:
                print(f"\nPage {page}: HTTP {r.status_code} - stopping.")
                break
        except Exception as e:
            print(f"\nNetwork error on page {page}: {e}")
            break

        soup = bs(r.text, 'html.parser')
        quote_divs = soup.find_all('div', class_='quote')

        if not quote_divs:
            print(f"\nNo quotes found on page {page} - done.")
            break

        for qd in quote_divs:
            blockquote = qd.find('blockquote', class_='quoteBody')
            if blockquote:
                quote_text = blockquote.get_text(strip=True)
                quote_text = re.sub(r'\s+', ' ', quote_text)
                if quote_text:
                    all_quotes.append(quote_text)

        # Check for next page
        next_link = soup.find('a', class_='next_page')
        if not next_link:
            print(f"\nNo more pages - done at page {page}.")
            break

        page += 1
        elapsed = time.time() - start_time
        print(f"  Page {page - 1}: {len(quote_divs)} quotes (elapsed: {elapsed:.0f}s)")

    print(f"\nTotal quotes collected: {len(all_quotes)}")
    save_quote(all_quotes, author_name)
    print(f"Saved to quote-translated/{re.sub(r'[^\w\s-]', '', author_name).strip().replace(' ', '_')}.txt")
    return all_quotes

# Main code
def main():
    os.system("clear")
    print(color("╭━━━╮╱╱╱╱╱╭╮╱╱╱╱╭━━━╮╱╱╱╱╱╭╮", "green", "end"))
    print(color("┃╭━╮┃╱╱╱╱╭╯╰╮╱╱╱┃╭━━╯╱╱╱╱╱┃┃", "green", "end"))
    print(color("┃┃╱┃┣╮╭┳━┻╮╭╋━━╮┃╰━━┳┳━╮╭━╯┣━━┳━╮", "green", "end"))
    print(color("┃┃╱┃┃┃┃┃╭╮┃┃┃┃━┫┃╭━━╋┫╭╮┫╭╮┃┃━┫╭╯", "green", "end"))
    print(color("┃╰━╯┃╰╯┃╰╯┃╰┫┃━┫┃┃╱╱┃┃┃┃┃╰╯┃┃━┫┃", "green", "end"))
    print(color("╰━━╮┣━━┻━━┻━┻━━╯╰╯╱╱╰┻╯╰┻━━┻━━┻╯", "green", "end"))
    print(color("                     By S.D.H.", "green", "end"))
    print('\n\n')
    print("Options:")
    print("    1. Get Quotes")
    print("    2. Saved Quotes")
    print("    3. Exit")

    inp = input("Enter Option: ").strip()
    if inp == "1":
        os.system("clear")
        print(color("Quote Finder - Get Quotes", "green", "end"))
        print()
        name = input("Enter the Author Name: ").strip()
        if not name:
            print("Author name cannot be empty.")
            return
        retrieve_quotes(name)

    elif inp == "2":
        if "quote-translated" not in os.listdir():
            os.system("mkdir quote-translated")
        quotes = os.listdir("quote-translated/")
        os.system("clear")
        print("Quote Finder\n")
        print("Saved Titles:")
        if not quotes:
            print("    (none saved yet)")
        for i, qfile in enumerate(quotes):
            title = qfile.replace('.txt', '')
            print(f"    {i + 1}. {title}")

        try:
            sel = int(input("Enter Option: ").strip())
            if sel <= 0 or sel > len(quotes):
                raise ValueError
            qfile = quotes[sel - 1]
            title = qfile.replace('.txt', '')
            lang = input("Language-code to translate (press Enter to skip): ").strip()
            tot = False
            lang_code = None
            if lang != "":
                lang_code = resolve_lang_code(lang)
                try:
                    translate(lang_code, "hello")
                    tot = True
                except Exception:
                    print("Translation not available for that language. Continuing without translation.")
                    tot = False

            with open(f"quote-translated/{qfile}") as file:
                all_quotes = json.load(file)
            all_quotes = chunk(all_quotes, 15)
            print(f"\n{len(all_quotes)} Pages Found.\n")
            input("Press Enter:")
            while True:
                os.system("clear")
                print(color("Quote Finder", "green", "end"))
                print()
                print("Title:", title)
                print()
                try:
                    page_inp = int(input("Enter Page Number: ").strip())
                    if page_inp <= 0 or page_inp > len(all_quotes):
                        raise ValueError
                except ValueError:
                    print("Invalid page number.")
                    continue
                os.system("clear")
                print(color("Quote Finder", "green", "end"))
                print()
                print("Title:", title)
                print("Page:", page_inp)
                print()
                for i, quote in enumerate(all_quotes[page_inp - 1]):
                    print(f"{i + 1}) Quote: {quote}")
                    if tot and lang_code:
                        try:
                            print("\nTranslation:", translate(lang_code, quote))
                        except Exception:
                            print("\nTranslation: (unavailable)")
                    print("~~~~~~~~~")
                cont = input("\nPress Enter to continue, or 'q' to quit: ").strip()
                if cont.lower() == 'q':
                    break
        except ValueError:
            print("Invalid Input.")
            return

    elif inp == "3":
        print(color("Goodbye!", "green", "end"))
        return
    else:
        print("Invalid Option.")

if __name__ == "__main__":
    main()
