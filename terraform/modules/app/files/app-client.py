from flask import Flask, render_template_string, request, jsonify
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
# Limit for main view performance (default to None = All events)
MAX_EVENTS_LIMIT = os.getenv("MAX_EVENTS") # If set, use it, else None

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
    <title>GABI-GDELT-WIKIPEDIA</title>
    <!-- Use Bootstrap for quick layout matching the wireframe -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {
            background-color: #f8f9fa;
            padding: 20px;
        }
        .header-title {
            text-align: center;
            font-weight: bold;
            margin-bottom: 30px;
            text-transform: uppercase;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            height: 100%;
        }
        .stat-value {
            font-size: 2.5rem;
            font-weight: bold;
            color: #000;
        }
        .stat-label {
            color: #666;
            font-size: 0.9rem;
            text-transform: uppercase;
        }
        .content-container {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            margin-top: 30px;
            min-height: 400px;
        }
        .chart-container {
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            margin-bottom: 20px;
            display: none; /* Hidden by default */
        }
        .controls-row {
            margin-bottom: 20px;
        }
        /* Sticky Scrollbar Fix: Constrain height */
        .table-responsive {
            max-height: 70vh;
            overflow: auto;
            position: relative;
        }
        table {
            width: 100%;
            font-size: 0.9em;
            border-collapse: separate; /* Crucial for sticky headers/cols */
            border-spacing: 0;
        }
        th {
            cursor: pointer;
            position: sticky;
            top: 0;
            background-color: #f8f9fa !important; /* Force opaque background */
            z-index: 100; /* Ensure on top */
            box-shadow: 0 2px 2px -1px rgba(0, 0, 0, 0.4); /* Stronger shadow to visualize sticky */
            white-space: nowrap;
            vertical-align: middle;
            border-top: none !important; /* Fix bootstrap border issues on scroll */
        }
        th:hover {
            background-color: #e9ecef !important;
        }
        
        /* Sticky First Column */
        th:first-child, td:first-child {
            position: sticky !important;
            left: 0 !important;
            background-color: #fff;
            z-index: 50; /* Lower than header */
            border-right: 2px solid #dee2e6; /* Clearer separation */
            /* Add shadow to right of first column to show it's above */
            box-shadow: 2px 0 2px -1px rgba(0, 0, 0, 0.4); 
            /* Clip the background to prevent transparancy leak */
            background-clip: padding-box;
            min-width: 120px; /* Ensure it has width to stick */
        }
        /* Fix Z-index for top-left intersection */
        th:first-child {
            z-index: 105 !important; /* Highest */
            background-color: #f8f9fa !important;
            /* Combine shadows: bottom (header) + right (col) */
            box-shadow: 2px 2px 2px -1px rgba(0, 0, 0, 0.4);
        }
        
        /* Align all cells directly to top to avoid centering issues on tall rows */
        td {
            vertical-align: top !important;
        }
        
        /* Keep striping on sticky column if possible, otherwise white */
        .table-striped > tbody > tr:nth-of-type(odd) > td:first-child {
             background-color: #f2f2f2; /* Bootstrap default var(--bs-table-striped-bg) approx */
        }
        
        #update-banner {
            display: none; /* Controlled by JS */
            position: fixed !important;
            top: 20px !important;
            right: 20px !important;
            left: auto !important;
            transform: none !important;
            z-index: 9999 !important; /* Maximum visibility */
            width: auto;
            min-width: 300px;
            padding: 15px 30px;
            
            /* Force High Contrast Visibility */
            background-color: #ffc107 !important; /* Bright Yellow */
            color: #000000 !important; /* Black Text */
            border: 3px solid #000000 !important; /* Solid Thick Border */
            box-shadow: 0 10px 25px rgba(0,0,0,0.5) !important; /* Deep Shadow */
            
            border-radius: 50px; /* Pill shape */
            font-weight: bold;
            font-size: 1.2rem;
            text-align: center;
            cursor: pointer;
            opacity: 1 !important;
            visibility: visible !important;
        }
    </style>
