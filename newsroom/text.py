"""Word normalisation shared by the validator, the timing code and the storyboard."""
import re
import unicodedata

_WORD = re.compile(r"[0-9]+(?:[.,][0-9]+)*%?|[^\W_]+(?:['’-][^\W_]+)*", re.UNICODE)


def words(text):
    """Split text into spoken words, keeping their original spelling."""
    return _WORD.findall(text)


def norm(word):
    """Compare words case-, accent- and apostrophe-insensitively."""
    w = unicodedata.normalize("NFKD", word.lower().replace("’", "'"))
    return "".join(c for c in w if not unicodedata.combining(c))


def norm_words(text):
    return [norm(w) for w in words(text)]


def find_all(haystack, needle):
    """Start indexes of every occurrence of the word list `needle` in `haystack`."""
    n = len(needle)
    if n == 0:
        return []
    return [i for i in range(len(haystack) - n + 1) if haystack[i:i + n] == needle]
