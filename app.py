#!/usr/bin/env python3
"""
Анализатор стиля текста - Flask веб-приложение
Автор: AI Assistant
"""

import os
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import tempfile

from utils.text_analysis import TextAnalyzer
from utils.style_fingerprints import AuthorComparator

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'your-secret-key-here')

# Инициализация анализаторов
text_analyzer = TextAnalyzer()
author_comparator = AuthorComparator()

# Путь к файлу лидерборда
LEADERBOARD_FILE = 'storage/leaderboard.json'

def load_leaderboard():
    """Загружает данные лидерборда из JSON файла"""
    if not os.path.exists(LEADERBOARD_FILE):
        return []
    
    try:
        with open(LEADERBOARD_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

def save_leaderboard(data):
    """Сохраняет данные лидерборда в JSON файл"""
    os.makedirs(os.path.dirname(LEADERBOARD_FILE), exist_ok=True)
    with open(LEADERBOARD_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route('/')
def index():
    """Главная страница приложения"""
    leaderboard = load_leaderboard()
    authors = list(author_comparator.author_fingerprints.keys())
    return render_template('index.html', leaderboard=leaderboard, authors=authors)

@app.route('/analyze', methods=['POST'])
def analyze_text():
    """Анализ текста и возврат результатов в JSON"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'Текст не может быть пустым'}), 400
        
        # Проверка минимальной длины текста
        word_count = len(text_analyzer.extract_words(text))
        if word_count < 50:
            return jsonify({
                'warning': 'Мало текста для устойчивого анализа (менее 50 слов)',
                'word_count': word_count
            }), 200
        
        # Выполнение анализа
        analysis_result = text_analyzer.analyze_text(text)
        
        return jsonify(analysis_result)
        
    except Exception as e:
        app.logger.error(f"Ошибка при анализе текста: {str(e)}")
        return jsonify({'error': 'Произошла ошибка при анализе текста'}), 500

@app.route('/game/submit', methods=['POST'])
def submit_game():
    """Отправка результата игрового режима"""
    try:
        data = request.get_json()
        student_name = data.get('student_name', '').strip()
        text = data.get('text', '').strip()
        
        if not student_name or not text:
            return jsonify({'error': 'Имя студента и текст обязательны'}), 400
        
        # Проверка минимальной длины текста
        word_count = len(text_analyzer.extract_words(text))
        if word_count < 50:
            return jsonify({
                'error': 'Недостаточно текста для анализа (менее 50 слов)'
            }), 400
        
        # Анализ текста
        analysis_result = text_analyzer.analyze_text(text)
        
        # Сравнение с авторами
        similarity_results = author_comparator.compare_with_authors(analysis_result)
        best_match = max(similarity_results, key=lambda x: x['similarity'])
        
        # Создание записи для лидерборда
        entry = {
            'student_name': student_name,
            'target_author': best_match['author'],
            'similarity': round(best_match['similarity'], 1),
            'key_features': best_match['key_features'],
            'datetime': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'metrics': {
                'asl': round(analysis_result['avg_sentence_length'], 1),
                'verb_rate': round(analysis_result['verb_rate'], 1),
                'adj_rate': round(analysis_result['adj_rate'], 1),
                'complex_rate': round(analysis_result['complex_rate'], 1)
            }
        }
        
        # Сохранение в лидерборд
        leaderboard = load_leaderboard()
        leaderboard.append(entry)
        
        # Сортировка по убыванию сходства
        leaderboard.sort(key=lambda x: x['similarity'], reverse=True)
        
        # Ограничение до 100 записей
        if len(leaderboard) > 100:
            leaderboard = leaderboard[:100]
        
        save_leaderboard(leaderboard)
        
        return jsonify({
            'success': True,
            'result': entry,
            'all_similarities': similarity_results
        })
        
    except Exception as e:
        app.logger.error(f"Ошибка при отправке игры: {str(e)}")
        return jsonify({'error': 'Произошла ошибка при обработке запроса'}), 500

@app.route('/report')
def generate_report():
    """Генерация PDF отчёта"""
    try:
        text = request.args.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'Текст для отчёта не предоставлен'}), 400
        
        # Анализ текста
        analysis_result = text_analyzer.analyze_text(text)
        
        # Генерация PDF
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfbase import pdfutils
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfbase import pdfmetrics
        
        # Создание временного файла
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        
        c = canvas.Canvas(temp_file.name, pagesize=A4)
        width, height = A4
        
        # Заголовок
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, height - 50, "Отчёт анализа стиля текста")
        
        # Основные метрики
        y = height - 100
        c.setFont("Helvetica", 12)
        
        metrics = [
            f"Средняя длина предложения: {analysis_result['avg_sentence_length']:.1f} слов",
            f"Количество глаголов: {analysis_result['verb_count']}",
            f"Количество прилагательных: {analysis_result['adj_count']}",
            f"Сложные слова (≥4 слогов): {analysis_result['complex_word_count']}",
            f"Общее количество слов: {analysis_result['word_count']}",
            f"Количество предложений: {analysis_result['sentence_count']}",
            "",
            f"Определённый стиль: {analysis_result['style']}",
            "",
            "Объяснение:",
        ]
        
        for metric in metrics:
            c.drawString(50, y, metric)
            y -= 20
        
        # Объяснение стиля
        for explanation in analysis_result['explanation']:
            c.drawString(70, y, f"• {explanation}")
            y -= 15
        
        c.save()
        
        return send_file(temp_file.name, as_attachment=True, 
                        download_name='text_analysis_report.pdf',
                        mimetype='application/pdf')
        
    except Exception as e:
        app.logger.error(f"Ошибка при генерации отчёта: {str(e)}")
        return jsonify({'error': 'Произошла ошибка при генерации отчёта'}), 500

@app.route('/reset', methods=['POST'])
def reset_data():
    """Сброс данных лидерборда"""
    try:
        save_leaderboard([])
        return jsonify({'success': True, 'message': 'Данные успешно сброшены'})
    except Exception as e:
        app.logger.error(f"Ошибка при сбросе данных: {str(e)}")
        return jsonify({'error': 'Произошла ошибка при сбросе данных'}), 500

if __name__ == '__main__':
    # Создание директории для хранения данных, если она не существует
    os.makedirs('storage', exist_ok=True)
    
    # Запуск приложения
    app.run(host='0.0.0.0', port=5000, debug=True)