# 🚀 CodeIntelligence AI Platform

<div align="center">
  
  ![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
  ![Flask](https://img.shields.io/badge/Flask-2.3.2-green.svg)
  ![Gemini](https://img.shields.io/badge/Google%20Gemini-AI-red.svg)
  ![License](https://img.shields.io/badge/License-MIT-yellow.svg)
  ![Status](https://img.shields.io/badge/Status-Active-success.svg)
  
  <h3>Advanced AI-Powered Code Review Platform with Real-Time Analysis</h3>
  
  [Features](#-features) • [Demo](#-demo) • [Installation](#-installation) • [Tech Stack](#-tech-stack) • [API](#-api-documentation)
  
</div>

---

## 🎯 Overview

CodeIntelligence AI is an advanced code review platform that leverages **Google's Gemini AI** to provide comprehensive code analysis, automatic issue fixing, and plagiarism detection. Built to help developers improve code quality with actionable insights.

### 🏆 Key Differentiators

- **🤖 AI-Powered Analysis**: Utilizes Google Gemini Pro for intelligent, context-aware code reviews
- **🔧 Automatic Code Fixing**: Generates corrected code with all identified issues resolved
- **🔍 Plagiarism Detection**: Advanced similarity checking algorithm to ensure code originality
- **📊 Analytics Dashboard**: Beautiful visualizations of code quality trends over time
- **⚡ Real-Time Processing**: Get instant feedback on your code quality

## ✨ Features

### Core Functionality

| Feature | Description |
|---------|------------|
| **Multi-Language Support** | Supports 15+ programming languages including Python, JavaScript, Java, C++, Go, Ruby, PHP |
| **Comprehensive Analysis** | Checks for bugs, security vulnerabilities, performance issues, and best practices |
| **Smart Fix Generation** | AI automatically generates fixed versions of problematic code |
| **Similarity Detection** | Compares code against a database to detect potential plagiarism |
| **Code Metrics** | Detailed metrics including cyclomatic complexity, lines of code, and maintainability index |
| **Export Reports** | Download analysis reports in JSON format for documentation |

### Advanced Features

- **🎨 Modern Dark Theme UI** - Professional interface with smooth animations
- **📈 Score Tracking** - Track code quality improvements over time
- **🔐 Security Analysis** - Identifies potential security vulnerabilities
- **⚡ Performance Insights** - Detects bottlenecks and optimization opportunities
- **📝 Best Practices** - Ensures code follows industry standards

## 📸 Screenshots

<div align="center">
  <img src="screenshots/main-interface.png" alt="Main Interface" width="800"/>
  <p><i>Main Analysis Interface</i></p>
  
  <img src="screenshots/analysis-results.png" alt="Analysis Results" width="800"/>
  <p><i>Comprehensive Analysis Results</i></p>
  
  <img src="screenshots/dashboard.png" alt="Analytics Dashboard" width="800"/>
  <p><i>Analytics Dashboard</i></p>
</div>

## 🎬 Demo

### Live Demo
🔗 [Try it live](#) *(Add your deployed URL here)*

### Video Demo
🎥 [Watch on YouTube](#) *(Add your demo video link)*

### Quick Test

1. Upload any code file (Python, JavaScript, etc.)
2. Click "Analyze with Gemini AI"
3. View comprehensive analysis results
4. Generate fixed code with one click
5. Check similarity against code database

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 2.3.2
- **AI Engine**: Google Gemini Pro API
- **Database**: SQLite
- **Analysis Tools**: AST, Pylint, Radon

### Frontend
- **Languages**: HTML5, CSS3, JavaScript (ES6+)
- **Visualization**: Chart.js
- **Styling**: Custom CSS with Glassmorphism effects
- **Code Highlighting**: Prism.js

### Key Libraries
```python
Flask==2.3.2
google-generativeai==0.3.2
flask-cors==4.0.0
SQLAlchemy==2.0.23
pylint==3.0.0
radon==6.0.1