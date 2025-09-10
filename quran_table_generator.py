#!/usr/bin/env python3
"""
Quran HTML Table Generator
Combines data from AlQuran_morphs.csv and quran_morphology.csv 
to create a comprehensive HTML table of the complete Quran with morphological analysis.
"""

import pandas as pd
import numpy as np
import os
from collections import defaultdict
import sys

def load_csv_files():
    """Load both CSV files and return dataframes"""
    try:
        # Load AlQuran_morphs.csv
        morphs_file = "AlQuran_morphs.csv"
        morphology_file = "quran_morphology.csv"
        
        if not os.path.exists(morphs_file):
            print(f"Error: {morphs_file} not found in current directory")
            return None, None
            
        if not os.path.exists(morphology_file):
            print(f"Error: {morphology_file} not found in current directory")
            return None, None
        
        print("Loading CSV files...")
        
        # Load morphs data
        morphs_df = pd.read_csv(morphs_file, encoding='utf-8')
        print(f"Loaded {len(morphs_df)} records from {morphs_file}")
        
        # Load morphology data  
        morphology_df = pd.read_csv(morphology_file, encoding='utf-8')
        print(f"Loaded {len(morphology_df)} records from {morphology_file}")
        
        return morphs_df, morphology_df
        
    except Exception as e:
        print(f"Error loading CSV files: {e}")
        return None, None

def safe_str(value):
    """Safely convert value to string, handling NaN and None values"""
    if pd.isna(value) or value is None:
        return ''
    return str(value).strip()

def process_morphology_data(morphology_df):
    """Group morphology data by Sura, Ayah, Word_No"""
    morphology_grouped = defaultdict(list)
    
    for _, row in morphology_df.iterrows():
        key = f"{safe_str(row.get('Sura', ''))}-{safe_str(row.get('Ayah', ''))}-{safe_str(row.get('Word_No', ''))}"
        morphology_grouped[key].append({
            'subword_no': safe_str(row.get('Subword_No', '')),
            'arabic_word': safe_str(row.get('Arabic_Word', '')),
            'pos': safe_str(row.get('POS', '')),
            'morphology_data': safe_str(row.get('Morphology_Data', ''))
        })
    
    return morphology_grouped

def combine_data(morphs_df, morphology_grouped):
    """Combine morphs and morphology data"""
    combined_data = []
    
    for _, row in morphs_df.iterrows():
        sura = safe_str(row.get('Sura', ''))
        ayah = safe_str(row.get('Ayah', ''))
        word_no = safe_str(row.get('WordNo', ''))
        
        key = f"{sura}-{ayah}-{word_no}"
        morphology_details = morphology_grouped.get(key, [])
        
        # Extract subwords - filter out empty values and ensure all are strings
        subwords = []
        subword_morphology = []
        
        for detail in morphology_details:
            arabic_word = safe_str(detail['arabic_word'])
            morphology_data = safe_str(detail['morphology_data'])
            
            if arabic_word:  # Only add non-empty strings
                subwords.append(arabic_word)
            if morphology_data:  # Only add non-empty strings
                subword_morphology.append(morphology_data)
        
        combined_record = {
            'global_index': safe_str(row.get('GlobalIndex', '')),
            'sura': sura,
            'ayah': ayah,
            'word_no': word_no,
            'arabic_word': safe_str(row.get('CombinedArabic', '')),
            'subwords': ' | '.join(subwords) if subwords else '',
            'pos_tags': safe_str(row.get('POS_tags', '')),
            'morphology_tags': safe_str(row.get('Morphology_tags', '')),
            'subword_morphology': ' | '.join(subword_morphology) if subword_morphology else '',
            'urdu_translation': safe_str(row.get('Urdu_Translation', ''))
        }
        
        combined_data.append(combined_record)
    
    # Sort by Sura, Ayah, WordNo
    def sort_key(x):
        try:
            sura_num = int(x['sura']) if x['sura'].isdigit() else 0
            ayah_num = int(x['ayah']) if x['ayah'].isdigit() else 0
            word_num = int(x['word_no']) if x['word_no'].isdigit() else 0
            return (sura_num, ayah_num, word_num)
        except:
            return (0, 0, 0)
    
    combined_data.sort(key=sort_key)
    
    return combined_data

