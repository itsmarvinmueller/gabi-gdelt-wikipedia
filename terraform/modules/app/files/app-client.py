from flask import Flask, render_template_string, request, jsonify
import redis
import json
from datetime import datetime
import os
import pandas as pd
import numpy as np

app = Flask(__name__)

# CAMEO Event Codes Dictionary
CAMEO_EVENTS = {
    "01": "MAKE PUBLIC STATEMENT",
    "010": "Make statement",
    "011": "Decline comment",
    "012": "Make pessimistic comment",
    "013": "Make optimistic comment",
    "014": "Consider policy option",
    "015": "Acknowledge or claim responsibility",
    "016": "Deny responsibility",
    "017": "Engage in symbolic act",
    "018": "Make empathetic comment",
    "019": "Express accord",
    "02": "APPEAL",
    "020": "Make an appeal or request",
    "021": "Appeal for material cooperation",
    "0211": "Appeal for economic cooperation",
    "0212": "Appeal for military cooperation",
    "0213": "Appeal for judicial cooperation",
    "0214": "Appeal for intelligence",
    "022": "Appeal for diplomatic cooperation (such as policy support)",
    "023": "Appeal for aid",
    "0231": "Appeal for economic aid",
    "0232": "Appeal for military aid",
    "0233": "Appeal for humanitarian aid",
    "0234": "Appeal for military protection or peacekeeping",
    "024": "Appeal for political reform",
    "0241": "Appeal for change in leadership",
    "0242": "Appeal for policy change",
    "0243": "Appeal for rights",
    "0244": "Appeal for change in institutions, regime",
    "025": "Appeal to yield",
    "0251": "Appeal for easing of administrative sanctions",
    "0252": "Appeal for easing of political dissent",
    "0253": "Appeal for release of persons or property",
    "0254": "Appeal for easing of economic sanctions, boycott, or embargo",
    "0255": "Appeal for target to allow international involvement (non-mediation)",
    "0256": "Appeal for de-escalation of military engagement",
    "026": "Appeal to others to meet or negotiate",
    "027": "Appeal to others to settle dispute",
    "028": "Appeal to engage in or accept mediation",
    "03": "EXPRESS INTENT TO COOPERATE",
    "030": "Express intent to cooperate",
    "031": "Express intent to engage in material cooperation",
    "0311": "Express intent to cooperate economically",
    "0312": "Express intent to cooperate militarily",
    "0313": "Express intent to cooperate on judicial matters",
    "0314": "Express intent to cooperate on intelligence",
    "032": "Express intent to engage in diplomatic cooperation (such as policy support)",
    "033": "Express intent to provide material aid",
    "0331": "Express intent to provide economic aid",
    "0332": "Express intent to provide military aid",
    "0333": "Express intent to provide humanitarian aid",
    "0334": "Express intent to provide military protection or peacekeeping",
    "034": "Express intent to institute political reform",
    "0341": "Express intent to change leadership",
    "0342": "Express intent to change policy",
    "0343": "Express intent to provide rights",
    "0344": "Express intent to change institutions, regime",
    "035": "Express intent to yield",
    "0351": "Express intent to ease administrative sanctions",
    "0352": "Express intent to ease popular dissent",
    "0353": "Express intent to release persons or property",
    "0354": "Express intent to ease economic sanctions, boycott, or embargo",
    "0355": "Express intent to allow international involvement (non-mediation)",
    "0356": "Express intent to de-escalate military engagement",
    "036": "Express intent to meet or negotiate",
    "037": "Express intent to settle dispute",
    "038": "Express intent to accept mediation",
    "039": "Express intent to mediate",
    "04": "CONSULT",
    "040": "Consult",
    "041": "Discuss by telephone",
    "042": "Make a visit",
    "043": "Host a visit",
    "044": "Meet at a \"third\" location",
    "045": "Mediate",
    "046": "Engage in negotiation",
    "05": "ENGAGE IN DIPLOMATIC COOPERATION",
    "050": "Engage in diplomatic cooperation",
    "051": "Praise or endorse",
    "052": "Defend verbally",
    "053": "Rally support on behalf of",
    "054": "Grant diplomatic recognition",
    "055": "Apologize",
    "056": "Forgive",
    "057": "Sign formal agreement",
    "06": "ENGAGE IN MATERIAL COOPERATION",
    "060": "Engage in material cooperation",
    "061": "Cooperate economically",
    "062": "Cooperate militarily",
    "063": "Engage in judicial cooperation",
    "064": "Share intelligence or information",
    "07": "PROVIDE AID",
    "070": "Provide aid",
    "071": "Provide economic aid",
    "072": "Provide military aid",
    "073": "Provide humanitarian aid",
    "074": "Provide military protection or peacekeeping",
    "075": "Grant asylum",
    "08": "YIELD",
    "080": "Yield",
    "081": "Ease administrative sanctions",
    "0811": "Ease restrictions on political freedoms",
    "0812": "Ease ban on political parties or politicians",
    "0813": "Ease curfew",
    "0814": "Ease state of emergency or martial law",
    "082": "Ease political dissent",
    "083": "Accede to requests or demands for political reform",
    "0831": "Accede to demands for change in leadership",
    "0832": "Accede to demands for change in policy",
    "0833": "Accede to demands for rights",
    "0834": "Accede to demands for change in institutions, regime",
    "084": "Return, release",
    "0841": "Return, release person(s)",
    "0842": "Return, release property",
    "085": "Ease economic sanctions, boycott, embargo",
    "086": "Allow international involvement",
    "0861": "Receive deployment of peacekeepers",
    "0862": "Receive inspectors",
    "0863": "Allow humanitarian access",
    "087": "De-escalate military engagement",
    "0871": "Declare truce, ceasefire",
    "0872": "Ease military blockade",
    "0873": "Demobilize armed forces",
    "0874": "Retreat or surrender militarily",
    "09": "INVESTIGATE",
    "090": "Investigate",
    "091": "Investigate crime, corruption",
    "092": "Investigate human rights abuses",
    "093": "Investigate military action",
    "094": "Investigate war crimes",
    "10": "DEMAND",
    "100": "Demand",
    "101": "Demand material cooperation",
    "1011": "Demand economic cooperation",
    "1012": "Demand military cooperation",
    "1013": "Demand judicial cooperation",
    "1014": "Demand intelligence cooperation",
    "102": "Demand diplomatic cooperation (such as policy support)",
    "103": "Demand material aid",
    "1031": "Demand economic aid",
    "1032": "Demand military aid",
    "1033": "Demand humanitarian aid",
    "1034": "Demand military protection or peacekeeping",
    "104": "Demand political reform",
    "1041": "Demand change in leadership",
    "1042": "Demand policy change",
    "1043": "Demand rights",
    "1044": "Demand change in institutions, regime",
    "105": "Demand that target yields",
    "1051": "Demand easing of administrative sanctions",
    "1052": "Demand easing of political dissent",
    "1053": "Demand release of persons or property",
    "1054": "Demand easing of economic sanctions, boycott, or embargo",
    "1055": "Demand that target allows international involvement (non-mediation)",
    "1056": "Demand de-escalation of military engagement",
    "106": "Demand meeting, negotiation",
    "107": "Demand settling of dispute",
    "108": "Demand mediation",
    "11": "DISAPPROVE",
    "110": "Disapprove",
    "111": "Criticize or denounce",
    "112": "Accuse",
    "1121": "Accuse of crime, corruption",
    "1122": "Accuse of human rights abuses",
    "1123": "Accuse of aggression",
    "1124": "Accuse of war crimes",
    "1125": "Accuse of espionage, treason",
    "113": "Rally opposition against",
    "114": "Complain officially",
    "115": "Bring lawsuit against",
    "116": "Find guilty or liable (legally)",
    "12": "REJECT",
    "120": "Reject",
    "121": "Reject material cooperation",
    "1211": "Reject economic cooperation",
    "1212": "Reject military cooperation",
    "122": "Reject request or demand for material aid",
    "1221": "Reject request for economic aid",
    "1222": "Reject request for military aid",
    "1223": "Reject request for humanitarian aid",
    "1224": "Reject request for military protection or peacekeeping",
    "123": "Reject request or demand for political reform",
    "1231": "Reject request for change in leadership",
    "1232": "Reject request for policy change",
    "1233": "Reject request for rights",
    "1234": "Reject request for change in institutions, regime",
    "124": "Refuse to yield",
    "1241": "Refuse to ease administrative sanctions",
    "1242": "Refuse to ease popular dissent",
    "1243": "Refuse to release persons or property",
    "1244": "Refuse to ease economic sanctions, boycott, or embargo",
    "1245": "Refuse to allow international involvement (non mediation)",
    "1246": "Refuse to de-escalate military engagement",
    "125": "Reject proposal to meet, discuss, or negotiate",
    "126": "Reject mediation",
    "127": "Reject plan, agreement to settle dispute",
    "128": "Defy norms, law",
    "129": "Veto",
    "13": "THREATEN",
    "130": "Threaten",
    "131": "Threaten non-force",
    "1311": "Threaten to reduce or stop aid",
    "1312": "Threaten with sanctions, boycott, embargo",
    "1313": "Threaten to reduce or break relations",
    "132": "Threaten with administrative sanctions",
    "1321": "Threaten with restrictions on political freedoms",
    "1322": "Threaten to ban political parties or politicians",
    "1323": "Threaten to impose curfew",
    "1324": "Threaten to impose state of emergency or martial law",
    "133": "Threaten with political dissent, protest",
    "134": "Threaten to halt negotiations",
    "135": "Threaten to halt mediation",
    "136": "Threaten to halt international involvement (non-mediation)",
    "137": "Threaten with repression",
    "138": "Threaten with military force",
    "1381": "Threaten blockade",
    "1382": "Threaten occupation",
    "1383": "Threaten unconventional violence",
    "1384": "Threaten conventional attack",
    "1385": "Threaten attack with WMD",
    "139": "Give ultimatum",
    "14": "PROTEST",
    "140": "Engage in political dissent",
    "141": "Demonstrate or rally",
    "1411": "Demonstrate for leadership change",
    "1412": "Demonstrate for policy change",
    "1413": "Demonstrate for rights",
    "1414": "Demonstrate for change in institutions, regime",
    "142": "Conduct hunger strike",
    "1421": "Conduct hunger strike for leadership change",
    "1422": "Conduct hunger strike for policy change",
    "1423": "Conduct hunger strike for rights",
    "1424": "Conduct hunger strike for change in institutions, regime",
    "143": "Conduct strike or boycott",
    "1431": "Conduct strike or boycott for leadership change",
    "1432": "Conduct strike or boycott for policy change",
    "1433": "Conduct strike or boycott for rights",
    "1434": "Conduct strike or boycott for change in institutions, regime",
    "144": "Obstruct passage, block",
    "1441": "Obstruct passage to demand leadership change",
    "1442": "Obstruct passage to demand policy change",
    "1443": "Obstruct passage to demand rights",
    "1444": "Obstruct passage to demand change in institutions, regime",
    "145": "Protest violently, riot",
    "1451": "Engage in violent protest for leadership change",
    "1452": "Engage in violent protest for policy change",
    "1453": "Engage in violent protest for rights",
    "1454": "Engage in violent protest for change in institutions, regime",
    "15": "EXHIBIT FORCE POSTURE",
    "150": "Demonstrate military or police power",
    "151": "Increase police alert status",
    "152": "Increase military alert status",
    "153": "Mobilize or increase police power",
    "154": "Mobilize or increase armed forces",
    "155": "Mobilize or increase cyber-forces",
    "16": "REDUCE RELATIONS",
    "160": "Reduce relations",
    "161": "Reduce or break diplomatic relations",
    "162": "Reduce or stop material aid",
    "1621": "Reduce or stop economic assistance",
    "1622": "Reduce or stop military assistance",
    "1623": "Reduce or stop humanitarian assistance",
    "163": "Impose embargo, boycott, or sanctions",
    "164": "Halt negotiations",
    "165": "Halt mediation",
    "166": "Expel or withdraw",
    "1661": "Expel or withdraw peacekeepers",
    "1662": "Expel or withdraw inspectors, observers",
    "1663": "Expel or withdraw aid agencies",
    "17": "COERCE",
    "170": "Coerce",
    "171": "Seize or damage property",
    "1711": "Confiscate property",
    "1712": "Destroy property",
    "172": "Impose administrative sanctions",
    "1721": "Impose restrictions on political freedoms",
    "1722": "Ban political parties or politicians",
    "1723": "Impose curfew",
    "1724": "Impose state of emergency or martial law",
    "173": "Arrest, detain, or charge with legal action",
    "174": "Expel or deport individuals",
    "175": "Use tactics of violent repression",
    "176": "Attack cybernetically",
    "18": "ASSAULT",
    "180": "Use unconventional violence",
    "181": "Abduct, hijack, or take hostage",
    "182": "Physically assault",
    "1821": "Sexually assault",
    "1822": "Torture",
    "1823": "Kill by physical assault",
    "183": "Conduct suicide, car, or other non-military bombing",
    "1831": "Carry out suicide bombing",
    "1832": "Carry out vehicular bombing",
    "1833": "Carry out roadside bombing",
    "1834": "Carry out location bombing",
    "184": "Use as human shield",
    "185": "Attempt to assassinate",
    "186": "Assassinate",
    "19": "FIGHT",
    "190": "Use conventional military force",
    "191": "Impose blockade, restrict movement",
    "192": "Occupy territory",
    "193": "Fight with small arms and light weapons",
    "194": "Fight with artillery and tanks",
    "195": "Employ aerial weapons",
    "1951": "Employ precision-guided aerial munitions",
    "1952": "Employ remotely piloted aerial munitions",
    "196": "Violate ceasefire",
    "20": "USE UNCONVENTIONAL MASS VIOLENCE",
    "200": "Use unconventional mass violence",
    "201": "Engage in mass expulsion",
    "202": "Engage in mass killings",
    "203": "Engage in ethnic cleansing",
    "204": "Use weapons of mass destruction",
    "2041": "Use chemical, biological, or radiological weapons",
    "2042": "Detonate nuclear weapons",
}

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
    <title>Nealyzer</title>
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
        <h1 class="header-title">Nealyzer</h1>
        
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
        
        // CAMEO Event Codes for tooltips
        const cameoEvents = {{ cameo_events | safe }};
        
        let myChart = null;
        
        // Column descriptions for hover tooltips
        const columnDescriptions = {
            "Event ID": "Unique identifier for the GDELT event",
            "Text": "Text description of the event (derived from CAMEO event code)",
            "Base Code": "Base CAMEO event code indicating the type of event",
            "Goldstein": "Goldstein scale value (-10 to +10) indicating conflict/cooperation",
            "mention_count": "Total number of mentions in media sources",
            "avg_time_diff": "Average time difference between event and mention (in seconds)",
            "max_time_diff": "Maximum time difference between event and mention (in seconds)",
            "avg_sentence_id": "Average sentence position in the article where the event was mentioned",
            "min_sentence_id": "Earliest sentence position in the article where the event was mentioned",
            "max_sentence_id": "Latest sentence position in the article where the event was mentioned",
            "in_raw_text_count": "Number of mentions, where the event was directly found in the raw text, w/o rewriting the article",
            "avg_in_raw_text": "Proportion of mentions, where the event was directly found in the raw text w/o rewriting the article",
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
            "avg_bot": "Proportion of edits made by bots",
            "minor_count": "Number of minor edits",
            "avg_minor": "Proportion of minor edits",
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
             
             // 0b. Add tooltips to Event Base Code cells in by_base_code view
             if (currentView === 'by_base_code') {
                 const baseCodeCells = document.querySelectorAll('.content-container table tbody tr td:first-child');
                 baseCodeCells.forEach(cell => {
                     const eventCode = cell.innerText.trim();
                     if (cameoEvents[eventCode]) {
                         cell.title = cameoEvents[eventCode];
                         cell.style.cursor = 'help';
                     }
                 });
             }
             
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
    "in_raw_text_count", "avg_in_raw_text",
    "avg_confidence", "min_confidence", "max_confidence",
    "avg_doc_len", "min_doc_len", "max_doc_len",
    "avg_doc_tone", "min_doc_tone", "max_doc_tone",
    "matches_count",
    "avg_time_to_edit", "min_time_to_edit", "max_time_to_edit",
    "bot_count", "avg_bot", "minor_count", "avg_minor",
    "avg_length_diff", "min_length_diff", "max_length_diff",
    "avg_hit_score", "min_hit_score", "max_hit_score"
]

FILL_ZERO_COLS = [
    "bot_count", "avg_bot", "minor_count", "avg_minor",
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
                elif col.startswith('min_'):
                    agg_dict[col] = 'min'
                elif col.startswith('max'):
                    agg_dict[col] = 'max'
                elif col.startswith('avg'):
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
            initial_dbsize=current_dbsize,
            cameo_events=json.dumps(CAMEO_EVENTS) # Pass CAMEO events dictionary as JSON
        )

    except Exception as e:
        import traceback
        return f"Error: {str(e)} <br> <pre>{traceback.format_exc()}</pre>"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)





