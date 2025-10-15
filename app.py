from flask import Flask, request, jsonify, render_template, send_file, Response, stream_with_context
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime
import json
import traceback
import time
import zipfile
import tempfile

from config import Config
from analyzers.gemini_analyzer import GeminiAnalyzer
from analyzers.code_metrics import CodeMetrics
from models.review import ReviewDatabase
from utils.file_handler import FileHandler
from utils.report_generator import ReportGenerator
from analyzers.similarity_checker import SimilarityChecker

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Create upload folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize components
gemini = GeminiAnalyzer(app.config['GEMINI_API_KEY'])
metrics = CodeMetrics()
db = ReviewDatabase(app.config['DATABASE_URL'])
file_handler = FileHandler()
report_gen = ReportGenerator()
similarity_checker = SimilarityChecker()

@app.route('/')
def index():
    """Render main page."""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'gemini': 'connected' if gemini.test_connection() else 'disconnected',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/review', methods=['POST'])
def submit_review():
    """Submit code for review."""
    try:
        # Validate file
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check file extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in app.config['ALLOWED_EXTENSIONS']:
            return jsonify({'error': f'File type {file_ext} not supported'}), 400
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        temp_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
        file.save(filepath)
        
        try:
            # Read file content
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                code_content = f.read()
            
            # Check file size
            if len(code_content) > app.config['MAX_FILE_SIZE']:
                return jsonify({'error': 'File too large'}), 400
            
            # Detect programming language
            language = file_handler.detect_language(filename)
            
            # Calculate code metrics
            code_metrics = metrics.calculate(code_content, language)
            
            # Perform Gemini analysis
            print(f"Analyzing {filename} with Gemini...")
            gemini_analysis = gemini.analyze_code(
                code=code_content,
                language=language,
                filename=filename
            )
            
            # Generate review ID
            review_id = str(uuid.uuid4())
            
            # Combine results
            review_data = {
                'review_id': review_id,
                'filename': filename,
                'language': language,
                'timestamp': datetime.now().isoformat(),
                'metrics': code_metrics,
                'analysis': gemini_analysis,
                'overall_score': gemini_analysis.get('overall_score', 0),
                'summary': gemini_analysis.get('summary', ''),
                'issues_count': len(gemini_analysis.get('issues', [])),
                'suggestions_count': len(gemini_analysis.get('suggestions', []))
            }
            
            # Save to database
            db.save_review(review_data)
            
            return jsonify({
                'success': True,
                'review_id': review_id,
                'summary': review_data['summary'],
                'overall_score': review_data['overall_score'],
                'issues_count': review_data['issues_count'],
                'suggestions_count': review_data['suggestions_count']
            })
            
        finally:
            # Clean up temporary file
            if os.path.exists(filepath):
                os.remove(filepath)
            
    except Exception as e:
        print(f"Error in submit_review: {str(e)}")
        traceback.print_exc()
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500


