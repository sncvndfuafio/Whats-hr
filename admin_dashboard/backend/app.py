import os
import sys
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from datetime import datetime

# Add project root to path to import sheet_manager
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from database.sheet_manager import SheetManager

app = Flask(__name__)
CORS(app)  # Allow React frontend to call APIs

# Google Sheets spreadsheet ID (same as bot)
SPREADSHEET_ID = "1urfMsi0STMnFsc9IVpIvg2BkzbFgbJrsZ0CzbrC7axo"
sheet_manager = SheetManager(SPREADSHEET_ID)

def get_dataframe():
    """Fetch all rows from Google Sheets and return as pandas DataFrame."""
    worksheet = sheet_manager.worksheet
    all_data = worksheet.get_all_records()
    df = pd.DataFrame(all_data)
    # Ensure required columns exist
    if 'Registration Date' not in df.columns:
        df['Registration Date'] = ''
    return df

def save_dataframe(df):
    """Replace entire sheet with DataFrame (for updates)."""
    worksheet = sheet_manager.worksheet
    # Clear existing content (except headers)
    worksheet.clear()
    if df.empty:
        # Keep headers only
        headers = ['Name', 'Field', 'Joining Date', 'Salary', 'Commission', 'Supervisor', 'Registration Date']
        worksheet.append_row(headers)
    else:
        # Convert DataFrame to list of lists and update
        headers = df.columns.tolist()
        worksheet.update([headers] + df.values.tolist())

# ---------- API Endpoints ----------
@app.route('/candidates', methods=['GET'])
def get_candidates():
    try:
        df = get_dataframe()
        # Replace NaN with empty string
        df = df.fillna('')
        return jsonify(df.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    try:
        df = get_dataframe()
        total = len(df)
        today = datetime.now().strftime('%Y-%m-%d')
        today_count = len(df[df['Registration Date'] == today]) if 'Registration Date' in df.columns else 0
        # This month (by month of Registration Date)
        current_month = datetime.now().month
        month_count = 0
        if 'Registration Date' in df.columns:
            for date_str in df['Registration Date']:
                try:
                    if datetime.strptime(date_str, '%Y-%m-%d').month == current_month:
                        month_count += 1
                except:
                    pass
        return jsonify({
            'total': total,
            'today': today_count,
            'this_month': month_count
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/filter', methods=['GET'])
def filter_candidates():
    try:
        df = get_dataframe()
        supervisor = request.args.get('supervisor')
        field = request.args.get('field')
        date = request.args.get('date')
        if supervisor:
            df = df[df['Supervisor'].str.contains(supervisor, case=False, na=False)]
        if field:
            df = df[df['Field'].str.contains(field, case=False, na=False)]
        if date:
            df = df[df['Registration Date'] == date]
        df = df.fillna('')
        return jsonify(df.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/update/<int:row_id>', methods=['PUT'])
def update_candidate(row_id):
    try:
        data = request.json
        df = get_dataframe()
        if row_id < 0 or row_id >= len(df):
            return jsonify({'error': 'Row not found'}), 404
        # Update the row (row_id is zero-based index)
        for key, value in data.items():
            if key in df.columns:
                df.at[row_id, key] = value
        save_dataframe(df)
        return jsonify({'message': 'Updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/delete/<int:row_id>', methods=['DELETE'])
def delete_candidate(row_id):
    try:
        df = get_dataframe()
        if row_id < 0 or row_id >= len(df):
            return jsonify({'error': 'Row not found'}), 404
        df = df.drop(row_id).reset_index(drop=True)
        save_dataframe(df)
        return jsonify({'message': 'Deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)