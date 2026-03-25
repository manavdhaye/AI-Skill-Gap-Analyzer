# app.py
from flask import Flask, render_template, request, jsonify
import os
import tempfile

# Import your compiled LangGraph app
from advanced_gap_analyzer import skill_gap_analyser_workflow

app = Flask(__name__)

@app.route('/')
def index():
    """Serves the main frontend UI."""
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Handles the form submission from the frontend."""
    if 'resume' not in request.files or 'jd' not in request.form:
        return jsonify({'error': 'Missing resume file or job description'}), 400
        
    resume_file = request.files['resume']
    jd_text = request.form['jd']
    
    if resume_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    # Save the uploaded file temporarily
    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, resume_file.filename)
    resume_file.save(temp_path)

    try:
        # ==========================================
        # 🔴 LIVE AI MODE (Fully Dynamic)
        # ==========================================
        initial_state = {"resume_source": temp_path, "jd_text": jd_text}
        
        # This triggers your LangGraph AI agents
        final_state = skill_gap_analyser_workflow.invoke(initial_state)
        
        # This grabs the dynamic JSON output from the AI
        payload = final_state["final_response"]

        # Clean up the temporary PDF file to save space
        os.remove(temp_path)
        
        # Return the dynamic AI data to the frontend
        return jsonify(payload)

    except Exception as e:
        print(f"Backend Error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)