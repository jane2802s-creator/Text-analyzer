"""
Модуль сравнения с отпечатками стилей известных авторов
Использует векторы признаков для вычисления сходства
"""

import math
from typing import Dict, List, Tuple
import numpy as np

class AuthorComparator:
    """Сравнение текста с стилистическими отпечатками известных авторов"""
    
    def __init__(self):
        # Отпечатки стилей авторов: [ASL, VerbRate, AdjRate, ComplexRate]
        # Данные собраны из литературоведческих характеристик
        self.author_fingerprints = {
            'Толстой': {
                'vector': [30.0, 12.0, 13.0, 23.0],  # Очень длинные предложения, умеренные глаголы, высокие прилагательные, высокая сложность
                'description': 'Длинные предложения, богатая лексика, философские размышления'
            },
            'Хемингуэй': {
                'vector': [9.0, 23.0, 7.0, 8.5],  # Короткие предложения, много глаголов, мало прилагательных, простая лексика
                'description': 'Лаконичный стиль, динамичность, минимализм'
            },
            'Чехов': {
                'vector': [15.0, 14.0, 11.5, 14.0],  # Сбалансированный стиль
                'description': 'Сбалансированный стиль, точность выражения'
            },
            'Достоевский': {
                'vector': [22.0, 16.0, 10.5, 20.0],  # Длинные предложения, средне-высокий глагольность, психологизм
                'description': 'Психологическая глубина, сложная структура предложений'
            },
            'Пушкин': {
                'vector': [13.5, 15.0, 12.5, 12.0],  # Классическая гармония
                'description': 'Классическая ясность, гармоничность стиля'
            },
            'Орвелл': {
                'vector': [14.5, 20.0, 8.5, 13.0],  # Четкий стиль, много глаголов, умеренная сложность
                'description': 'Четкий политический стиль, прямолинейность'
            }
        }
        
        # Диапазоны для нормализации признаков
        self.feature_ranges = {
            'asl': [7.0, 35.0],      # Средняя длина предложения
            'verb_rate': [8.0, 28.0],    # Процент глаголов
            'adj_rate': [5.0, 18.0],     # Процент прилагательных  
            'complex_rate': [5.0, 30.0]  # Процент сложных слов
        }
    
    def normalize_features(self, asl: float, verb_rate: float, adj_rate: float, complex_rate: float) -> List[float]:
        """Нормализация признаков по MinMax в диапазоне [0, 1]"""
        features = [asl, verb_rate, adj_rate, complex_rate]
        ranges = [
            self.feature_ranges['asl'],
            self.feature_ranges['verb_rate'],
            self.feature_ranges['adj_rate'],
            self.feature_ranges['complex_rate']
        ]
        
        normalized = []
        for feature, (min_val, max_val) in zip(features, ranges):
            # MinMax нормализация с ограничением в [0, 1]
            normalized_val = (feature - min_val) / (max_val - min_val)
            normalized_val = max(0.0, min(1.0, normalized_val))
            normalized.append(normalized_val)
        
        return normalized
    
    def cosine_similarity(self, vector1: List[float], vector2: List[float]) -> float:
        """Вычисление косинусного сходства между векторами"""
        # Преобразование в numpy массивы
        v1 = np.array(vector1)
        v2 = np.array(vector2)
        
        # Вычисление косинусного сходства
        dot_product = np.dot(v1, v2)
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)
        
        if norm_v1 == 0 or norm_v2 == 0:
            return 0.0
        
        return dot_product / (norm_v1 * norm_v2)
    
    def euclidean_distance(self, vector1: List[float], vector2: List[float]) -> float:
        """Вычисление евклидова расстояния между векторами"""
        v1 = np.array(vector1)
        v2 = np.array(vector2)
        return float(np.linalg.norm(v1 - v2))
    
    def calculate_similarity_percentage(self, text_vector: List[float], author_vector: List[float]) -> float:
        """Вычисление процента сходства на основе комбинации метрик"""
        # Нормализация векторов авторов
        author_normalized = self.normalize_features(*author_vector)
        
        # Косинусное сходство (основная метрика)
        cosine_sim = self.cosine_similarity(text_vector, author_normalized)
        
        # Евклидово расстояние (дополнительная метрика)
        euclidean_dist = self.euclidean_distance(text_vector, author_normalized)
        
        # Преобразование расстояния в сходство (обратная величина)
        # Максимальное возможное расстояние в нормализованном пространстве = sqrt(4) = 2
        distance_similarity = 1.0 - (euclidean_dist / 2.0)
        
        # Комбинированная оценка сходства (60% косинус + 40% расстояние)
        combined_similarity = 0.6 * cosine_sim + 0.4 * distance_similarity
        
        # Преобразование в проценты и ограничение диапазона
        percentage = max(0.0, min(100.0, combined_similarity * 100))
        
        return percentage
    
    def get_key_features(self, text_metrics: Dict, author_name: str) -> str:
        """Определение ключевых признаков сходства с автором"""
        author_info = self.author_fingerprints[author_name]
        author_vector = author_info['vector']
        
        asl, verb_rate, adj_rate, complex_rate = (
            text_metrics['avg_sentence_length'],
            text_metrics['verb_rate'], 
            text_metrics['adj_rate'],
            text_metrics['complex_rate']
        )
        
        # Сравнение каждого признака
        features = []
        
        # ASL
        asl_diff = abs(asl - author_vector[0])
        if asl_diff < 3:
            features.append("длина предложений")
        
        # Verb rate
        verb_diff = abs(verb_rate - author_vector[1])
        if verb_diff < 4:
            features.append("использование глаголов")
        
        # Adjective rate
        adj_diff = abs(adj_rate - author_vector[2])
        if adj_diff < 3:
            features.append("использование прилагательных")
        
        # Complex rate
        complex_diff = abs(complex_rate - author_vector[3])
        if complex_diff < 5:
            features.append("сложность лексики")
        
        if not features:
            features = ["общий стилистический паттерн"]
        
        return ", ".join(features)
    
    def compare_with_authors(self, text_metrics: Dict) -> List[Dict]:
        """Сравнение текста со всеми авторами и возврат результатов"""
        asl = text_metrics['avg_sentence_length']
        verb_rate = text_metrics['verb_rate']
        adj_rate = text_metrics['adj_rate']
        complex_rate = text_metrics['complex_rate']
        
        # Нормализация признаков текста
        text_normalized = self.normalize_features(asl, verb_rate, adj_rate, complex_rate)
        
        results = []
        
        for author_name, author_info in self.author_fingerprints.items():
            # Вычисление сходства
            similarity = self.calculate_similarity_percentage(text_normalized, author_info['vector'])
            
            # Определение ключевых признаков
            key_features = self.get_key_features(text_metrics, author_name)
            
            results.append({
                'author': author_name,
                'similarity': similarity,
                'key_features': key_features,
                'description': author_info['description']
            })
        
        # Сортировка по убыванию сходства
        results.sort(key=lambda x: x['similarity'], reverse=True)
        
        return results
    
    def get_author_info(self, author_name: str) -> Dict:
        """Получение информации об авторе"""
        return self.author_fingerprints.get(author_name, {})
    
    def add_custom_author(self, name: str, asl: float, verb_rate: float, adj_rate: float, complex_rate: float, description: str = ""):
        """Добавление пользовательского автора"""
        self.author_fingerprints[name] = {
            'vector': [asl, verb_rate, adj_rate, complex_rate],
            'description': description or f"Пользовательский автор: {name}"
        }