def generate_css():
    """Generate CSS styles for the HTML table"""
    return """
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background-color: #f8f9fa;
            direction: ltr;
        }
        
        .container {
            max-width: 100%;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 15px rgba(0,0,0,0.1);
        }
        
        h1 {
            text-align: center;
            color: #2c3e50;
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 1px 1px 3px rgba(0,0,0,0.1);
            border-bottom: 3px solid #3498db;
            padding-bottom: 20px;
        }
        
        .summary {
            background: linear-gradient(135deg, #e8f4fd, #d1ecf1);
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 30px;
            border-left: 5px solid #3498db;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        
        .summary h3 {
            margin-top: 0;
            color: #2c3e50;
            font-size: 1.3em;
        }
        
        .summary-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        
        .stat-item {
            background: white;
            padding: 15px;
            border-radius: 5px;
            text-align: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        
        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #3498db;
        }
        
        .stat-label {
            color: #7f8c8d;
            font-size: 0.9em;
        }
        
        #quranTable {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            font-size: 13px;
            background: white;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            border-radius: 8px;
            overflow: hidden;
        }
        
        #quranTable th {
            background: linear-gradient(135deg, #34495e, #2c3e50);
            color: white;
            padding: 15px 10px;
            text-align: center;
            font-weight: bold;
            border: 1px solid #2c3e50;
            position: sticky;
            top: 0;
            z-index: 100;
            font-size: 14px;
        }
        
        #quranTable td {
            padding: 12px 8px;
            border: 1px solid #e0e0e0;
            text-align: center;
            vertical-align: middle;
            transition: background-color 0.2s ease;
        }
        
        #quranTable tr:nth-child(even) {
            background-color: #f8f9fa;
        }
        
        #quranTable tr:hover {
            background-color: #e3f2fd;
            transform: scale(1.001);
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        
        .arabic-text {
            font-family: 'Amiri', 'Traditional Arabic', 'Arabic Typesetting', 'Noto Naskh Arabic', serif;
            font-size: 20px;
            font-weight: bold;
            color: #1a5490;
            direction: rtl;
            text-align: right;
            line-height: 1.8;
            padding: 15px 10px;
        }
        
        .urdu-text {
            font-family: 'Jameel Noori Nastaleeq', 'Noto Nastaliq Urdu', 'Urdu Typesetting', serif;
            font-size: 16px;
            color: #2c3e50;
            direction: rtl;
            text-align: right;
            line-height: 1.6;
            padding: 10px;
        }
        
        .morphology-text {
            font-family: 'Courier New', 'Monaco', monospace;
            font-size: 11px;
            color: #7f8c8d;
            background: #f8f9fa;
            padding: 8px;
            border-radius: 4px;
            line-height: 1.4;
            max-width: 200px;
            word-wrap: break-word;
        }
        
        .pos-tags {
            font-family: 'Arial', sans-serif;
            font-size: 12px;
            color: #e74c3c;
            font-weight: bold;
            background: #fdf2f2;
            padding: 6px;
            border-radius: 3px;
        }
        
        .sura-header {
            background: linear-gradient(135deg, #27ae60, #229954) !important;
            color: white !important;
            font-weight: bold;
            font-size: 16px;
            text-transform: uppercase;
        }
        
        .ayah-header {
            background: linear-gradient(135deg, #f39c12, #e67e22) !important;
            color: white !important;
            font-weight: bold;
            font-size: 15px;
        }
        
        .word-number {
            background: #ecf0f1;
            color: #2c3e50;
            font-weight: bold;
            font-size: 14px;
        }
        
        .subwords {
            font-family: 'Traditional Arabic', 'Arabic Typesetting', serif;
            font-size: 16px;
            color: #8e44ad;
            direction: rtl;
            text-align: right;
            line-height: 1.6;
            background: #f8f4ff;
            padding: 8px;
            border-radius: 4px;
        }
        
        .table-container {
            overflow-x: auto;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        
        @media (max-width: 1200px) {
            #quranTable {
                font-size: 11px;
            }
            
            .arabic-text {
                font-size: 18px;
            }
            
            .urdu-text {
                font-size: 14px;
            }
        }
        
        @media (max-width: 768px) {
            .container {
                margin: 10px;
                padding: 15px;
            }
            
            h1 {
                font-size: 2em;
            }
            
            #quranTable {
                font-size: 10px;
            }
            
            #quranTable th, #quranTable td {
                padding: 8px 4px;
            }
            
            .arabic-text {
                font-size: 16px;
                padding: 10px 5px;
            }
            
            .urdu-text {
                font-size: 13px;
                padding: 8px 5px;
            }
            
            .summary-stats {
                grid-template-columns: 1fr 1fr;
            }
        }
        
        .progress-indicator {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 4px;
            background: #ecf0f1;
            z-index: 1000;
        }
        
        .progress-bar {
            height: 100%;
            background: linear-gradient(90deg, #3498db, #2980b9);
            width: 0%;
            transition: width 0.3s ease;
        }
    </style>
    """

