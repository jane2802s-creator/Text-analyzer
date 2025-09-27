#!/usr/bin/env python3
"""
Юнит-тесты для модуля анализа текста
"""

import pytest
import sys
import os

# Добавляем родительскую директорию в путь для импорта модулей
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.text_analysis import TextAnalyzer

class TestTextAnalyzer:
    """Тесты для класса TextAnalyzer"""
    
    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.analyzer = TextAnalyzer()
    
    def test_language_detection_russian(self):
        """Тест определения русского языка"""
        russian_text = "Это русский текст для проверки анализатора."
        assert self.analyzer.detect_language(russian_text) == 'russian'
    
    def test_language_detection_english(self):
        """Тест определения английского языка"""
        english_text = "This is an English text for testing the analyzer."
        assert self.analyzer.detect_language(english_text) == 'english'
    
    def test_sentence_tokenization(self):
        """Тест токенизации предложений"""
        text = "Первое предложение. Второе предложение! Третье предложение?"
        sentences = self.analyzer.tokenize_sentences(text)
        assert len(sentences) == 3
        assert sentences[0] == "Первое предложение"
        assert sentences[1] == "Второе предложение"
        assert sentences[2] == "Третье предложение"
    
    def test_word_extraction(self):
        """Тест извлечения слов"""
        text = "Текст с числами 123 и знаками препинания!"
        words = self.analyzer.extract_words(text)
        assert "текст" in words
        assert "с" in words
        assert "числами" in words
        assert "123" not in words  # Числа должны игнорироваться
    
    def test_syllable_counting_russian(self):
        """Тест подсчёта слогов в русских словах"""
        assert self.analyzer.count_syllables_russian("дом") == 1
        assert self.analyzer.count_syllables_russian("домик") == 2
        assert self.analyzer.count_syllables_russian("красивый") == 3
        assert self.analyzer.count_syllables_russian("великолепный") == 5
    
    def test_syllable_counting_english(self):
        """Тест подсчёта слогов в английских словах"""
        assert self.analyzer.count_syllables_english("cat") == 1
        assert self.analyzer.count_syllables_english("house") == 1  # немое e
        assert self.analyzer.count_syllables_english("beautiful") == 3
        assert self.analyzer.count_syllables_english("university") == 5
    
    def test_russian_verb_detection(self):
        """Тест определения русских глаголов"""
        # Тестируем основные формы, которые должны распознаваться
        assert self.analyzer.is_russian_verb("читать") == True
        assert self.analyzer.is_russian_verb("читает") == True  
        assert self.analyzer.is_russian_verb("читал") == True
        assert self.analyzer.is_russian_verb("идёт") == True
        assert self.analyzer.is_russian_verb("работают") == True
        # Тестируем инфинитив
        assert self.analyzer.is_russian_verb("делать") == True
    
    def test_russian_adjective_detection(self):
        """Тест определения русских прилагательных"""
        # Тестируем полные формы
        assert self.analyzer.is_russian_adjective("красивый") == True
        assert self.analyzer.is_russian_adjective("красивая") == True
        assert self.analyzer.is_russian_adjective("новые") == True
        assert self.analyzer.is_russian_adjective("хорошее") == True
        # Тестируем краткие формы
        assert self.analyzer.is_russian_adjective("красивна") == True
        # Тестируем, что инфинитивы не считаются прилагательными
        assert self.analyzer.is_russian_adjective("читать") == False
    
    def test_english_verb_detection(self):
        """Тест определения английских глаголов"""
        assert self.analyzer.is_english_verb("run") == True
        assert self.analyzer.is_english_verb("running") == True
        assert self.analyzer.is_english_verb("walked") == True
        assert self.analyzer.is_english_verb("house") == False
    
    def test_english_adjective_detection(self):
        """Тест определения английских прилагательных"""
        assert self.analyzer.is_english_adjective("beautiful") == True
        assert self.analyzer.is_english_adjective("helpful") == True
        assert self.analyzer.is_english_adjective("active") == True
        assert self.analyzer.is_english_adjective("house") == False
    
    def test_style_classification_scientific(self):
        """Тест классификации научного стиля"""
        # ASL >= 18 и ComplexRate >= 25
        style, explanation = self.analyzer.classify_style(
            asl=25.0, verb_rate=12.0, adj_rate=7.0, complex_rate=30.0
        )
        assert style == "Научный"
        assert len(explanation) > 0
    
    def test_style_classification_artistic(self):
        """Тест классификации художественного стиля"""
        # ASL 10-17 и AdjRate >= 12
        style, explanation = self.analyzer.classify_style(
            asl=14.0, verb_rate=15.0, adj_rate=15.0, complex_rate=12.0
        )
        assert style == "Художественный"
        assert len(explanation) > 0
    
    def test_style_classification_publicistic(self):
        """Тест классификации публицистического стиля"""
        # ASL 14-20 и VerbRate >= 15
        style, explanation = self.analyzer.classify_style(
            asl=16.0, verb_rate=18.0, adj_rate=10.0, complex_rate=16.0
        )
        assert style == "Публицистический"
        assert len(explanation) > 0
    
    def test_full_text_analysis_russian(self):
        """Тест полного анализа русского текста"""
        text = """
        Современная наука развивается очень быстрыми темпами. 
        Исследователи постоянно открывают новые закономерности и явления.
        Технологические достижения существенно изменяют нашу жизнь.
        """
        result = self.analyzer.analyze_text(text)
        
        assert result['language'] == 'russian'
        assert result['word_count'] > 0
        assert result['sentence_count'] > 0
        assert result['avg_sentence_length'] > 0
        assert result['style'] in ['Научный', 'Художественный', 'Публицистический']
        assert len(result['explanation']) > 0
    
    def test_full_text_analysis_english(self):
        """Тест полного анализа английского текста"""
        text = """
        Science advances rapidly in the modern world.
        Researchers constantly discover new patterns and phenomena.
        Technological achievements significantly change our lives.
        """
        result = self.analyzer.analyze_text(text)
        
        assert result['language'] == 'english'
        assert result['word_count'] > 0
        assert result['sentence_count'] > 0
        assert result['avg_sentence_length'] > 0
        assert result['style'] in ['Научный', 'Художественный', 'Публицистический']
        assert len(result['explanation']) > 0
    
    def test_empty_text_handling(self):
        """Тест обработки пустого текста"""
        result = self.analyzer.analyze_text("")
        assert 'error' in result
    
    def test_minimal_text_handling(self):
        """Тест обработки минимального текста"""
        result = self.analyzer.analyze_text("Слово.")
        assert 'word_count' in result
        assert result['word_count'] >= 1