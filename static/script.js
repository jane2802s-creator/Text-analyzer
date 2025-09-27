// JavaScript для анализатора стиля текста

document.addEventListener('DOMContentLoaded', function() {
    // Элементы DOM
    const analysisTab = document.getElementById('analysis-tab');
    const gameTab = document.getElementById('game-tab');
    const analysisSection = document.getElementById('analysis-section');
    const gameSection = document.getElementById('game-section');
    const analysisForm = document.getElementById('analysis-form');
    const gameForm = document.getElementById('game-form');
    const resetBtn = document.getElementById('reset-btn');
    const downloadPdfBtn = document.getElementById('download-pdf');
    const clearLeaderboardBtn = document.getElementById('clear-leaderboard');
    const warningModal = document.getElementById('warning-modal');
    const closeWarningBtn = document.getElementById('close-warning');

    // Переключение табов
    analysisTab.addEventListener('click', () => switchTab('analysis'));
    gameTab.addEventListener('click', () => switchTab('game'));

    function switchTab(tab) {
        if (tab === 'analysis') {
            analysisTab.classList.add('active');
            gameTab.classList.remove('active');
            analysisSection.classList.remove('hidden');
            gameSection.classList.add('hidden');
        } else {
            gameTab.classList.add('active');
            analysisTab.classList.remove('active');
            gameSection.classList.remove('hidden');
            analysisSection.classList.add('hidden');
        }
    }

    // Обработка формы анализа
    analysisForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const textInput = document.getElementById('text-input');
        const text = textInput.value.trim();
        
        if (!text) {
            showWarning('Ошибка', 'Пожалуйста, введите текст для анализа');
            return;
        }

        // Показать индикатор загрузки
        const submitBtn = e.target.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.classList.add('loading');
        submitBtn.disabled = true;

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text })
            });

            const result = await response.json();

            if (response.ok) {
                if (result.warning) {
                    showWarning('Предупреждение', result.warning);
                } else {
                    displayAnalysisResults(result);
                }
            } else {
                showWarning('Ошибка', result.error || 'Произошла ошибка при анализе');
            }
        } catch (error) {
            showWarning('Ошибка', 'Произошла ошибка сети. Попробуйте ещё раз.');
        } finally {
            // Убрать индикатор загрузки
            submitBtn.classList.remove('loading');
            submitBtn.disabled = false;
            submitBtn.textContent = originalText;
        }
    });

    // Обработка игровой формы
    gameForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const studentName = document.getElementById('student-name').value.trim();
        const gameText = document.getElementById('game-text').value.trim();
        
        if (!studentName || !gameText) {
            showWarning('Ошибка', 'Пожалуйста, заполните все поля');
            return;
        }

        // Показать индикатор загрузки
        const submitBtn = e.target.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.classList.add('loading');
        submitBtn.disabled = true;

        try {
            const response = await fetch('/game/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    student_name: studentName, 
                    text: gameText 
                })
            });

            const result = await response.json();

            if (response.ok) {
                displayGameResult(result);
                updateLeaderboard(result.result);
            } else {
                showWarning('Ошибка', result.error || 'Произошла ошибка при обработке');
            }
        } catch (error) {
            showWarning('Ошибка', 'Произошла ошибка сети. Попробуйте ещё раз.');
        } finally {
            // Убрать индикатор загрузки
            submitBtn.classList.remove('loading');
            submitBtn.disabled = false;
            submitBtn.textContent = originalText;
        }
    });

    // Кнопка сброса
    resetBtn.addEventListener('click', function() {
        document.getElementById('text-input').value = '';
        document.getElementById('analysis-results').classList.add('hidden');
    });

    // Скачивание PDF
    downloadPdfBtn.addEventListener('click', function() {
        const text = document.getElementById('text-input').value.trim();
        if (text) {
            const url = '/report?' + new URLSearchParams({ text: text });
            window.open(url, '_blank');
        }
    });

    // Очистка лидерборда
    clearLeaderboardBtn.addEventListener('click', async function() {
        if (confirm('Вы уверены, что хотите очистить лидерборд?')) {
            try {
                const response = await fetch('/reset', { method: 'POST' });
                const result = await response.json();
                
                if (response.ok) {
                    document.getElementById('leaderboard-body').innerHTML = 
                        '<tr><td colspan="5" class="text-center text-gray-500 py-8">Пока нет записей в лидерборде</td></tr>';
                } else {
                    showWarning('Ошибка', result.error || 'Произошла ошибка при очистке');
                }
            } catch (error) {
                showWarning('Ошибка', 'Произошла ошибка сети.');
            }
        }
    });

    // Закрытие модального окна предупреждений
    closeWarningBtn.addEventListener('click', function() {
        warningModal.classList.add('hidden');
    });

    // Функции отображения результатов
    function displayAnalysisResults(result) {
        // Показать блок результатов
        document.getElementById('analysis-results').classList.remove('hidden');
        
        // Основная плашка с результатом
        document.getElementById('detected-style').textContent = result.style;
        document.getElementById('style-explanation').innerHTML = 
            result.explanation.map(exp => `• ${exp}`).join('<br>');
        
        // Заполнение метрик
        document.getElementById('asl-value').textContent = `${result.avg_sentence_length.toFixed(1)} слов`;
        document.getElementById('verbs-value').textContent = result.verb_count;
        document.getElementById('adj-value').textContent = result.adj_count;
        document.getElementById('complex-value').textContent = result.complex_word_count;
        
        // Дополнительная информация
        document.getElementById('word-count').textContent = result.word_count;
        document.getElementById('sentence-count').textContent = result.sentence_count;
        document.getElementById('detected-language').textContent = 
            result.language === 'russian' ? 'Русский' : 'Английский';
        document.getElementById('verb-rate').textContent = `${result.verb_rate.toFixed(1)}%`;
        document.getElementById('adj-rate').textContent = `${result.adj_rate.toFixed(1)}%`;
        document.getElementById('complex-rate').textContent = `${result.complex_rate.toFixed(1)}%`;
        
        // Анимация прогресс-баров
        setTimeout(() => {
            updateProgressBar('asl-bar', result.avg_sentence_length, 35);
            updateProgressBar('verbs-bar', result.verb_rate, 30);
            updateProgressBar('adj-bar', result.adj_rate, 20);
            updateProgressBar('complex-bar', result.complex_rate, 30);
        }, 300);
    }

    function displayGameResult(result) {
        const gameResult = document.getElementById('game-result');
        gameResult.classList.remove('hidden');
        
        // Основной результат
        document.getElementById('winner-author').textContent = result.result.target_author;
        document.getElementById('similarity-score').textContent = `Сходство: ${result.result.similarity}%`;
        document.getElementById('key-features').textContent = `Ключевые признаки: ${result.result.key_features}`;
        
        // Все сходства
        const allSimilarities = document.getElementById('all-similarities');
        allSimilarities.innerHTML = '';
        
        result.all_similarities.forEach(sim => {
            const div = document.createElement('div');
            div.className = 'flex justify-between items-center p-3 bg-gray-50 rounded-lg';
            div.innerHTML = `
                <div>
                    <span class="font-semibold">${sim.author}</span>
                    <span class="text-sm text-gray-600 block">${sim.description}</span>
                </div>
                <div class="text-right">
                    <span class="font-bold text-lg ${sim.similarity > 70 ? 'text-green-600' : sim.similarity > 50 ? 'text-yellow-600' : 'text-red-600'}">${sim.similarity.toFixed(1)}%</span>
                    <div class="text-xs text-gray-500">${sim.key_features}</div>
                </div>
            `;
            allSimilarities.appendChild(div);
        });

        // Скролл к результату
        gameResult.scrollIntoView({ behavior: 'smooth' });
    }

    function updateLeaderboard(entry) {
        const tbody = document.getElementById('leaderboard-body');
        
        // Удалить сообщение о пустом лидерборде, если оно есть
        const emptyMessage = tbody.querySelector('td[colspan="5"]');
        if (emptyMessage) {
            emptyMessage.parentElement.remove();
        }
        
        // Создать новую строку
        const row = document.createElement('tr');
        row.className = 'border-b border-gray-200 leaderboard-entry';
        row.innerHTML = `
            <td class="px-4 py-2 text-sm text-gray-900">${entry.student_name}</td>
            <td class="px-4 py-2 text-sm text-gray-900">${entry.target_author}</td>
            <td class="px-4 py-2 text-sm font-semibold text-green-600">${entry.similarity}%</td>
            <td class="px-4 py-2 text-sm text-gray-900">${entry.key_features}</td>
            <td class="px-4 py-2 text-sm text-gray-500">${entry.datetime}</td>
        `;
        
        // Вставить в начало таблицы
        tbody.insertBefore(row, tbody.firstChild);
    }

    function updateProgressBar(barId, value, maxValue) {
        const bar = document.getElementById(barId);
        const percentage = Math.min(100, (value / maxValue) * 100);
        bar.style.width = `${percentage}%`;
    }

    function showWarning(title, message) {
        document.getElementById('warning-title').textContent = title;
        document.getElementById('warning-message').textContent = message;
        warningModal.classList.remove('hidden');
    }

    // Автосохранение формы (для удобства пользователя)
    const textInput = document.getElementById('text-input');
    textInput.addEventListener('input', function() {
        localStorage.setItem('analyzer_text', this.value);
    });

    // Восстановление текста при загрузке
    const savedText = localStorage.getItem('analyzer_text');
    if (savedText) {
        textInput.value = savedText;
    }

    // Очистка localStorage при сбросе
    resetBtn.addEventListener('click', function() {
        localStorage.removeItem('analyzer_text');
    });
});