</head>
<body>
    <div class="container-fluid">
        <h1 class="header-title">GABI-GDELT-WIKIPEDIA</h1>
        
        <!-- Updates Banner - Removed Bootstrap classes to prevent conflict -->
        <div id="update-banner">
            <strong>New data available!</strong> Click here to reload.
        </div>

        <!-- Statistics Row -->
        <div class="row g-4 mb-4">
            <div class="col-md-3">
                <div class="stat-card">
                    <div class="stat-value" id="stat-gdelt">{{ stats.gdelt_events_count }}</div>
                    <div class="stat-label"># gdelt events</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="stat-card">
                    <div class="stat-value" id="stat-avg-gold">{{ stats.avg_goldstein }}</div>
                    <div class="stat-label">avg Goldstein</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="stat-card">
                    <div class="stat-value" id="stat-wiki">{{ stats.wiki_changes_count }}</div>
                    <div class="stat-label"># matches</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="stat-card">
                    <div class="stat-value" id="stat-matches">{{ stats.matches_count }}</div>
                    <div class="stat-label"># events with matches</div>
                </div>
            </div>
        </div>

        <!-- Main Content Area -->
        <div class="content-container">
            <div class="controls-row justify-content-between d-flex align-items-center">
                <form method="get" action="/" class="d-flex align-items-center" style="max-width: 300px;">
                    <select name="view" class="form-select" onchange="this.form.submit()">
                        <option value="all_events" {% if current_view == 'all_events' %}selected{% endif %}>All events</option>
                        <option value="matches_only" {% if current_view == 'matches_only' %}selected{% endif %}>Only events that were matches with wikipedia</option>
                        <option value="by_lang" {% if current_view == 'by_lang' %}selected{% endif %}>Matches aggregated via lang</option>
                        <option value="by_base_code" {% if current_view == 'by_base_code' %}selected{% endif %}>Matches aggregated via base event code</option>
                    </select>
                </form>
                <div class="d-flex align-items-center gap-3">
                    <div id="pagination-container">
                        {% if pagination_html %}
                            {{ pagination_html | safe }}
                        {% endif %}
                    </div>
                    <button class="btn btn-outline-secondary btn-sm" onclick="window.location.href='/?force_refresh=1'">
                        &#x21bb; Force Refresh
                    </button>
                </div>
            </div>

            <div class="chart-container" id="chartContainer">
                <canvas id="statsChart"></canvas>
            </div>

            <div class="table-responsive" id="main-table-container">
                {% if table_html %}
                    {{ table_html | safe }}
                {% else %}
                    <p class="text-center text-muted">No data available.</p>
                {% endif %}
            </div>
        </div>
    </div>

    <!-- Drilldown Modal -->
    <div class="modal fade" id="drilldownModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title" id="drilldownModalLabel">Group Details</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="table-responsive">
                <table class="table table-sm table-striped" id="drilldownTable">
                    <thead>
                        <tr>
                            <th>Event ID</th>
                            <th>Base Code</th>
                            <th>Text</th>
                            <th>Goldstein</th>
                            <th>Matches</th>
                        </tr>
                    </thead>
                    <tbody>
                        <!-- JS will populate -->
                    </tbody>
                </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        const chartData = {{ chart_data | safe }};
        const currentView = "{{ current_view }}";
        // Stats for Polling comparison (use raw DB size for accuracy)
        let initialDbSize = {{ initial_dbsize }};
        
        let myChart = null;
        
        // Column descriptions for hover tooltips
        const columnDescriptions = {
            "Event ID": "Unique identifier for the GDELT event",
            "Text": "Text description of the event (derived from CAMEO event code)",
            "Base Code": "Base CAMEO event code indicating the type of event",
            "Goldstein": "Goldstein scale value (-10 to +10) indicating conflict/cooperation",
            "mention_count": "Total number of mentions in media sources",
            "avg_time_diff": "Average time difference between event and Wikipedia edit (in seconds)",
            "max_time_diff": "Maximum time difference between event and Wikipedia edit (in seconds)",
            "avg_sentence_id": "Average sentence position in the article where the event was mentioned",
            "min_sentence_id": "Earliest sentence position in the article where the event was mentioned",
            "max_sentence_id": "Latest sentence position in the article where the event was mentioned",
            "sum_in_raw_text": "Number of mentions, where the event was directly found in the raw text, w/o rewriting the article",
            "proportion_in_raw_text": "Proportion of mentions, where the event was directly found in the raw text w/o rewriting the article",
            "avg_confidence": "Average confidence score of the event detection",
            "min_confidence": "Minimum confidence score of the event detection",
            "max_confidence": "Maximum confidence score of the event detection",
            "avg_doc_len": "Average document length (in characters) mentioning the event",
            "min_doc_len": "Minimum document length (in characters) mentioning the event",
            "max_doc_len": "Maximum document length (in characters) mentioning the event",
            "avg_doc_tone": "Average tone of documents mentioning the event (-100 to +100)",
            "min_doc_tone": "Minimum tone of documents mentioning the event",
            "max_doc_tone": "Maximum tone of documents mentioning the event",
            "matches_count": "Number of Wikipedia edits matching",
            "avg_time_to_edit": "Average time from event to Wikipedia edit (in seconds)",
            "min_time_to_edit": "Minimum time from event to Wikipedia edit (in seconds)",
            "max_time_to_edit": "Maximum time from event to Wikipedia edit (in seconds)",
            "bot_count": "Number of edits made by bots",
            "bot_proportion": "Proportion of edits made by bots",
            "minor_count": "Number of minor edits",
            "minor_proportion": "Proportion of minor edits",
            "avg_length_diff": "Average change in article length (in characters)",
            "min_length_diff": "Minimum change in article length (in characters)",
            "max_length_diff": "Maximum change in article length (in characters)",
            "avg_hit_score": "Average relevance score of the match",
            "min_hit_score": "Minimum relevance score of the match",
            "max_hit_score": "Maximum relevance score of the match",
            "language": "Wikipedia language version",
            "EventBaseCode": "CAMEO event code indicating the type of event",
            "min_mention_count": "Minimum number of mentions in a single instance",
            "max_mention_count": "Maximum number of mentions in a single instance",
            "avg_mention_count": "Average number of mentions per instance"
        };

        function renderChart(metric) {
            const ctx = document.getElementById('statsChart').getContext('2d');
            document.getElementById('chartContainer').style.display = 'block';
            
            // Extract data depending on view
            
            let labels = [];
            let data = [];
            
            if (currentView === 'by_lang') {
                labels = chartData.map(item => item.language);
                data = chartData.map(item => item[metric]);
            } else if (currentView === 'by_base_code') {
                 labels = chartData.map(item => item.EventBaseCode);
                 data = chartData.map(item => item[metric]);
            } else {
                 console.log("Charting not supported for this view");
                 return;
            }

            if (myChart) {
                myChart.destroy();
            }

            myChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: metric,
                        data: data,
                        backgroundColor: 'rgba(54, 162, 235, 0.6)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            display: false
                        },
                        title: {
                            display: true,
                            text: metric + ' by ' + (currentView === 'by_lang' ? 'Language' : 'Base Code'),
                            font: { size: 16 }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: metric
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: currentView === 'by_lang' ? 'Language' : 'Base Code'
                            }
                        }
                    }
                }
            });
            
            document.getElementById('chartContainer').scrollIntoView({behavior: 'smooth'});
        }
        
        // Functions for AJAX Pagination
        function attachPaginationListeners() {
             const links = document.querySelectorAll('a.ajax-link');
             links.forEach(link => {
                 link.addEventListener('click', function(e) {
                     e.preventDefault();
                     const page = this.getAttribute('data-page');
                     loadPage(page);
                 });
             });
        }
        
        function loadPage(page) {
             const container = document.getElementById('main-table-container');
             // Show loading state
             container.style.opacity = '0.5';
             
             fetch(`/?view=${currentView}&page=${page}&ajax=1`)
                 .then(response => response.json())
                 .then(data => {
                      // Update HTML
                      if (data.table_html) {
                          container.innerHTML = data.table_html;
                      }
                      if (data.pagination_html !== undefined) {
                          const pagContainer = document.getElementById('pagination-container');
                          if(pagContainer) pagContainer.innerHTML = data.pagination_html;
                      }
                      
                      // Update Stats (Optional, if we want live stats update on pagination, but usually pagination just slices existing data)
                      // Ideally stats don't change just by paging, but if server re-fetched data they might.
                      // Let's rely on polling for stat updates to avoid jumping numbers during pagination.
                      
                      container.style.opacity = '1';
                      // Re-attach listeners to new buttons
                      attachPaginationListeners();
                      
                      // Re-add tooltips to new table headers after AJAX update
                      const allHeaders = document.querySelectorAll('table th');
                      allHeaders.forEach(th => {
                          const columnName = th.innerText.trim();
                          if (columnDescriptions[columnName]) {
                              th.title = columnDescriptions[columnName];
                          }
                      });
                      
                      // Scroll to top of table
                      container.scrollIntoView({behavior: 'smooth'});
                 })
                 .catch(err => {
                      console.error('Pagination error', err);
                      container.style.opacity = '1';
                      alert("Failed to load page. Please try refreshing.");
                 });
        }

        // Updates Polling
        function checkForUpdates() {
             // Add timestamp to prevent caching
             fetch('/api/status?_=' + new Date().getTime())
                 .then(res => res.json())
                 .then(data => {
                      // Check if count changed significantly
                      if (data.count && initialDbSize >= 0 && Math.abs(data.count - initialDbSize) > 5) {
                          const banner = document.getElementById('update-banner');
                          banner.style.display = 'block';
                          banner.innerHTML = `<strong>New data available!</strong> Click to reload.`;
                          banner.onclick = () => window.location.href = '/?force_refresh=1';
                      }
                 })
                 .catch(err => console.log("Update check failed", err));
        }

        document.addEventListener('DOMContentLoaded', () => {
             // 0. Add tooltips to table headers
             const allHeaders = document.querySelectorAll('table th');
             allHeaders.forEach(th => {
                 const columnName = th.innerText.trim();
                 if (columnDescriptions[columnName]) {
                     th.title = columnDescriptions[columnName];
                 }
             });
             
             // 1. Attach Pagination
             attachPaginationListeners();
             
             // 0. Start Polling (every 30s)
             setInterval(checkForUpdates, 30000);

             // Only enable interactions for aggregated views
             if (currentView === 'by_lang' || currentView === 'by_base_code') {
                 // 1. Header Click to Chart
                 const ths = document.querySelectorAll('.content-container th');
                 ths.forEach(th => {
                     th.style.cursor = 'pointer';
                     const columnName = th.innerText.trim();
                     // Combine "Click to visualize" with column description if available
                     if (columnDescriptions[columnName]) {
                         th.title = `Click to visualize | ${columnDescriptions[columnName]}`;
                     } else {
                         th.title = "Click to visualize";
                     }
                     th.addEventListener('click', () => {
                         const metric = th.innerText.trim();
                         if (chartData.length > 0 && (chartData[0].hasOwnProperty(metric))) {
                             renderChart(metric);
                         }
                     });
                 });

                 // 2. Row Click to Drilldown
                 const rows = document.querySelectorAll('.content-container table tbody tr');
                 const modalEl = document.getElementById('drilldownModal');
                 
                 if (modalEl) {
                    const modal = new bootstrap.Modal(modalEl);
                    
                    rows.forEach(row => {
                         row.style.cursor = 'pointer';
                         row.title = "Click to see details";
                         
                         row.addEventListener('click', (e) => {
                             // Get the group key from the first cell (index)
                             if (row.children.length === 0) return;
                             const groupKey = row.children[0].innerText.trim();
                             
                             document.getElementById('drilldownModalLabel').innerText = `Details for: ${groupKey}`;
                             const tbody = document.querySelector('#drilldownTable tbody');
                             tbody.innerHTML = '<tr><td colspan="5" class="text-center">Loading...</td></tr>';
                             modal.show();

                             // Fetch details via AJAX
                             fetch(`/api/details?view=${currentView}&key=${encodeURIComponent(groupKey)}`)
                                .then(response => response.json())
                                .then(data => {
                                     tbody.innerHTML = '';
                                     if (data.error) {
                                         tbody.innerHTML = `<tr><td colspan="5" class="text-center text-danger">Error: ${data.error}</td></tr>`;
                                         return;
                                     }
                                     if (data.length === 0) {
                                         tbody.innerHTML = '<tr><td colspan="5" class="text-center">No details found.</td></tr>';
                                         return;
                                     }

                                     const displayEvents = data.slice(0, 500);
                                     
                                     displayEvents.forEach(ev => {
                                         const tr = document.createElement('tr');
                                         // Basic escaping
                                         const rawText = ev.text || "";
                                         const cleanText = rawText.replace(/</g, "&lt;").replace(/>/g, "&gt;");
                                         const shortText = cleanText.length > 100 ? cleanText.substring(0, 100) + "..." : cleanText;
                                         
                                         tr.innerHTML = `
                                            <td>${ev.event_id}</td>
                                            <td>${ev.base_code}</td>
                                            <td title="${cleanText}">${shortText}</td>
                                            <td>${ev.goldstein}</td>
                                            <td>${ev.matches_count}</td>
                                         `;
                                         tbody.appendChild(tr);
                                     });
                                     
                                     if (data.length > 500) {
                                         const tr = document.createElement('tr');
                                         tr.innerHTML = `<td colspan="5" class="text-center text-muted">... and ${data.length - 500} more events ...</td>`;
                                         tbody.appendChild(tr);
                                     }
                                })
                                .catch(err => {
                                    console.error(err);
                                    tbody.innerHTML = '<tr><td colspan="5" class="text-center text-danger">Failed to load details.</td></tr>';
                                });
                         });
                    });
                 }
             }
        });
    </script>
