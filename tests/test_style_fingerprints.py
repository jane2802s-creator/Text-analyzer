#!/usr/bin/env python3
"""
Юнит-тесты для модуля сравнения с отпечатками стилей авторов
"""

import pytest
import sys
import os

# Добавляем родительскую директорию в путь для импорта модулей
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.style_fingerprints import AuthorComparator

class TestAuthorComparator:
    """Тесты для класса AuthorComparator"""
    
    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.comparator = AuthorComparator()
    
    def test_author_fingerprints_exist(self):
        """Тест наличия отпечатков авторов"""
        expected_authors = ['Толстой', 'Хемингуэй', 'Чехов', 'Достоевский', 'Пушкин', 'Орвелл']
        
        for author in expected_authors:
            assert author in self.comparator.author_fingerprints
            assert 'vector' in self.comparator.author_fingerprints[author]
            assert 'description' in self.comparator.author_fingerprints[author]
            assert len(self.comparator.author_fingerprints[author]['vector']) == 4
    
    def test_normalize_features(self):
        """Тест нормализации признаков"""
        # Тест с минимальными значениями
        normalized = self.comparator.normalize_features(7.0, 8.0, 5.0, 5.0)
        assert all(0.0 <= val <= 1.0 for val in normalized)
        assert normalized[0] == 0.0  # минимальное ASL
        
        # Тест с максимальными значениями
        normalized = self.comparator.normalize_features(35.0, 28.0, 18.0, 30.0)
        assert all(0.0 <= val <= 1.0 for val in normalized)
        assert normalized[0] == 1.0  # максимальное ASL
    
    def test_cosine_similarity(self):
        """Тест вычисления косинусного сходства"""
        vector1 = [1.0, 0.0, 0.0, 0.0]
        vector2 = [1.0, 0.0, 0.0, 0.0]
        similarity = self.comparator.cosine_similarity(vector1, vector2)
        assert abs(similarity - 1.0) < 0.001  # Идентичные векторы
        
        vector3 = [0.0, 1.0, 0.0, 0.0]
        similarity = self.comparator.cosine_similarity(vector1, vector3)
        assert abs(similarity - 0.0) < 0.001  # Перпендикулярные векторы
    
    def test_euclidean_distance(self):
        """Тест вычисления евклидова расстояния"""
        vector1 = [0.0, 0.0, 0.0, 0.0]
        vector2 = [0.0, 0.0, 0.0, 0.0]
        distance = self.comparator.euclidean_distance(vector1, vector2)
        assert abs(distance - 0.0) < 0.001  # Идентичные векторы
        
        vector3 = [1.0, 1.0, 1.0, 1.0]
        distance = self.comparator.euclidean_distance(vector1, vector3)
        assert distance > 0  # Разные векторы
    
    def test_similarity_percentage_calculation(self):
        """Тест вычисления процента сходства"""
        # Идентичные векторы должны давать высокое сходство
        text_vector = [0.5, 0.5, 0.5, 0.5]
        author_vector = [17.5, 18.0, 11.5, 17.5]  # Средние значения
        
        similarity = self.comparator.calculate_similarity_percentage(text_vector, author_vector)
        assert 0.0 <= similarity <= 100.0
    
    def test_compare_with_authors(self):
        """Тест сравнения с авторами"""
        # Создаём метрики текста, похожие на Хемингуэя (короткие предложения, много глаголов)
        text_metrics = {
            'avg_sentence_length': 9.0,
            'verb_rate': 23.0,
            'adj_rate': 7.0,
            'complex_rate': 8.5
        }
        
        results = self.comparator.compare_with_authors(text_metrics)
        
        # Проверяем, что все авторы присутствуют в результатах
        authors_in_results = [r['author'] for r in results]
        expected_authors = ['Толстой', 'Хемингуэй', 'Чехов', 'Достоевский', 'Пушкин', 'Орвелл']
        
        for author in expected_authors:
            assert author in authors_in_results
        
        # Проверяем структуру результатов
        for result in results:
            assert 'author' in result
            assert 'similarity' in result
            assert 'key_features' in result
            assert 'description' in result
            assert 0.0 <= result['similarity'] <= 100.0
        
        # Результаты должны быть отсортированы по убыванию сходства
        similarities = [r['similarity'] for r in results]
        assert similarities == sorted(similarities, reverse=True)
    
    def test_get_key_features(self):
        """Тест определения ключевых признаков"""
        text_metrics = {
            'avg_sentence_length': 30.0,  # Близко к Толстому
            'verb_rate': 12.0,
            'adj_rate': 13.0,
            'complex_rate': 23.0
        }
        
        key_features = self.comparator.get_key_features(text_metrics, 'Толстой')
        assert isinstance(key_features, str)
        assert len(key_features) > 0
    
    def test_get_author_info(self):
        """Тест получения информации об авторе"""
        author_info = self.comparator.get_author_info('Толстой')
        assert 'vector' in author_info
        assert 'description' in author_info
        
        # Тест несуществующего автора
        empty_info = self.comparator.get_author_info('НесуществующийАвтор')
        assert empty_info == {}
    
    def test_add_custom_author(self):
        """Тест добавления пользовательского автора"""
        initial_count = len(self.comparator.author_fingerprints)
        
        self.comparator.add_custom_author(
            "ТестовыйАвтор", 
            15.0, 16.0, 12.0, 14.0, 
            "Тестовое описание"
        )
        
        assert len(self.comparator.author_fingerprints) == initial_count + 1
        assert "ТестовыйАвтор" in self.comparator.author_fingerprints
        
        author_info = self.comparator.author_fingerprints["ТестовыйАвтор"]
        assert author_info['vector'] == [15.0, 16.0, 12.0, 14.0]
        assert author_info['description'] == "Тестовое описание"
    
    def test_extreme_values_handling(self):
        """Тест обработки экстремальных значений"""
        # Тест с очень большими значениями
        text_metrics = {
            'avg_sentence_length': 100.0,  # Очень длинные предложения
            'verb_rate': 50.0,             # Очень много глаголов
            'adj_rate': 30.0,              # Очень много прилагательных
            'complex_rate': 60.0           # Очень много сложных слов
        }
        
        results = self.comparator.compare_with_authors(text_metrics)
        
        # Проверяем, что функция не падает и возвращает разумные результаты
        assert len(results) == 6
        for result in results:
            assert 0.0 <= result['similarity'] <= 100.0
        
        # Тест с очень маленькими значениями
        text_metrics = {
            'avg_sentence_length': 1.0,
            'verb_rate': 1.0,
            'adj_rate': 1.0,
            'complex_rate': 1.0
        }
        
        results = self.comparator.compare_with_authors(text_metrics)
        assert len(results) == 6
        for result in results:
            assert 0.0 <= result['similarity'] <= 100.0