from flask import Flask, render_template_string
import redis
import json
from datetime import datetime
import os
import pandas as pd
import numpy as np

app = Flask(__name__)

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_DB = os.getenv("REDIS_DB")

# Redis connection
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True
)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Language Stats Viewer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        h1 {
            color: #333;
        }
        .stats-container {
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            overflow-x: auto;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            font-size: 0.9em;
        }
        th, td {
            text-align: left;
            padding: 12px;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #0066cc;
            color: white;
            position: sticky;
            top: 0;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        .metadata {
            background-color: #e3f2fd;
            padding: 10px;
            margin-bottom: 20px;
            border-radius: 5px;
        }
    </style>
</head>
<body>
    <h1>Language Statistics</h1>
    <div class="metadata">
        <p><strong>Total Events Processed:</strong> {{ total_events }}</p>
        <p><strong>Last Updated:</strong> {{ timestamp }}</p>
    </div>
    <div class="stats-container">
        {% if table_html %}
            {{ table_html | safe }}
        {% else %}
            <p>No data available or processed.</p>
        {% endif %}
    </div>
</body>
</html>
"""

STATS_COLS = [
    "mention_count",
    "avg_time_diff", "max_time_diff",
    "avg_sentence_id", "min_sentence_id", "max_sentence_id",
    "avg_in_raw_text", "min_in_raw_text", "max_in_raw_text",
    "avg_confidence", "min_confidence", "max_confidence",
    "avg_doc_len", "min_doc_len", "max_doc_len",
    "avg_doc_tone", "min_doc_tone", "max_doc_tone",
    "matches_count",
    "avg_time_to_edit", "min_time_to_edit", "max_time_to_edit",
    "bot_count", "minor_count",
    "avg_length_diff", "min_length_diff", "max_length_diff",
    "avg_hit_score", "min_hit_score", "max_hit_score"
]

FILL_ZERO_COLS = [
    "bot_count", "minor_count",
    "avg_length_diff", "min_length_diff", "max_length_diff"
]


@app.route('/')
def index():
    try:
        keys = redis_client.keys('*')
        
        raw_data = []
        for key in keys:
            try:
                val_str = redis_client.get(key)
                if not val_str:
                    continue
                    
                val = json.loads(val_str)
                
                if "lang_dict" not in val or not val["lang_dict"]:
                    continue
                
                for col in FILL_ZERO_COLS:
                    if col not in val or val[col] is None or val[col] == "":
                         val[col] = 0
                
                lang_dict = val["lang_dict"]
                
                row_base = {}
                for col in STATS_COLS:
                    row_base[col] = val.get(col, 0)
                
                for lang in lang_dict.keys():
                    new_row = row_base.copy()
                    new_row['language'] = lang
                    raw_data.append(new_row)
                    
            except Exception as e:
                print(f"Error processing key {key}: {e}")
                continue

        if not raw_data:
            return render_template_string(
                HTML_TEMPLATE,
                table_html="<p>No valid data found.</p>",
                total_events=0,
                timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )

        df = pd.DataFrame(raw_data)
        
        # Prepare for weighted averages
        avg_cols = [c for c in STATS_COLS if c.startswith('avg_')]
        for col in avg_cols:
            df[col + '_weighted'] = df[col] * df['mention_count']

        # Define aggregation dictionary
        agg_dict = {}
        for col in STATS_COLS:
            if col.endswith('_count'):
                agg_dict[col] = 'sum'
            elif col.startswith('min'):
                agg_dict[col] = 'min'
            elif col.startswith('max'):
                agg_dict[col] = 'max'
            elif col.startswith('avg'):
                agg_dict[col + '_weighted'] = 'sum'
        
        # Aggregate
        df_grouped = df.groupby('language').agg(agg_dict)
        
        # Calculate final weighted averages and restore column names
        for col in avg_cols:
            if col + '_weighted' in df_grouped.columns:
                # Avoid division by zero
                df_grouped[col] = df_grouped[col + '_weighted'] / df_grouped['mention_count'].replace(0, 1)
                df_grouped.drop(columns=[col + '_weighted'], inplace=True) # Cleanup helper col

        # Determine output columns (filter out intermediate ones if any remain and ensure order)
        # Note: agg_dict keys were STATS_COLS + weighted cols, but we drop weighted cols.
        # We need to ensure we have all STATS_COLS in correct order.
        df_grouped = df_grouped[STATS_COLS]
        df_grouped = df_grouped.round(2)
        
        table_html = df_grouped.to_html(classes='data-table', border=0)

        return render_template_string(
            HTML_TEMPLATE,
            table_html=table_html,
            total_events=len(keys),
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
            
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)