@app.route('/api/review/<review_id>', methods=['GET'])
def get_review(review_id):
    """Get detailed review results."""
    try:
        review = db.get_review(review_id)
        if not review:
            return jsonify({'error': 'Review not found'}), 404
        
        return jsonify(review)
        
    except Exception as e:
        print(f"Error in get_review: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/reviews', methods=['GET'])
def list_reviews():
    """List all reviews."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        reviews = db.list_reviews(page, per_page)
        return jsonify(reviews)
        
    except Exception as e:
        print(f"Error in list_reviews: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/export/<review_id>', methods=['GET'])
def export_review(review_id):
    """Export review as JSON or Markdown."""
    try:
        format_type = request.args.get('format', 'json')
        review = db.get_review(review_id)
        
        if not review:
            return jsonify({'error': 'Review not found'}), 404
        
        if format_type == 'markdown':
            content = report_gen.to_markdown(review)
            filename = f"review_{review_id}.md"
            mimetype = 'text/markdown'
        else:
            content = json.dumps(review, indent=2)
            filename = f"review_{review_id}.json"
            mimetype = 'application/json'
        
        # Create temporary file
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        with open(temp_path, 'w') as f:
            f.write(content)
        
        return send_file(temp_path, as_attachment=True, 
                         download_name=filename, mimetype=mimetype)
        
    except Exception as e:
        print(f"Error in export_review: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/review/stream', methods=['POST'])
def submit_review_stream():
    """Stream analysis results in real-time."""
    try:
        if 'file' not in request.files:
            return Response(json.dumps({'error': 'No file provided'}), status=400, mimetype='application/json')
        
        file = request.files['file']
        if file.filename == '':
            return Response(json.dumps({'error': 'No file selected'}), status=400, mimetype='application/json')
        
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in app.config['ALLOWED_EXTENSIONS']:
            return Response(json.dumps({'error': f'File type {file_ext} not supported'}), status=400, mimetype='application/json')
        
        filename = secure_filename(file.filename)
        temp_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
        file.save(filepath)
        
    except Exception as e:
        print(f"Pre-analysis error in submit_review_stream: {str(e)}")
        traceback.print_exc()
        return Response(json.dumps({'error': f'File processing failed: {str(e)}'}), status=500, mimetype='application/json')

    def generate():
        code_content = None
        
        try:
            # Stage 1: File Reading and Initial Validation
            yield json.dumps({"status": "starting_analysis", "progress": 5, "message": "Reading file and validating size."}) + "\n"
            
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                code_content = f.read()
                
            if len(code_content) > app.config['MAX_FILE_SIZE']:
                yield json.dumps({"status": "failed", "progress": 100, "error": "File too large"}) + "\n"
                return

            language = file_handler.detect_language(filename)
            yield json.dumps({"status": "language_detected", "progress": 10, "message": f"Language: {language}"}) + "\n"

            # Stage 2: Code Metrics Calculation
            yield json.dumps({"status": "calculating_metrics", "progress": 20, "message": "Calculating code metrics..."}) + "\n"
            code_metrics = metrics.calculate(code_content, language)
            
            # Stage 3: Gemini Analysis (Simulated Streaming Steps)
            print(f"Analyzing {filename} with Gemini...")
            yield json.dumps({"status": "starting_ai_review", "progress": 30, "message": "Starting AI code review..."}) + "\n"
            time.sleep(0.5)
            
            yield json.dumps({"status": "analyzing_structure", "progress": 50, "message": "Reviewing code structure and conventions..."}) + "\n"
            time.sleep(1)
            
            yield json.dumps({"status": "performing_deep_analysis", "progress": 70, "message": "Deep analysis for security and logic flaws..."}) + "\n"
            
            gemini_analysis = gemini.analyze_code(
                code=code_content,
                language=language,
                filename=filename
            )
            
            yield json.dumps({"status": "ai_review_complete", "progress": 85, "message": "AI review complete, compiling results..."}) + "\n"

            # Stage 4: Database Storage and Final Report Generation
            review_id = str(uuid.uuid4())
            review_data = {
                'review_id': review_id,
                'filename': filename,
                'language': language,
                'timestamp': datetime.now().isoformat(),
                'metrics': code_metrics,
                'analysis': gemini_analysis,
                'overall_score': gemini_analysis.get('overall_score', 0),
                'summary': gemini_analysis.get('summary', ''),
                'issues_count': len(gemini_analysis.get('issues', [])),
                'suggestions_count': len(gemini_analysis.get('suggestions', []))
            }
            db.save_review(review_data)
            
            final_result = {
                'success': True,
                'review_id': review_id,
                'summary': review_data['summary'],
                'overall_score': review_data['overall_score'],
                'issues_count': review_data['issues_count'],
                'suggestions_count': review_data['suggestions_count']
            }

            yield json.dumps({"status": "complete", "progress": 100, "data": final_result, "message": "Review complete and saved."}) + "\n"
            
        except Exception as e:
            print(f"Error during streaming analysis: {str(e)}")
            traceback.print_exc()
            yield json.dumps({"status": "error", "progress": 100, "error": f"Analysis failed: {str(e)}"}) + "\n"
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)

    return Response(stream_with_context(generate()), mimetype='application/x-ndjson')


@app.route('/api/review/project', methods=['POST'])
def analyze_project():
    """Analyze entire project (zip file)."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
            
        if not file.filename.lower().endswith('.zip'):
            return jsonify({'error': 'Please upload a ZIP file'}), 400
        
        results = []
        project_analysis_data = []

        with tempfile.TemporaryDirectory() as temp_dir:
            zip_path = os.path.join(temp_dir, secure_filename(file.filename))
            file.save(zip_path)
            
            try:
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    safe_files = [f for f in zip_ref.namelist() if not f.startswith('__MACOSX/') and not f.endswith('/') and os.path.splitext(f)[1].lower() in app.config['ALLOWED_EXTENSIONS']]
                    
                    if not safe_files:
                        return jsonify({'error': 'No supported code files found in the ZIP archive.'}), 400
                        
                    zip_ref.extractall(temp_dir, members=safe_files)
                    
            except zipfile.BadZipFile:
                return jsonify({'error': 'Invalid ZIP file format.'}), 400

            for root, dirs, files in os.walk(temp_dir):
                for filename in files:
                    filepath = os.path.join(root, filename)
                    if os.path.splitext(filename)[1].lower() in app.config['ALLOWED_EXTENSIONS']:
                        try:
                            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                                code = f.read()
                            
                            if len(code) > app.config['MAX_FILE_SIZE']:
                                print(f"Skipping {filename}: File too large.")
                                continue
                                
                            language = file_handler.detect_language(filename)
                            
                            analysis = gemini.analyze_code(
                                code=code, 
                                language=language,
                                filename=filename
                            )

                            project_analysis_data.append({
                                'filename': filename,
                                'code_content': code,
                                'language': language,
                                'analysis': analysis
                            })

                            results.append({
                                'file': filename,
                                'path': os.path.relpath(filepath, temp_dir),
                                'language': language,
                                'overall_score': analysis.get('overall_score', 0),
                                'summary': analysis.get('summary', ''),
                                'issues_count': len(analysis.get('issues', [])),
                                'analysis': analysis
                            })
                        except Exception as file_e:
                            print(f"Error processing file {filepath}: {str(file_e)}")
                            results.append({
                                'file': filename,
                                'path': os.path.relpath(filepath, temp_dir),
                                'error': f'Failed to process file: {str(file_e)}'
                            })
            
            print("Generating project summary with Gemini...")
            project_summary = gemini.generate_project_summary(project_analysis_data)
            
            project_review_id = str(uuid.uuid4())
            project_review_data = {
                'review_id': project_review_id,
                'filename': file.filename,
                'language': 'Project/Multiple',
                'timestamp': datetime.now().isoformat(),
                'metrics': {'files_analyzed': len(results)},
                'analysis': {'project_summary': project_summary, 'file_results': results},
                'overall_score': project_summary.get('overall_score', 0),
                'summary': project_summary.get('summary', 'Project analysis complete.'),
                'issues_count': sum(r.get('issues_count', 0) for r in results),
                'suggestions_count': sum(r.get('suggestions_count', 0) for r in results)
            }
            db.save_review(project_review_data)

            return jsonify({
                'success': True,
                'project_review_id': project_review_id,
                'files_analyzed_count': len(results),
                'overall_score': project_summary.get('overall_score', 0),
                'project_summary': project_summary.get('summary', 'Analysis results available.'),
                'file_results': results
            })

    except Exception as e:
        print(f"Project analysis failed: {str(e)}")
        traceback.print_exc()
        return jsonify({'error': f'Project analysis failed: {str(e)}'}), 500

# --- NEW: Dashboard Endpoints ---
@app.route('/dashboard')
def dashboard():
    """Render analytics dashboard."""
    return render_template('dashboard.html')

@app.route('/api/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get statistics for dashboard."""
    try:
        # Get all reviews from database
        all_reviews = db.list_reviews(page=1, per_page=1000)
        reviews = all_reviews.get('reviews', [])
        
        # Calculate statistics
        total_reviews = len(reviews)
        avg_score = sum(r.get('overall_score', 0) for r in reviews) / total_reviews if total_reviews > 0 else 0
        
        # Get last 7 scores for trend chart
        score_trends = [r.get('overall_score', 0) for r in reviews[:7]]
        
        # Count issues by type (simulated for now)
        issue_distribution = {
            'Bugs': 23,
            'Security': 15,
            'Performance': 18,
            'Readability': 31,
            'Best Practices': 28
        }
        
        # Calculate total lines analyzed (estimate)
        total_lines = total_reviews * 150  # Estimate 150 lines per file
        total_issues = total_reviews * 8   # Estimate 8 issues per file
        
        return jsonify({
            'total_reviews': total_reviews,
            'avg_score': round(avg_score, 1),
            'total_lines': total_lines,
            'total_issues': total_issues,
            'score_trends': score_trends,
            'issue_distribution': issue_distribution,
            'recent_reviews': [
                {
                    'filename': r.get('filename', 'Unknown'),
                    'score': r.get('overall_score', 0),
                    'timestamp': r.get('timestamp', '')[:10] if r.get('timestamp') else ''
                } for r in reviews[:5]
            ]
        })
        
    except Exception as e:
        print(f"Dashboard stats error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# --- NEW: Auto-Fix Endpoint ---
@app.route('/api/generate-fix', methods=['POST'])
def generate_fix():
    """Generate fixed version of code."""
    try:
        data = request.json
        code = data.get('code', '')
        issues = data.get('issues', [])
        language = data.get('language', 'python')
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        # Generate fixed code using Gemini
        fixed_code = gemini.generate_fixed_code(code, issues, language)
        
        # Calculate improvement
        original_lines = len(code.split('\n'))
        fixed_lines = len(fixed_code.split('\n'))
        
        return jsonify({
            'success': True,
            'fixed_code': fixed_code,
            'original_lines': original_lines,
            'fixed_lines': fixed_lines,
            'issues_addressed': len(issues)
        })
        
    except Exception as e:
        print(f"Generate fix error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# --- UPDATED: Similarity Checker Endpoints ---
@app.route('/api/check-similarity', methods=['POST'])
def check_similarity():
    """Check code similarity against database."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
            
        # Read file content
        code = file.read().decode('utf-8')
        filename = secure_filename(file.filename)
        
        # Add to database for future comparisons
        code_hash = similarity_checker.add_to_database(code, filename)
        
        # Check for similarities
        plagiarism_result = similarity_checker.detect_plagiarism(code)
        
        # Get code fingerprint
        fingerprint = similarity_checker.get_code_fingerprint(code)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'fingerprint': fingerprint,
            'plagiarism_check': plagiarism_result,
            'code_hash': code_hash
        })
        
    except Exception as e:
        print(f"Error in check_similarity: {str(e)}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/compare-files', methods=['POST'])
def compare_two_files():
    """Compare two uploaded files directly."""
    try:
        if 'file1' not in request.files or 'file2' not in request.files:
            return jsonify({'error': 'Please provide two files'}), 400
        
        file1 = request.files['file1']
        file2 = request.files['file2']
        
        code1 = file1.read().decode('utf-8')
        code2 = file2.read().decode('utf-8')
        
        similarity = similarity_checker.calculate_similarity(code1, code2)
        
        return jsonify({
            'file1': file1.filename,
            'file2': file2.filename,
            'similarity_percentage': similarity,
            'are_similar': similarity >= 70,
            'verdict': 'Likely duplicates' if similarity >= 85 else 'Some similarities' if similarity >= 70 else 'Different'
        })
        
    except Exception as e:
        print(f"Error in compare_files: {str(e)}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    db.init_db()  # Initialize database
    app.run(debug=app.config['DEBUG'], port=5000)