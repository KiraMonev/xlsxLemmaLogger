import re
import pymorphy3
import functools

morph = pymorphy3.MorphAnalyzer()

@functools.lru_cache(maxsize=200000)
def get_lemma(word: str) -> str:
    """Возвращает начальную форму слова с кэшированием"""
    return morph.parse(word)[0].normal_form

def extract_words(line: str) -> list[str]:
    """Извлекает слова из строки, игнорируя пунктуацию"""
    return re.findall(r'[a-zа-яё]+', line.lower())