</body>
</html>
"""

STATS_COLS = [
    "mention_count",
    "avg_time_diff", "max_time_diff",
    "avg_sentence_id", "min_sentence_id", "max_sentence_id",
    "sum_in_raw_text", "proportion_in_raw_text",
    "avg_confidence", "min_confidence", "max_confidence",
    "avg_doc_len", "min_doc_len", "max_doc_len",
    "avg_doc_tone", "min_doc_tone", "max_doc_tone",
    "matches_count",
    "avg_time_to_edit", "min_time_to_edit", "max_time_to_edit",
    "bot_count", "bot_proportion", "minor_count", "minor_proportion",
    "avg_length_diff", "min_length_diff", "max_length_diff",
    "avg_hit_score", "min_hit_score", "max_hit_score"
]

FILL_ZERO_COLS = [
    "bot_count", "bot_proportion", "minor_count", "minor_proportion",
    "avg_length_diff", "min_length_diff", "max_length_diff"
]


# Helper to process valid float or default
def get_float(val, default=0.0):
    try:
        return float(val)
    except:
        return default

# In-memory cache for performance
CACHE = {
    "timestamp": 0,
    "events": []
}
CACHE_TTL = 30 # seconds

def fetch_events_batch(limit=None, force_refresh=False):
    now = datetime.now().timestamp()
    # Simple TTL Cache
    if not force_refresh and CACHE["events"] and (now - CACHE["timestamp"] < CACHE_TTL):
        return CACHE["events"]

    events = []
    # Use SCAN instead of KEYS for performance
    try:
        if limit:
            limit = int(limit)

        keys_iter = redis_client.scan_iter(count=2000)
        
        batch_keys = []
        for key in keys_iter:
            batch_keys.append(key)
            
            # Process in chunks of 1000 to keep memory/network usage smooth
            if len(batch_keys) >= 1000:
                 _process_batch(batch_keys, events)
                 batch_keys = []

            # Hard stop if limit is reached
            if limit and len(events) >= limit:
                break
        
        # Process remaining
        if batch_keys and (not limit or len(events) < limit):
            _process_batch(batch_keys, events)

    except Exception as e:
        print(f"Redis fetch error: {e}")
    
    CACHE["events"] = events
    CACHE["timestamp"] = now
    return events

def _process_batch(keys, events_list):
    if not keys: return
    try:
        values = redis_client.mget(keys)
        for key, val_str in zip(keys, values):
            if not val_str: continue
            try:
                val = json.loads(val_str)
                
                # Filter out entries without a valid base code
                base_code = val.get("base_event_code", val.get("event_base_code", "UNKNOWN"))
                if not base_code or base_code == "UNKNOWN":
                    continue

                # Fill zeros
                for col in FILL_ZERO_COLS:
                    if col not in val or val[col] is None or val[col] == "":
                        val[col] = 0
                
                # Extract basic stats
                row_stats = {}
                for col in STATS_COLS:
                    row_stats[col] = val.get(col, 0)

                # Extract Meta
                event_obj = {
                    "event_id": key,
                    "text": val.get("text", ""),
                    "goldstein": get_float(val.get("goldstein_scale", val.get("golstein_scale", 0.0))),
                    "base_code": base_code,
                    "matches_count": val.get("matches_count", 0),
                    "lang_dict": val.get("lang_dict", {}),
                    "stats": row_stats,
                }
                events_list.append(event_obj)
            except Exception:
                continue
    except Exception as e:
        print(f"Batch processing error: {e}")



@app.route('/api/status')
def get_status():
    try:
        # Just use dbsize as a proxy for "something changed"
        count = redis_client.dbsize()
        return jsonify({"count": count})
    except:
        return jsonify({"count": 0})

@app.route('/api/details')
def get_details():
    view = request.args.get('view', 'all_events')
    key = request.args.get('key', '')
    
    events = fetch_events_batch(limit=MAX_EVENTS_LIMIT)
    
    filtered_events = []
    if view == 'by_lang':
        filtered_events = [ev for ev in events if ev["lang_dict"] and key in ev["lang_dict"]]
    elif view == 'by_base_code':
        filtered_events = [ev for ev in events if ev["base_code"] == key and ev["matches_count"] > 0]
    
    return jsonify(filtered_events)

@app.route('/')
def index():
    try:
        force_refresh = request.args.get('force_refresh', '0') == '1'
        
        # Get current DB size for consistent polling base
        try:
            current_dbsize = redis_client.dbsize()
        except:
            current_dbsize = 0

        # Use Cached/Batched fetch
        events = fetch_events_batch(limit=MAX_EVENTS_LIMIT, force_refresh=force_refresh)
        
        # 2. Calculate Top Level Stats
        stats = {
            "gdelt_events_count": len(events),
            "avg_goldstein": 0,
            "wiki_changes_count": 0,
            "matches_count": 0
        }
        
        total_goldstein = 0
        goldstein_count = 0
        
        for e in events:
            # Goldstein
            g = e["goldstein"]
            if g != 0.0:
                total_goldstein += g
                goldstein_count += 1
            
            m_count = e["matches_count"]
            if m_count > 0:
                stats["matches_count"] += 1
                stats["wiki_changes_count"] += m_count
        
        if goldstein_count > 0:
            stats["avg_goldstein"] = round(total_goldstein / goldstein_count, 2)
        else:
            stats["avg_goldstein"] = 0.0

        # 3. View Handling
        view = request.args.get('view', 'all_events')
        
        df_for_table = pd.DataFrame()
        chart_data = [] # List of dicts
        
        # Helper for aggregation
        def aggregate_df(df_in, group_col):
            if df_in.empty: return pd.DataFrame()
            
            # Weighted averages prep
            avg_cols = [c for c in STATS_COLS if c.startswith('avg_')]
            for col in avg_cols:
                df_in[col + '_weighted'] = df_in[col] * df_in['mention_count']

            agg_dict = {}
            for col in STATS_COLS:
                if col == 'mention_count':
                    agg_dict[col] = ['sum', 'min', 'max', 'mean']
                elif col.endswith('_count') or col.startswith('sum'):
                    agg_dict[col] = 'sum'
                elif col.startswith('min'):
                    agg_dict[col] = 'min'
                elif col.startswith('max'):
                    agg_dict[col] = 'max'
                elif col.startswith('avg') or col.startswith('proportion') or col.endswith('proportion'):
                    agg_dict[col + '_weighted'] = 'sum'
            
            df_grouped = df_in.groupby(group_col).agg(agg_dict)
            
            # Flatten columns
            flat_cols = []
            for col, agg in df_grouped.columns:
                if col == 'mention_count':
                    if agg == 'sum': flat_cols.append('mention_count')
                    elif agg == 'mean': flat_cols.append('avg_mention_count')
                    else: flat_cols.append(f"{agg}_{col}")
                else:
                    flat_cols.append(col)
            df_grouped.columns = flat_cols
            
            # Finalize weighted avgs
            for col in avg_cols:
                if col + '_weighted' in df_grouped.columns:
                    df_grouped[col] = df_grouped[col + '_weighted'] / df_grouped['mention_count'].replace(0, 1)
                    df_grouped.drop(columns=[col + '_weighted'], inplace=True)
            
            # Sort columns
            # Build final col list based on STATS_COLS order + extra mention cols
            final_ordered_cols = []
            for col in STATS_COLS:
                final_ordered_cols.append(col)
                if col == 'mention_count':
                    final_ordered_cols.extend(['min_mention_count', 'max_mention_count', 'avg_mention_count'])
            
            existing_cols = [c for c in final_ordered_cols if c in df_grouped.columns]
            return df_grouped[existing_cols].round(2)


        if view == 'all_events' or view == 'matches_only':
            table_rows = []
            
            # Pagination logic
            page = request.args.get('page', 1, type=int)
            per_page = 100
            
            # Filter events first
            filtered_events_for_table = []
            if view == 'matches_only':
                filtered_events_for_table = [e for e in events if e["matches_count"] > 0]
            else:
                filtered_events_for_table = events
                
            total_items = len(filtered_events_for_table)
            start_idx = (page - 1) * per_page
            end_idx = start_idx + per_page
            
            # Slice for current page
            page_items = filtered_events_for_table[start_idx:end_idx]
            
            for e in page_items:
                row = {
                    "Event ID": e["event_id"],
                    "Text": e["text"],
                    "Base Code": e["base_code"],
                    "Goldstein": e["goldstein"]
                }
                # Add all stats
                row.update(e["stats"])
                table_rows.append(row)
            
            df_for_table = pd.DataFrame(table_rows)
            # Remove set_index to keep single header
            # if not df_for_table.empty:
            #    df_for_table.set_index("Event ID", inplace=True)

            # No chart data for raw views usually, unless we want to chart simple stats? 
            # User requirement: "chart ... when grouping by lang ... same feature for base event code"
            # So raw views = no chart data usually.
        
        elif view == 'by_lang':
            # Flatten for languages
            pass # Logic below handles flattened rows
            flat_rows = []
            for e in events:
                langs = e["lang_dict"]
                if not langs: continue
                # Logic from old app: replicate row for each lang
                for lang in langs.keys():
                    r = e["stats"].copy()
                    r['language'] = lang
                    flat_rows.append(r)
            
            df_raw = pd.DataFrame(flat_rows)
            df_for_table = aggregate_df(df_raw, 'language')
            # Chart Data needs 'language' as a column, currently it's index
            if not df_for_table.empty:
                chart_data = df_for_table.reset_index().to_dict(orient='records')
            
            # No pagination for aggregated views needed usually as row count is small (langs)
            total_items = 0 
            page = 1
            per_page = 1000

        elif view == 'by_base_code':
             # Flatten for Base Code
            flat_rows = []
            for e in events:
                if e["matches_count"] > 0:
                    r = e["stats"].copy()
                    r['EventBaseCode'] = e["base_code"]
                    flat_rows.append(r)
            
            df_raw = pd.DataFrame(flat_rows)
            df_for_table = aggregate_df(df_raw, 'EventBaseCode')
            if not df_for_table.empty:
                chart_data = df_for_table.reset_index().to_dict(orient='records')
            
            # No pagination for aggregated views
            total_items = 0
            page = 1
            per_page = 1000


        if view == 'by_lang' or view == 'by_base_code':
            # ... flatten logic ...
            # Ensure we reset index earlier so we can just use index=False below
            if not df_for_table.empty:
                chart_data = df_for_table.reset_index().to_dict(orient='records')
                # If we want the grouping col to be in the table, it must be a column
                if df_for_table.index.name:
                    df_for_table.reset_index(inplace=True)
        
        # HTML Table generation
        pagination_html = ""
        if not df_for_table.empty:
            # Fix: Pandas often creates a second header row for the Index Name if we set the index.
            # Instead, we should reset the index (if needed) and treat everything as columns, 
            # then render with index=False to get a crisp single-row header.
            
            # If Event ID is the index, reset it so it becomes a column again
            if df_for_table.index.name == "Event ID":
                 df_for_table.reset_index(inplace=True)
            
            # If it's the other views where index might be language or EventBaseCode
            if df_for_table.index.name in ['language', 'EventBaseCode']:
                 df_for_table.reset_index(inplace=True)

            # Add classes for styling
            # index=False prevents the extra index columns/rows
            table_html = df_for_table.to_html(
                classes='table table-striped table-hover', 
                border=0, 
                index=False,
                float_format=lambda x: '%.2f' % x
            )
            
            # Add warning about sampling
            summary_html = ""
            if MAX_EVENTS_LIMIT:
                 summary_html += f'<div class="alert alert-info py-1">Analysis based on sample (max {MAX_EVENTS_LIMIT}). </div>'
            else:
                 summary_html += f'<div class="alert alert-info py-1">Analysis based on all {len(events)} events. </div>'
            
            if (view == 'all_events' or view == 'matches_only'):
                 # Ensure 'Event ID' was set as index previously for logic, but for simple display we just need rows.
                 pass
            
            if (view == 'all_events' or view == 'matches_only') and total_items > per_page:
                 total_pages = (total_items + per_page - 1) // per_page
                 
                 pagination_html = '<nav aria-label="Page navigation"><ul class="pagination pagination-sm mb-0">'
                 
                 # Prev
                 prev_class = "disabled" if page <= 1 else ""
                 prev_page = page - 1 if page > 1 else 1
                 # Use data attributes for JS
                 pagination_html += f'<li class="page-item {prev_class}"><a class="page-link ajax-link" href="#" data-page="{prev_page}">&laquo; Prev</a></li>'
                 
                 # Page Info
                 pagination_html += f'<li class="page-item disabled"><span class="page-link">Page {page} of {total_pages}</span></li>'

                 # Next
                 next_class = "disabled" if page >= total_pages else ""
                 next_page = page + 1 if page < total_pages else total_pages
                 pagination_html += f'<li class="page-item {next_class}"><a class="page-link ajax-link" href="#" data-page="{next_page}">Next &raquo;</a></li>'
                 
                 pagination_html += '</ul></nav>'
            
            table_html = summary_html + f'<div id="table-content">{table_html}</div>'

        else:
            table_html = None

        if request.args.get('ajax') == '1':
             return jsonify({
                 "table_html": table_html,
                 "pagination_html": pagination_html,
                 "stats": stats
             })

        return render_template_string(
            HTML_TEMPLATE, 
            stats=stats, 
            table_html=table_html,
            pagination_html=pagination_html,
            current_view=view,
            chart_data=json.dumps(chart_data), # Pass as JSON string
            initial_dbsize=current_dbsize
            # all_events_json is removed for performance
        )

    except Exception as e:
        import traceback
        return f"Error: {str(e)} <br> <pre>{traceback.format_exc()}</pre>"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)





