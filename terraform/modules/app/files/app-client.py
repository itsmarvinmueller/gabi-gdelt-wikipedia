from flask import Flask, render_template_string
import redis
import json
from datetime import datetime
import os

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
    <title>Redis Data Viewer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        h1 {
            color: #333;
        }
        .data-container {
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .data-item {
            border-bottom: 1px solid #eee;
            padding: 10px 0;
        }
        .key {
            font-weight: bold;
            color: #0066cc;
        }
        .value {
            margin-left: 20px;
            white-space: pre-wrap;
        }
        .stats {
            background-color: #e3f2fd;
            padding: 10px;
            margin-bottom: 20px;
            border-radius: 5px;
        }
    </style>
</head>
<body>
    <h1>Redis Data Viewer</h1>
    <div class="stats">
        <p><strong>Total Keys:</strong> {{ total_keys }}</p>
        <p><strong>Last Updated:</strong> {{ timestamp }}</p>
    </div>
    <div class="data-container">
        {% if data %}
            {% for item in data %}
            <div class="data-item">
                <div class="key">{{ item.key }}</div>
                <div class="value">{{ item.value }}</div>
            </div>
            {% endfor %}
        {% else %}
            <p>No data found in Redis.</p>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    try:
        # Alle Keys aus Redis holen
        keys = redis_client.keys('*')
        
        data = []
        for key in keys:
            # Typ des Keys ermitteln
            key_type = redis_client.type(key)
            
            # Wert basierend auf Typ holen
            if key_type == 'string':
                value = redis_client.get(key)
                # Versuche JSON zu parsen
                try:
                    value = json.dumps(json.loads(value), indent=2)
                except:
                    pass
            elif key_type == 'list':
                value = redis_client.lrange(key, 0, -1)
                value = json.dumps(value, indent=2)
            elif key_type == 'set':
                value = list(redis_client.smembers(key))
                value = json.dumps(value, indent=2)
            elif key_type == 'hash':
                value = redis_client.hgetall(key)
                value = json.dumps(value, indent=2)
            else:
                value = f"Type: {key_type}"
            
            data.append({
                'key': key,
                'value': value
            })
        
        return render_template_string(
            HTML_TEMPLATE,
            data=data,
            total_keys=len(keys),
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
    
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)