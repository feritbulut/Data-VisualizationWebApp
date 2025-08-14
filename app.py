from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import os
from werkzeug.utils import secure_filename
import numpy as np
import tempfile

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# make folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

plt.style.use('default')
sns.set_palette("husl")

# global vars
data = None
filename = None
chart_img = None

def ok_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ['xlsx', 'xls', 'csv']

def load_file(filepath):
    # read file
    if filepath.endswith('.csv'):
        return pd.read_csv(filepath)
    else:
        return pd.read_excel(filepath)

def make_chart_fig(data, chart_type):
    # make chart
    fig, ax = plt.subplots(figsize=(12, 8))

    nums = data.select_dtypes(include=[np.number]).columns.tolist()
    cats = data.select_dtypes(include=['object']).columns.tolist()

    if chart_type == 'bar' and len(nums) >= 1:
        if len(cats) >= 1:
            grouped = data.groupby(cats[0])[nums[0]].sum().head(10)
            ax.bar(grouped.index, grouped.values, color='skyblue')
            ax.set_title(f'{nums[0]} by {cats[0]}', fontsize=16, pad=20)
            ax.set_xlabel(cats[0], fontsize=12)
            ax.set_ylabel(nums[0], fontsize=12)
        else:
            vals = data[nums[0]].head(10)
            ax.bar(range(len(vals)), vals, color='skyblue')
            ax.set_title(f'{nums[0]} stuff', fontsize=16, pad=20)
            ax.set_xlabel('thing', fontsize=12)
            ax.set_ylabel(nums[0], fontsize=12)

    elif chart_type == 'line' and len(nums) >= 1:
        if len(nums) >= 2:
            x_data = data[nums[0]].head(50)
            y_data = data[nums[1]].head(50)
            ax.plot(x_data, y_data, marker='o', linewidth=2, markersize=4)
            ax.set_xlabel(nums[0], fontsize=12)
            ax.set_ylabel(nums[1], fontsize=12)
            ax.set_title(f'{nums[1]} vs {nums[0]}', fontsize=16, pad=20)
            ax.grid(True, alpha=0.3)
        else:
            vals = data[nums[0]].head(50)
            ax.plot(vals.index, vals.values, marker='o', linewidth=2, markersize=4)
            ax.set_title(f'{nums[0]} line', fontsize=16, pad=20)
            ax.set_xlabel('stuff', fontsize=12)
            ax.set_ylabel(nums[0], fontsize=12)
            ax.grid(True, alpha=0.3)

    elif chart_type == 'pie' and len(cats) >= 1:
        counts = data[cats[0]].value_counts().head(8)
        colors = plt.cm.Set3(np.linspace(0, 1, len(counts)))
        ax.pie(counts.values, labels=counts.index, autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title(f'{cats[0]} pie', fontsize=16, pad=20)

    elif chart_type == 'scatter' and len(nums) >= 2:
        x_data = data[nums[0]].dropna()
        y_data = data[nums[1]].dropna()
        min_len = min(len(x_data), len(y_data))
        ax.scatter(x_data.iloc[:min_len], y_data.iloc[:min_len], alpha=0.6, s=30)
        ax.set_xlabel(nums[0], fontsize=12)
        ax.set_ylabel(nums[1], fontsize=12)
        ax.set_title(f'{nums[1]} vs {nums[0]} dots', fontsize=16, pad=20)
        ax.grid(True, alpha=0.3)
 
    elif chart_type == 'histogram' and len(nums) >= 1:
        vals = data[nums[0]].dropna()
        ax.hist(vals, bins=20, color='lightgreen', alpha=0.7, edgecolor='black')
        ax.set_xlabel(nums[0], fontsize=12)
        ax.set_ylabel('count', fontsize=12)
        ax.set_title(f'{nums[0]} bars', fontsize=16, pad=20)
        ax.grid(True, alpha=0.3)

    else:
        # default stuff
        if len(nums) >= 1:
            vals = data[nums[0]].head(10)
            ax.bar(range(len(vals)), vals, color='skyblue')
            ax.set_title(f'{nums[0]} things', fontsize=16, pad=20)
            ax.set_xlabel('index', fontsize=12)
            ax.set_ylabel(nums[0], fontsize=12)
        else:
            ax.text(0.5, 0.5, 'no data', ha='center', va='center', transform=ax.transAxes, fontsize=14)
            ax.set_title('nothing here', fontsize=16, pad=20)

    if chart_type != 'pie':
        plt.xticks(rotation=45)
    plt.tight_layout()

    return fig

def make_chart(data, chart_type):
    # make chart and return image
    fig = make_chart_fig(data, chart_type)

    img = io.BytesIO()
    fig.savefig(img, format='png', dpi=150, bbox_inches='tight')
    img.seek(0)
    plot_url = base64.b64encode(img.getvalue()).decode()
    plt.close(fig)

    return plot_url

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    global data, filename

    file = request.files['file']

    if file and ok_file(file.filename):
        fn = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], fn)
        file.save(filepath)

        # load file
        data = load_file(filepath)
        filename = fn

        # get info
        nums = data.select_dtypes(include=[np.number]).columns.tolist()
        cats = data.select_dtypes(include=['object']).columns.tolist()

        return jsonify({
            'success': True,
            'filename': fn,
            'rows': len(data),
            'columns': len(data.columns),
            'numeric_columns': len(nums),
            'categorical_columns': len(cats)
        })
    else:
        return jsonify({'success': False})

@app.route('/generate_chart', methods=['POST'])
def generate_chart():
    global data, chart_img

    chart_type = request.json.get('chart_type', 'bar')

    plot_url = make_chart(data, chart_type)
    chart_img = make_chart_fig(data, chart_type)
    return jsonify({'plot_url': plot_url, 'chart_type': chart_type})

@app.route('/download/<format_type>')
def download_chart(format_type):
    global chart_img

    # make temp file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f'.{format_type}')

    if format_type == 'png':
        chart_img.savefig(temp_file.name, format='png', dpi=300, bbox_inches='tight',
                         facecolor='white', edgecolor='none')
        mimetype = 'image/png'
    elif format_type == 'pdf':
        chart_img.savefig(temp_file.name, format='pdf', bbox_inches='tight',
                         facecolor='white', edgecolor='none')
        mimetype = 'application/pdf'

    temp_file.close()

    chart_type = request.args.get('chart_type', 'chart')

    return send_file(
        temp_file.name,
        mimetype=mimetype,
        as_attachment=True,
        download_name=f'{chart_type}_chart.{format_type}'
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