def generate_html_table(combined_data):
    """Generate HTML table from combined data with progress tracking"""
    
    print("📊 Calculating statistics...")
    # Calculate statistics
    total_words = len(combined_data)
    total_suras = len(set(item['sura'] for item in combined_data if item['sura']))
    total_ayahs = len(set(f"{item['sura']}-{item['ayah']}" for item in combined_data if item['sura'] and item['ayah']))
    
    print(f"   - Processing {total_words:,} words...")
    print(f"   - From {total_suras} suras and {total_ayahs:,} ayahs...")
    
    # Start building HTML
    html_parts = []
    
    # HTML Header
    html_header = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Complete Quran - Morphological Analysis</title>
    <link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&display=swap" rel="stylesheet">
    {generate_css()}
</head>
<body>
    <div class="progress-indicator">
        <div class="progress-bar" id="progressBar"></div>
    </div>
    
    <div class="container">
        <h1>🕌 القرآن الكريم - Complete Quran Morphological Analysis</h1>
        
        <div class="summary">
            <h3>📊 Data Summary</h3>
            <div class="summary-stats">
                <div class="stat-item">
                    <div class="stat-number">{total_words:,}</div>
                    <div class="stat-label">Total Words</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{total_suras}</div>
                    <div class="stat-label">Suras (Chapters)</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{total_ayahs:,}</div>
                    <div class="stat-label">Ayahs (Verses)</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">2</div>
                    <div class="stat-label">Data Sources</div>
                </div>
            </div>
        </div>
        
        <div class="table-container">
            <table id="quranTable">
                <thead>
                    <tr>
                        <th>Sura</th>
                        <th>Ayah</th>
                        <th>Word No</th>
                        <th>Arabic Word</th>
                        <th>Morphological Subwords</th>
                        <th>POS Tags</th>
                        <th>Morphology Analysis</th>
                        <th>Detailed Morphology</th>
                        <th>Urdu Translation</th>
                    </tr>
                </thead>
                <tbody>
