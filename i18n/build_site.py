# Builds the site in every language from one template.
#   i18n/index.template.html + i18n/<lang>.json  ->  index.html (Hebrew), en/, ar/, ru/, es/
# Run after any change to the template or a translation:  py i18n/build_site.py
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
BASE = "https://guyroeicom-tech.github.io/keyclarify/"
VERSION = "1.6.0"                                 # shown on every page; update with each release
LANGS = ["he", "en", "ar", "ru", "es"]          # he is the root page; the others live in /<lang>/
NAMES = {"he": "עברית", "en": "English", "ar": "العربية", "ru": "Русский", "es": "Español"}
PRIVACY = {"he": "privacy.html", "en": "privacy.html"}  # other languages link to the English policy

GLOBE = ('<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm6.9 6h-2.9a15.7 '
         '15.7 0 0 0-1.4-3.6A8 8 0 0 1 18.9 8ZM12 4a13.9 13.9 0 0 1 1.9 4h-3.8A13.9 13.9 0 0 1 12 4ZM4.3 14a8.2 8.2 0 0 1 '
         '0-4h3.3a16.5 16.5 0 0 0 0 4H4.3Zm.8 2h2.9a15.7 15.7 0 0 0 1.4 3.6A8 8 0 0 1 5.1 16ZM8 8H5.1a8 8 0 0 1 4.3-3.6A15.7 '
         '15.7 0 0 0 8 8Zm4 12a13.9 13.9 0 0 1-1.9-4h3.8A13.9 13.9 0 0 1 12 20Zm2.3-6H9.7a14.7 14.7 0 0 1 0-4h4.6a14.7 14.7 0 0 1 '
         '0 4Zm.3 5.6a15.7 15.7 0 0 0 1.4-3.6h2.9a8 8 0 0 1-4.3 3.6Zm1.8-5.6a16.5 16.5 0 0 0 0-4h3.3a8.2 8.2 0 0 1 0 4h-3.3Z"/></svg>')

# Root page only: a first-time visitor whose browser is not in Hebrew goes to their language (or English).
DETECT = """<script>
(function(){ try {
  if (/bot|crawl|spider|slurp|preview/i.test(navigator.userAgent)) return;  // search engines index every language
  var pages = {en:'en/', ar:'ar/', ru:'ru/', es:'es/'};
  var l = localStorage.getItem('kc-lang');                 // a language the visitor picked before
  if (!l) l = ((navigator.languages && navigator.languages[0]) || navigator.language || '').toLowerCase().slice(0, 2);
  if (l === 'he' || l === 'iw') return;
  location.replace((pages[l] || 'en/') + location.hash);
} catch (e) {} })();
</script>
"""


def url(lang):
    return BASE if lang == "he" else f"{BASE}{lang}/"


def page(lang, tpl):
    t = json.load(open(os.path.join(HERE, f"{lang}.json"), encoding="utf-8"))
    root = "" if lang == "he" else "../"
    alternates = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{url(l)}">' for l in LANGS)
    alternates += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}">'
    links = "".join(f'<li><a href="{(root or "./") if l == "he" else root + l + "/"}" hreflang="{l}" lang="{l}"'
                    f'{" aria-current=\"page\"" if l == lang else ""}>{NAMES[l]}</a></li>' for l in LANGS)
    switch = (f'<details class="langs"><summary aria-label="{html.escape(t["lang_menu"])}">{GLOBE}<span class="ln">{NAMES[lang]}</span></summary>'
              f'<ul>{links}</ul></details>')
    caps = "".join(f'          <span class="key" data-i="{i}"><b class="en">{a}</b><b class="he">{b}</b></span>\n'
                   for i, (a, b) in enumerate(zip(t["demo_caps"], t["demo_native_caps"])))
    t.update(version=VERSION, root=root, page_url=url(lang), alternates=alternates, lang_switch=switch,
             detect_script=DETECT if lang == "he" else "",
             privacy_href=PRIVACY.get(lang, "../en/privacy.html"),
             demo_keys=f'        <div class="row">\n{caps}        </div>')
    out = tpl
    for _ in range(3):  # values may contain {{privacy_href}} etc.
        out = re.sub(r"\{\{(\w+)\}\}", lambda m: t[m.group(1)], out)
    missing = re.findall(r"\{\{\w+\}\}", out)
    assert not missing, f"{lang}: missing {missing}"
    return out


def main():
    tpl = open(os.path.join(HERE, "index.template.html"), encoding="utf-8").read()
    keys = set(json.load(open(os.path.join(HERE, "he.json"), encoding="utf-8")))
    for lang in LANGS:
        have = set(json.load(open(os.path.join(HERE, f"{lang}.json"), encoding="utf-8")))
        assert have >= keys, f"{lang}.json is missing: {sorted(keys - have)}"
        path = os.path.join(SITE, "index.html") if lang == "he" else os.path.join(SITE, lang, "index.html")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8", newline="\n").write(page(lang, tpl))
        print("built", os.path.relpath(path, SITE))


if __name__ == "__main__":
    main()
