import os
import pandas as pd
from flask import Flask, request, jsonify, send_file, render_template, abort
from werkzeug.utils import secure_filename
from modules.pdf_generator import generate_pdf
from modules.visualizer import create_visuals

# --- Configuration ---
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
ALLOWED_EXTENSIONS = {'csv'}

# --- Create the Flask app instance FIRST ---
app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

# --- Ensure directories exist ---
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(os.path.join(OUTPUT_FOLDER, 'charts'), exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- Now you can use the @app.route decorators ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_and_process():
    if 'file' not in request.files:
        return jsonify(success=False, error="No file part in the request."), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify(success=False, error="No file selected."), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        csv_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(csv_path)

        try:
            df = pd.read_csv(csv_path)
            
            duplicates_before = df.duplicated().sum()
            df.drop_duplicates(inplace=True)
            
            summary = {
                "filename": filename,
                "rows": int(df.shape[0]),
                "columns": int(df.shape[1]),
                "column_names": list(df.columns),
                "duplicates_removed": int(duplicates_before),
                "missing_values": {col: int(df[col].isnull().sum()) for col in df.columns}
            }

            # --- START: New Business-Centric Insights Generation ---
            insights = []
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns
            numeric_cols = df.select_dtypes(include=['number']).columns

            # Insight 1: Analyze the top and bottom performers in a key category.
            if len(categorical_cols) > 0:
                cat_col = categorical_cols[0]
                value_counts = df[cat_col].value_counts()
                if len(value_counts) > 1:
                    top_performer = value_counts.index[0]
                    bottom_performer = value_counts.index[-1]
                    insights.append(f"<strong>Top Performer Analysis:</strong> Your best performer in <strong>'{cat_col}'</strong> is <strong>{top_performer}</strong>, while <strong>{bottom_performer}</strong> is the lowest. <strong>Suggestion:</strong> Investigate what drives success in your top category and see if those strategies can be applied to lift your underperformers.")

            # Insight 2: Analyze the primary numerical column for business strategy.
            if len(numeric_cols) > 0:
                num_col = numeric_cols[0]
                average_value = df[num_col].mean()
                max_value = df[num_col].max()
                
                # Suggestion based on the average value
                insights.append(f"<strong>Strategic Pricing:</strong> The average value for <strong>'{num_col}'</strong> is <strong>{average_value:,.2f}</strong>. <strong>Suggestion:</strong> Are your current marketing and pricing strategies aligned to maximize this average value, or is there an opportunity to upsell?")
                
                # Suggestion based on outliers / high-value segments
                if max_value > average_value * 4: # If the max value is more than 4x the average
                    insights.append(f"<strong>High-Value Segment:</strong> You have transactions/entries as high as <strong>{max_value:,.2f}</strong>, far exceeding the average. <strong>Suggestion:</strong> Identify and analyze these high-value entries. They could represent a lucrative customer segment or a key product line worth focusing on.")

            # Insight 3: Comment on Data Integrity from a business perspective.
            if summary['duplicates_removed'] > 0:
                insights.append(f"<strong>Data Integrity:</strong> We removed <strong>{summary['duplicates_removed']}</strong> duplicate records. <strong>Suggestion:</strong> Reliable business decisions depend on clean data. Reviewing the data collection process can improve future analysis accuracy.")

            if not insights:
                insights.append("Upload a dataset with both categorical (text) and numerical columns for more detailed business insights.")
            # --- END: New Business-Centric Insights Generation ---

            chart_paths = create_visuals(df, app.config['OUTPUT_FOLDER'])

            pdf_path = os.path.join(app.config['OUTPUT_FOLDER'], f"report_{os.path.splitext(filename)[0]}.pdf")
            static_chart_paths = [os.path.join(app.config['OUTPUT_FOLDER'], path) for path in chart_paths]
            generate_pdf(summary, static_chart_paths, pdf_path)
            
            return jsonify({
                "success": True,
                "summary": summary,
                "charts": [f"/output/{path}" for path in chart_paths],
                "report_url": f"/report/{os.path.basename(pdf_path)}",
                "insights": insights
            })

        except Exception as e:
            return jsonify(success=False, error=f"An error occurred: {str(e)}"), 500
    
    return jsonify(success=False, error="Invalid file type."), 400

@app.route('/output/charts/<filename>')
def serve_chart(filename):
    chart_path = os.path.join(app.config['OUTPUT_FOLDER'], 'charts', filename)
    if os.path.exists(chart_path):
        return send_file(chart_path, mimetype='image/png')
    abort(404)
    
@app.route('/report/<filename>')
def download_report(filename):
    report_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(report_path):
        return send_file(report_path, as_attachment=True)
    abort(404)

if __name__ == '__main__':
    app.run(debug=True, port=5000)