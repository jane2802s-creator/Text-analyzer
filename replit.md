# Overview

This is a comprehensive Russian text style analyzer web application built with Flask. The application provides sophisticated text analysis capabilities including style classification and author similarity comparison. It features a modern single-page interface with tabbed navigation for text analysis and an interactive gaming mode where students compete to write in the style of famous authors. The application works entirely offline without external APIs, using advanced heuristic-based linguistic analysis for both Russian and English texts.

## Key Features Implemented

### Text Analysis Engine
- **Language Detection**: Automatic Russian/English detection based on Cyrillic vs Latin character ratios
- **Advanced Tokenization**: Smart sentence splitting handling punctuation, quotes, and ellipses
- **POS Tagging**: Heuristic-based Russian and English part-of-speech identification
- **Syllable Counting**: Vowel-based syllable counting with language-specific rules
- **Style Classification**: Automatic classification into научный/художественный/публицистический styles
- **Comprehensive Metrics**: Average sentence length, verb/adjective counts, complex word analysis

### Gaming and Competition Mode
- **Author Similarity Engine**: Cosine similarity-based comparison with 6 famous authors
- **Leaderboard System**: Persistent JSON-based ranking of student submissions
- **Real-time Feedback**: Instant similarity scores and key feature identification
- **Multi-author Comparison**: Complete similarity breakdown for all authors

### User Interface
- **Modern Russian UI**: Clean Tailwind CSS-based interface with smooth animations
- **Interactive Visualizations**: Progress bars and visual metric displays
- **Responsive Design**: Works across desktop and mobile devices
- **Tab-based Navigation**: Seamless switching between analysis and gaming modes

### Export and Reporting
- **PDF Report Generation**: Professional reports with complete analysis metrics
- **Data Persistence**: Reliable leaderboard storage with error handling
- **Download Capabilities**: One-click PDF export functionality

### Testing and Quality
- **Comprehensive Test Suite**: 27 unit tests covering all core functionality
- **End-to-end Validation**: Complete workflow testing from UI to backend
- **Robust Error Handling**: Graceful handling of edge cases and user errors

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Single-page application** with tab-based navigation using vanilla JavaScript
- **Tailwind CSS** for styling with custom CSS for animations and transitions
- **Responsive design** that works across different screen sizes
- **Interactive elements** including progress bars, modals, and real-time feedback

## Backend Architecture
- **Flask web framework** serving as the main application server
- **Modular design** with separate utility modules for text analysis and author comparison
- **File-based storage** using JSON for leaderboard persistence
- **Template rendering** with Jinja2 for server-side HTML generation

## Core Analysis Engine
- **Language detection** based on Cyrillic vs Latin character ratios
- **Heuristic-based tokenization** for sentences and words without heavy NLP models
- **Rule-based POS tagging** using suffix patterns for Russian and English
- **Syllable counting** using vowel-based heuristics
- **Style classification** into scientific, artistic, or journalistic categories

## Author Comparison System
- **Style fingerprinting** using 4-dimensional feature vectors (sentence length, verb rate, adjective rate, complex word rate)
- **Cosine similarity** calculation for comparing user text to author profiles
- **Predefined author profiles** for Tolstoy, Hemingway, Chekhov, Dostoevsky, Pushkin, and Orwell
- **Feature normalization** to ensure consistent comparison across different text lengths

## Data Storage
- **JSON file storage** for leaderboard data in `storage/leaderboard.json`
- **In-memory storage** for author fingerprints and analysis results
- **Session management** using Flask's built-in session handling

## Text Processing Pipeline
1. **Language detection** → **Sentence tokenization** → **Word extraction**
2. **POS tagging** → **Syllable counting** → **Metric calculation**
3. **Style classification** → **Author comparison** → **Results presentation**

# External Dependencies

## Python Libraries
- **Flask** - Web framework for the main application
- **Werkzeug** - WSGI utilities for file handling and security
- **NumPy** - Mathematical operations for vector calculations (used in style fingerprinting)

## Frontend Libraries
- **Tailwind CSS** (CDN) - Utility-first CSS framework for styling
- **Standard JavaScript** - No additional frontend frameworks

## Development Tools
- **pytest** - Testing framework for unit tests
- **Python standard library** - File operations, JSON handling, regular expressions, mathematical functions

## Linguistic Resources
- **Built-in word lists** - ~200 common English verbs for POS tagging
- **Regex patterns** - For Russian and English morphological analysis
- **Heuristic rules** - For syllable counting and grammatical classification

The application is designed to be completely self-contained with no external API dependencies, making it suitable for offline use and educational environments.