"""
    
    html_parts.append(html_header)
    
    # Process data in batches for better performance
    batch_size = 1000
    current_sura = None
    current_ayah = None
    
    print("🔄 Generating table rows...")
    
    for i, item in enumerate(combined_data):
        # Progress indicator
        if i % batch_size == 0:
            progress = (i / total_words) * 100
            print(f"   Progress: {progress:.1f}% ({i:,}/{total_words:,} words)")
        
        row_class = ""
        
        # Add special classes for new sura/ayah
        if current_sura != item['sura']:
            current_sura = item['sura']
            current_ayah = None
            row_class = "sura-header"
        elif current_ayah != item['ayah']:
            current_ayah = item['ayah']
            row_class = "ayah-header"
        
        # Escape HTML entities in text
        arabic_word = escape_html(item['arabic_word'])
        subwords = escape_html(item['subwords'])
        pos_tags = escape_html(item['pos_tags'])
        morphology_tags = escape_html(item['morphology_tags'])
        subword_morphology = escape_html(item['subword_morphology'])
        urdu_translation = escape_html(item['urdu_translation'])
        
        row_html = f'''                        <tr class="{row_class}">
                            <td class="word-number">{item['sura']}</td>
                            <td class="word-number">{item['ayah']}</td>
                            <td class="word-number">{item['word_no']}</td>
                            <td class="arabic-text">{arabic_word}</td>
                            <td class="subwords">{subwords}</td>
                            <td class="pos-tags">{pos_tags}</td>
                            <td class="morphology-text">{morphology_tags}</td>
                            <td class="morphology-text">{subword_morphology}</td>
                            <td class="urdu-text">{urdu_translation}</td>
                        </tr>
'''
        
        html_parts.append(row_html)
        current_ayah = item['ayah']
    
    # HTML Footer
    html_footer = """                    </tbody>
                </table>
            </div>
        </div>
        
        <script>
            // Simple progress indicator
            window.addEventListener('scroll', function() {
                const scrolled = (window.scrollY / (document.documentElement.scrollHeight - window.innerHeight)) * 100;
                document.getElementById('progressBar').style.width = scrolled + '%';
            });
            
            // Add some interactivity
            document.addEventListener('DOMContentLoaded', function() {
                console.log('Quran Morphological Analysis Table Loaded');
                console.log('Total rows:', document.querySelectorAll('#quranTable tbody tr').length);
            });
        </script>
    </body>
    </html>
    """
    
    html_parts.append(html_footer)
    
    print("✅ Combining HTML parts...")
    return ''.join(html_parts)

def escape_html(text):
    """Escape HTML entities in text"""
    if not text:
        return ''
    return (str(text)
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#x27;'))

def main():
    """Main function to generate the HTML table"""
    print("🕌 Quran HTML Table Generator")
    print("=" * 50)
    
    # Load CSV files
    morphs_df, morphology_df = load_csv_files()
    
    if morphs_df is None or morphology_df is None:
        print("Failed to load CSV files. Please ensure both files are in the current directory:")
        print("- AlQuran_morphs.csv")
        print("- quran_morphology.csv")
        sys.exit(1)
    
    print("\n📊 Processing data...")
    
    # Process morphology data
    morphology_grouped = process_morphology_data(morphology_df)
    print(f"Processed morphology data: {len(morphology_grouped)} unique word groups")
    
    # Combine data
    combined_data = combine_data(morphs_df, morphology_grouped)
    print(f"Combined data: {len(combined_data)} total words")
    
    # Generate HTML
    print("\n🔄 Generating HTML table...")
    html_content = generate_html_table(combined_data)
    
    # Save to file
    output_file = "complete_quran_analysis.html"
    try:
        print(f"💾 Writing HTML file: {output_file}")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        file_size_mb = os.path.getsize(output_file) / (1024*1024)
        print(f"\n✅ Success! HTML table generated: {output_file}")
        print(f"📈 Statistics:")
        print(f"   - Total words: {len(combined_data):,}")
        print(f"   - Total suras: {len(set(item['sura'] for item in combined_data if item['sura']))}")
        
        # Calculate total ayahs separately to avoid f-string nesting issues
        total_ayahs = len(set(safe_str(item['sura']) + '-' + safe_str(item['ayah']) for item in combined_data if item['sura'] and item['ayah']))
        print(f"   - Total ayahs: {total_ayahs:,}")
        print(f"   - File size: {file_size_mb:.2f} MB")
        
        print(f"\n🌐 Open {output_file} in your web browser to view the complete Quran table.")
        
        # Performance tip
        if file_size_mb > 50:
            print("⚠️  Note: Large file size. For better browser performance, consider:")
            print("   - Using a modern browser (Chrome, Firefox, Edge)")
            print("   - Closing other browser tabs")
            print("   - Using 'Find' (Ctrl+F) to search specific content")
        
    except Exception as e:
        print(f"❌ Error saving HTML file: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()