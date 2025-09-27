"""
Модуль анализа текста с поддержкой русского и английского языков
Включает токенизацию, POS-тегирование по эвристикам, подсчёт слогов и классификацию стилей
"""

import re
import math
from typing import List, Dict, Tuple

class TextAnalyzer:
    """Анализатор текста с поддержкой русского и английского языков"""
    
    def __init__(self):
        # Гласные для подсчёта слогов
        self.russian_vowels = set('аеёиоуыэюяАЕЁИОУЫЭЮЯ')
        self.english_vowels = set('aeiouyAEIOUY')
        
        # Список частых английских глаголов (~200)
        self.english_verbs = {
            'be', 'have', 'do', 'say', 'go', 'get', 'make', 'know', 'take', 'see',
            'come', 'think', 'look', 'want', 'give', 'use', 'find', 'tell', 'ask', 'work',
            'seem', 'feel', 'try', 'leave', 'call', 'good', 'new', 'first', 'last', 'long',
            'great', 'little', 'own', 'other', 'old', 'right', 'big', 'high', 'different', 'small',
            'large', 'next', 'early', 'young', 'important', 'few', 'public', 'bad', 'same', 'able',
            'run', 'move', 'live', 'believe', 'bring', 'happen', 'write', 'provide', 'sit', 'stand',
            'lose', 'pay', 'meet', 'include', 'continue', 'set', 'learn', 'change', 'lead', 'understand',
            'watch', 'follow', 'stop', 'create', 'speak', 'read', 'allow', 'add', 'spend', 'grow',
            'open', 'walk', 'win', 'offer', 'remember', 'love', 'consider', 'appear', 'buy', 'wait',
            'serve', 'die', 'send', 'expect', 'build', 'stay', 'fall', 'cut', 'reach', 'kill',
            'remain', 'suggest', 'raise', 'pass', 'sell', 'require', 'report', 'decide', 'pull', 'return',
            'explain', 'hope', 'develop', 'carry', 'break', 'receive', 'agree', 'support', 'hit', 'produce',
            'eat', 'cover', 'catch', 'draw', 'choose', 'cause', 'point', 'push', 'become', 'turn',
            'put', 'end', 'why', 'let', 'head', 'foot', 'second', 'enough', 'far', 'took',
            'listen', 'order', 'step', 'away', 'child', 'pick', 'sure', 'hand', 'eye', 'week',
            'case', 'government', 'company', 'number', 'group', 'problem', 'fact', 'place', 'look',
            'seem', 'ask', 'show', 'try', 'call', 'might', 'come', 'its', 'over', 'think',
            'also', 'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well',
            'way', 'even', 'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most',
            'us', 'is', 'was', 'are', 'been', 'being', 'had', 'has', 'having', 'did',
            'done', 'doing', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can',
            'said', 'went', 'got', 'made', 'knew', 'took', 'saw', 'came', 'thought', 'looked'
        }
        
    def detect_language(self, text: str) -> str:
        """Определяет язык текста по доле кириллицы vs латиницы"""
        cyrillic_chars = sum(1 for char in text if 'а' <= char.lower() <= 'я' or char in 'ёЁ')
        latin_chars = sum(1 for char in text if 'a' <= char.lower() <= 'z')
        
        total_letters = cyrillic_chars + latin_chars
        
        if total_letters == 0:
            return 'unknown'
        
        cyrillic_ratio = cyrillic_chars / total_letters
        
        return 'russian' if cyrillic_ratio > 0.5 else 'english'
    
    def tokenize_sentences(self, text: str) -> List[str]:
        """Токенизация предложений по [.!?…] с учётом кавычек"""
        # Замена многоточий на специальный маркер
        text = re.sub(r'\.{3,}', '…', text)
        
        # Разбиение на предложения с учётом кавычек
        sentences = re.split(r'[.!?…]+(?=\s|$|["»"])', text)
        
        # Очистка и фильтрация пустых предложений
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def extract_words(self, text: str) -> List[str]:
        """Извлечение слов из текста, игнорирование чисел"""
        # Поиск слов по границам слов, исключая числа
        words = re.findall(r'\b[а-яёa-z]+\b', text.lower())
        return words
    
    def count_syllables_russian(self, word: str) -> int:
        """Подсчёт слогов в русском слове по количеству гласных"""
        vowel_count = sum(1 for char in word if char in self.russian_vowels)
        return max(1, vowel_count)  # Минимум 1 слог
    
    def count_syllables_english(self, word: str) -> int:
        """Подсчёт слогов в английском слове"""
        word = word.lower()
        
        # Поиск групп гласных
        vowel_groups = re.findall(r'[aeiouy]+', word)
        syllable_count = len(vowel_groups)
        
        # Вычесть немое 'e' в конце слова
        if word.endswith('e') and syllable_count > 1:
            syllable_count -= 1
        
        return max(1, syllable_count)  # Минимум 1 слог
    
    def is_russian_verb(self, word: str) -> bool:
        """Определение глагола в русском языке по эвристикам"""
        word = word.lower()
        
        # Исключаем краткие прилагательные сначала
        if word.endswith(('ов', 'ев', 'ув')):
            return False
        
        # Инфинитив
        if word.endswith(('ть', 'ться')):
            return True
        
        # Настоящее время 3-е лицо
        if word.endswith(('ет', 'ит', 'ёт', 'ют', 'ат', 'ят')):
            return True
        
        # Настоящее время 2-е лицо
        if word.endswith(('ешь', 'ишь')):
            return True
        
        # Прошедшее время
        if word.endswith(('л', 'ла', 'ли', 'ло')):
            return True
        
        # Повелительное наклонение
        if word.endswith(('й', 'йте', 'и', 'ите')):
            return True
            
        return False
    
    def is_russian_adjective(self, word: str) -> bool:
        """Определение прилагательного в русском языке по эвристикам"""
        word = word.lower()
        
        # Полные формы
        if word.endswith(('ый', 'ий', 'ой', 'ая', 'яя', 'ое', 'ее', 'ые', 'ие')):
            return True
        
        # Краткие формы мужского рода
        if len(word) >= 3 and not word.endswith(('ь', 'й')) and any(word.endswith(end) for end in ['ов', 'ев', 'ён']):
            return True
        
        # Краткие формы женского рода
        if word.endswith(('на', 'ена', 'ана', 'яна')):
            return True
        
        # Краткие формы множественного числа
        if word.endswith(('ны', 'ены', 'аны', 'яны')):
            return True
        
        # Другие краткие формы
        if len(word) >= 2 and (word.endswith('ен') or word.endswith('ан') or word.endswith('ян')):
            # Проверяем, что это не существительное
            if not word.endswith(('ман', 'тан', 'кан')):
                return True
        
        # Простые краткие формы (без суффиксов)
        if len(word) <= 4 and word.endswith(('ив', 'ав', 'ен', 'он')):
            return True
        
        return False
    
    def is_english_verb(self, word: str) -> bool:
        """Определение глагола в английском языке"""
        word = word.lower()
        
        # Проверка в списке частых глаголов
        if word in self.english_verbs:
            return True
        
        # Формы на -ed, -ing
        if word.endswith(('ed', 'ing')):
            return True
        
        return False
    
    def is_english_adjective(self, word: str) -> bool:
        """Определение прилагательного в английском языке по суффиксам"""
        word = word.lower()
        
        adjective_suffixes = ('ous', 'ful', 'less', 'ive', 'al', 'ic', 'able', 'ible', 'ish', 'y')
        
        return any(word.endswith(suffix) for suffix in adjective_suffixes)
    
    def analyze_text(self, text: str) -> Dict:
        """Полный анализ текста"""
        # Определение языка
        language = self.detect_language(text)
        
        # Токенизация
        sentences = self.tokenize_sentences(text)
        words = self.extract_words(text)
        
        if not words:
            return {
                'error': 'Не удалось извлечь слова из текста'
            }
        
        # Базовые метрики
        word_count = len(words)
        sentence_count = len(sentences)
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        
        # Подсчёт частей речи
        verb_count = 0
        adj_count = 0
        complex_word_count = 0
        
        for word in words:
            # Подсчёт глаголов и прилагательных
            if language == 'russian':
                if self.is_russian_verb(word):
                    verb_count += 1
                elif self.is_russian_adjective(word):
                    adj_count += 1
                
                # Подсчёт слогов для русского
                syllables = self.count_syllables_russian(word)
            else:
                if self.is_english_verb(word):
                    verb_count += 1
                elif self.is_english_adjective(word):
                    adj_count += 1
                
                # Подсчёт слогов для английского
                syllables = self.count_syllables_english(word)
            
            # Сложные слова (≥4 слогов)
            if syllables >= 4:
                complex_word_count += 1
        
        # Расчёт коэффициентов на 100 слов
        verb_rate = (verb_count / word_count) * 100
        adj_rate = (adj_count / word_count) * 100
        complex_rate = (complex_word_count / word_count) * 100
        
        # Классификация стиля
        style, explanation = self.classify_style(avg_sentence_length, verb_rate, adj_rate, complex_rate)
        
        return {
            'language': language,
            'word_count': word_count,
            'sentence_count': sentence_count,
            'avg_sentence_length': avg_sentence_length,
            'verb_count': verb_count,
            'adj_count': adj_count,
            'complex_word_count': complex_word_count,
            'verb_rate': verb_rate,
            'adj_rate': adj_rate,
            'complex_rate': complex_rate,
            'style': style,
            'explanation': explanation
        }
    
    def classify_style(self, asl: float, verb_rate: float, adj_rate: float, complex_rate: float) -> Tuple[str, List[str]]:
        """Классификация стиля текста на основе метрик"""
        explanation = []
        
        # Правила для классификации стилей
        
        # Научный стиль: ASL ≥ 18 и ComplexRate ≥ 25 и/или AdjRate ≤ 8
        if asl >= 18 and (complex_rate >= 25 or adj_rate <= 8):
            explanation.append(f"Длинные предложения (в среднем {asl:.1f} слов)")
            if complex_rate >= 25:
                explanation.append(f"Высокий процент сложных слов ({complex_rate:.1f}%)")
            if adj_rate <= 8:
                explanation.append(f"Низкое использование прилагательных ({adj_rate:.1f}%)")
            return "Научный", explanation
        
        # Художественный стиль: ASL 10-17 и AdjRate ≥ 12, средний VerbRate
        elif 10 <= asl <= 17 and adj_rate >= 12:
            explanation.append(f"Умеренная длина предложений ({asl:.1f} слов)")
            explanation.append(f"Высокое использование прилагательных ({adj_rate:.1f}%)")
            if 10 <= complex_rate <= 20:
                explanation.append(f"Умеренная сложность лексики ({complex_rate:.1f}%)")
            return "Художественный", explanation
        
        # Публицистический стиль: ASL 14-20 и VerbRate ≥ 15 и/или ComplexRate 15-25
        elif 14 <= asl <= 20 and (verb_rate >= 15 or 15 <= complex_rate <= 25):
            explanation.append(f"Средние по длине предложения ({asl:.1f} слов)")
            if verb_rate >= 15:
                explanation.append(f"Активное использование глаголов ({verb_rate:.1f}%)")
            if 15 <= complex_rate <= 25:
                explanation.append(f"Умеренно-высокая сложность лексики ({complex_rate:.1f}%)")
            return "Публицистический", explanation
        
        # Дефолтная классификация на основе доминирующих характеристик
        if asl >= 20:
            explanation.append(f"Очень длинные предложения ({asl:.1f} слов) характерны для научного стиля")
            return "Научный", explanation
        elif adj_rate >= 15:
            explanation.append(f"Высокое использование прилагательных ({adj_rate:.1f}%) характерно для художественного стиля")
            return "Художественный", explanation
        elif verb_rate >= 18:
            explanation.append(f"Высокое использование глаголов ({verb_rate:.1f}%) характерно для публицистического стиля")
            return "Публицистический", explanation
        else:
            explanation.append("Смешанные характеристики, наиболее близко к публицистическому стилю")
            return "Публицистический", explanation