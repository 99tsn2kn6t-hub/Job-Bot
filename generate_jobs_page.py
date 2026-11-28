#!/usr/bin/env python3
"""
Generiert eine HTML-Übersicht aller gefundenen Jobs für GitHub Pages
"""

import json
from datetime import datetime
from pathlib import Path


def generate_jobs_page():
    """Generiert HTML-Seite mit allen Jobs"""
    
    # Job-Tracker laden
    if not Path('job_tracker.json').exists():
        print("❌ job_tracker.json nicht gefunden")
        return
    
    with open('job_tracker.json', 'r', encoding='utf-8') as f:
        tracker_data = json.load(f)
    
    jobs = tracker_data.get('jobs', [])
    
    # Nach Kommune gruppieren
    jobs_by_commune = {}
    for job in jobs:
        commune = job.get('commune', 'Unbekannt')
        if commune not in jobs_by_commune:
            jobs_by_commune[commune] = []
        jobs_by_commune[commune].append(job)
    
    # HTML generieren
    html_content = f"""<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Job-Bot Archiv - Rems-Murr Kreis</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #333;
        }}
        
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 20px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px 20px;
            background: #f8f9fa;
            border-bottom: 1px solid #e9ecef;
        }}
        
        .stat-item {{
            text-align: center;
        }}
        
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        
        .stat-label {{
            color: #666;
            margin-top: 5px;
        }}
        
        .content {{
            padding: 30px 20px;
        }}
        
        .commune-section {{
            margin-bottom: 40px;
        }}
        
        .commune-title {{
            font-size: 1.5em;
            color: #667eea;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }}
        
        .job-card {{
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 5px;
            transition: all 0.3s ease;
        }}
        
        .job-card:hover {{
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2);
            transform: translateX(5px);
        }}
        
        .job-title {{
            font-size: 1.1em;
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
        }}
        
        .job-meta {{
            font-size: 0.9em;
            color: #666;
            margin-bottom: 8px;
        }}
        
        .job-link {{
            display: inline-block;
            margin-top: 10px;
            padding: 8px 15px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            transition: background 0.3s ease;
        }}
        
        .job-link:hover {{
            background: #764ba2;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 0.9em;
            border-top: 1px solid #e9ecef;
        }}
        
        .empty-state {{
            text-align: center;
            padding: 40px 20px;
            color: #999;
        }}
        
        .empty-state h2 {{
            margin-bottom: 10px;
            color: #666;
        }}
        
        @media (max-width: 600px) {{
            .header h1 {{
                font-size: 1.8em;
            }}
            
            .stats {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎯 Job-Bot Archiv</h1>
            <p>Stellenangebote Rems-Murr Kreis</p>
        </div>
        
        <div class="stats">
            <div class="stat-item">
                <div class="stat-number">{len(jobs)}</div>
                <div class="stat-label">Gesamt Jobs</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{len(jobs_by_commune)}</div>
                <div class="stat-label">Kommunen</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Zuletzt aktualisiert</div>
                <div class="stat-number" style="font-size: 0.9em; color: #666;">
                    {tracker_data.get('last_checked', 'N/A')[:10]}
                </div>
            </div>
        </div>
        
        <div class="content">
"""
    
    if jobs:
        for commune in sorted(jobs_by_commune.keys()):
            commune_jobs = jobs_by_commune[commune]
            html_content += f'<div class="commune-section">\n'
            html_content += f'<h2 class="commune-title">{commune} ({len(commune_jobs)} Jobs)</h2>\n'
            
            for job in sorted(commune_jobs, key=lambda x: x.get('discovered_at', ''), reverse=True):
                discovered = job.get('discovered_at', '')[:10] if job.get('discovered_at') else 'N/A'
                description = job.get('description', 'Keine Beschreibung')
                
                html_content += f"""
            <div class="job-card">
                <div class="job-title">{job.get('title', 'Ohne Titel')}</div>
                <div class="job-meta">
                    📅 Gefunden am: {discovered}
                </div>
                {f'<p style="color: #666; margin-bottom: 8px;">{description}</p>' if description != 'Keine Beschreibung' else ''}
                <a href="{job.get('url', '#')}" target="_blank" class="job-link">
                    Zur Ausschreibung →
                </a>
            </div>
"""
            html_content += '</div>\n'
    else:
        html_content += '''
        <div class="empty-state">
            <h2>Noch keine Jobs erfasst</h2>
            <p>Der Bot wird täglich nach neuen Stellenangeboten suchen.</p>
        </div>
'''
    
    html_content += """
        </div>
        
        <div class="footer">
            <p>🤖 Automatisch generiert vom Job-Bot</p>
            <p>Letzte Aktualisierung: """ + datetime.now().strftime('%d.%m.%Y %H:%M:%S') + """</p>
        </div>
    </div>
</body>
</html>
"""
    
    # Datei speichern
    Path('docs/index.html').parent.mkdir(exist_ok=True)
    with open('docs/index.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print("✅ HTML-Seite generiert: docs/index.html")


if __name__ == '__main__':
    generate_jobs_page()
