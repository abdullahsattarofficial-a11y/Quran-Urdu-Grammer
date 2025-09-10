#!/usr/bin/env python3
"""
Optimized Quran Morphological Analysis HTML Table Generator
Handles large datasets efficiently with memory optimization and progress tracking
"""

import pandas as pd
import numpy as np
import os
from collections import defaultdict
import sys
import time

def load_csv_files():
    """Load both CSV files and return dataframes"""
    try:
        morphs_file = "AlQuran_morphs.csv"
        morphology_file = "quran_morphology.csv"
        
        if not os.path.exists(morphs_file):
            print(f"Error: {morphs_file} not found in current directory")
            return None, None
            
        if not os.path.exists(morphology_file):
            print(f"Error: {morphology_file} not found in current directory")
            return None, None
        
        print("📖 Loading CSV files...")
        
        # Load morphs data with progress
        print("   📊 Loading main morphological data...")
        morphs_df = pd.read_csv(morphs_file, encoding='utf-8')
        print(f"   ✓ Loaded {len(morphs_df):,} records from {morphs_file}")
        
        # Load morphology data
        print("   📊 Loading detailed morphology data...")
        morphology_df = pd.read_csv(morphology_file, encoding='utf-8')
        print(f"   ✓ Loaded {len(morphology_df):,} records from {morphology_file}")
        
        return morphs_df, morphology_df
        
    except Exception as e:
        print(f"❌ Error loading CSV files: {e}")
        return None, None

def safe_str(value):
    """Safely convert value to string, handling NaN and None values"""
    if pd.isna(value) or value is None:
        return ''
    return str(value).strip()

def extract_morphological_info(morphology_data):
    """Extract morphological information efficiently"""
    if not morphology_data:
        return {'gender': '', 'case': '', 'root': ''}
    
    info = {'gender': '', 'case': '', 'root': ''}
    
    # Quick extraction using string operations
    if 'M|' in morphology_data or '|M|' in morphology_data or morphology_data.endswith('|M'):
        info['gender'] = 'مذکر'
    elif 'F|' in morphology_data or '|F|' in morphology_data or morphology_data.endswith('|F'):
        info['gender'] = 'مؤنث'
    
    if 'NOM' in morphology_data:
        info['case'] = 'مرفوع'
    elif 'ACC' in morphology_data:
        info['case'] = 'منصوب'
    elif 'GEN' in morphology_data:
        info['case'] = 'مجرور'
    
    # Extract root
    if 'ROOT:' in morphology_data:
        try:
            root_part = morphology_data.split('ROOT:')[1].split('|')[0]
            info['root'] = root_part
        except:
            pass
    
    return info

def determine_word_type_fast(pos_tags):
    """Fast word type determination"""
    if not pos_tags:
        return 'مجهول', ''
    
    pos_lower = pos_tags.lower()
    
    if 'n' in pos_lower:
        return 'اسم', 'اسم'
    elif 'v' in pos_lower:
        return 'فعل', 'فعل'
    elif 'p' in pos_lower:
        return 'حرف', 'حرف'
    else:
        return 'متفرق', ''

def process_combined_data_optimized(morphs_df, morphology_df):
    """Optimized data processing with progress tracking"""
    print("🔄 Processing morphological data...")
    start_time = time.time()
    
    # Create morphology lookup dictionary for faster access
    print("   📊 Creating morphology lookup...")
    morphology_lookup = {}
    
    batch_size = 10000
    total_morph_rows = len(morphology_df)
    
    for i in range(0, total_morph_rows, batch_size):
        batch = morphology_df.iloc[i:i+batch_size]
        for _, row in batch.iterrows():
            sura = safe_str(row.get('Sura', ''))
            ayah = safe_str(row.get('Ayah', ''))
            word_no = safe_str(row.get('Word_No', ''))
            key = f"{sura}-{ayah}-{word_no}"
            
            if key not in morphology_lookup:
                morphology_lookup[key] = []
            
            morphology_lookup[key].append({
                'arabic_word': safe_str(row.get('Arabic_Word', '')),
                'morphology_data': safe_str(row.get('Morphology_Data', ''))
            })
        
        progress = ((i + batch_size) / total_morph_rows) * 100
        print(f"   📈 Morphology processing: {min(progress, 100):.1f}%")
    
    print(f"   ✓ Created lookup for {len(morphology_lookup):,} word groups")
    
    # Process main data
    print("   🔄 Processing main word data...")
    combined_data = []
    total_words = len(morphs_df)
    
    for i, row in morphs_df.iterrows():
        if i % 5000 == 0:
            progress = (i / total_words) * 100
            elapsed = time.time() - start_time
            print(f"   📈 Main processing: {progress:.1f}% ({i:,}/{total_words:,}) - {elapsed:.1f}s")
        
        sura = safe_str(row.get('Sura', ''))
        ayah = safe_str(row.get('Ayah', ''))
        word_no = safe_str(row.get('WordNo', ''))
        
        key = f"{sura}-{ayah}-{word_no}"
        morphology_details = morphology_lookup.get(key, [])
        
        # Main word data
        arabic_word = safe_str(row.get('CombinedArabic', ''))
        pos_tags = safe_str(row.get('POS_tags', ''))
        morphology_tags = safe_str(row.get('Morphology_tags', ''))
        urdu_translation = safe_str(row.get('Urdu_Translation', ''))
        
        # Extract morphological information efficiently
        morph_info = extract_morphological_info(morphology_tags)
        word_type, word_category = determine_word_type_fast(pos_tags)
        
        # Get subwords efficiently
        subwords = [detail['arabic_word'] for detail in morphology_details if detail['arabic_word']]
        
        combined_record = {
            'sura': sura,
            'ayah': ayah,
            'word_no': word_no,
            'arabic_word': arabic_word,
            'word_source': 'قرآن مجید' if arabic_word else '',
            'word_type': word_type,
            'word_category': word_category,
            'root_letters': morph_info['root'],
            'root_meanings': '',  # Empty as requested
            'urdu_words': urdu_translation,
            'grammatical_case': morph_info['case'],
            'case_reason': '',  # Empty as requested
            'gender': morph_info['gender']
        }
        
        combined_data.append(combined_record)
    
    # Sort efficiently
    print("   📊 Sorting data...")
    def sort_key(x):
        try:
            return (int(x['sura']), int(x['ayah']), int(x['word_no']))
        except:
            return (0, 0, 0)
    
    combined_data.sort(key=sort_key)
    
    elapsed = time.time() - start_time
    print(f"   ✅ Processing completed in {elapsed:.1f} seconds")
    print(f"   📊 Total words processed: {len(combined_data):,}")
    
    return combined_data

def generate_optimized_css():
    """Generate optimized CSS for large tables"""
    return """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Nastaliq+Urdu:wght@400;700&display=swap');
        
        * { box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', sans-serif;
            margin: 0;
            padding: 15px;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            line-height: 1.4;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 15px;
            border-bottom: 3px solid #2c3e50;
        }
        
        .header h1 {
            color: #2c3e50;
            font-size: 2.2em;
            margin: 0 0 10px 0;
            font-weight: 700;
        }
        
        .header h2 {
            color: #7f8c8d;
            font-size: 1.2em;
            margin: 0;
            font-weight: 400;
        }
        
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 25px;
            padding: 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 8px;
            color: white;
        }
        
        .stat-item {
            text-align: center;
            padding: 10px;
            background: rgba(255,255,255,0.1);
            border-radius: 5px;
        }
        
        .stat-number {
            font-size: 1.8em;
            font-weight: bold;
            display: block;
        }
        
        .stat-label {
            font-size: 0.85em;
            opacity: 0.9;
        }
        
        .table-container {
            overflow-x: auto;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            max-height: 80vh;
            overflow-y: auto;
        }
        
        #morphologyTable {
            width: 100%;
            border-collapse: collapse;
            font-size: 11px;
            background: white;
        }
        
        #morphologyTable th {
            background: linear-gradient(135deg, #2c3e50, #34495e);
            color: white;
            padding: 12px 6px;
            text-align: center;
            font-weight: bold;
            border: 1px solid #2c3e50;
            position: sticky;
            top: 0;
            z-index: 100;
            font-size: 12px;
        }
        
        #morphologyTable td {
            padding: 8px 5px;
            border: 1px solid #ddd;
            text-align: center;
            vertical-align: middle;
        }
        
        #morphologyTable tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        
        .col-arabic {
            font-family: 'Amiri', serif;
            font-size: 16px;
            font-weight: bold;
            color: #1a5490;
            direction: rtl;
            text-align: right;
            width: 120px;
        }
        
        .col-urdu {
            font-family: 'Noto Nastaliq Urdu', serif;
            font-size: 12px;
            color: #2c3e50;
            direction: rtl;
            text-align: right;
            width: 100px;
        }
        
        .col-type {
            font-family: 'Noto Nastaliq Urdu', serif;
            font-size: 11px;
            color: #8e44ad;
            direction: rtl;
            width: 70px;
        }
        
        .col-root {
            font-family: 'Amiri', serif;
            font-size: 14px;
            color: #c0392b;
            direction: rtl;
            font-weight: bold;
            width: 80px;
        }
        
        .col-case {
            font-family: 'Noto Nastaliq Urdu', serif;
            font-size: 11px;
            color: #e74c3c;
            direction: rtl;
            font-weight: bold;
            width: 70px;
        }
        
        .sura-row {
            background: linear-gradient(135deg, #27ae60, #2ecc71) !important;
            color: white !important;
            font-weight: bold;
        }
        
        .ayah-row {
            background: linear-gradient(135deg, #f39c12, #e67e22) !important;
            color: white !important;
            font-weight: bold;
        }
        
        .empty-cell {
            background-color: #ecf0f1;
            color: #bdc3c7;
            font-style: italic;
            font-size: 10px;
        }
        
        .progress-bar {
            position: fixed;
            top: 0;
            left: 0;
            width: 0%;
            height: 3px;
            background: linear-gradient(90deg, #3498db, #2980b9);
            z-index: 1000;
            transition: width 0.1s ease;
        }
        
        @media (max-width: 768px) {
            .container { padding: 10px; }
            .header h1 { font-size: 1.8em; }
            #morphologyTable { font-size: 9px; }
            #morphologyTable th, #morphologyTable td { padding: 6px 3px; }
            .col-arabic { font-size: 14px; }
        }
    </style>
    """

def generate_html_optimized(combined_data):
    """Generate HTML with memory-efficient approach"""
    print("🎨 Generating optimized HTML...")
    start_time = time.time()
    
    total_words = len(combined_data)
    total_suras = len(set(item['sura'] for item in combined_data if item['sura']))
    total_ayahs = len(set(f"{item['sura']}-{item['ayah']}" for item in combined_data if item['sura'] and item['ayah']))
    
    # Write HTML file in chunks to handle large data
    output_file = "quran_morphological_analysis.html"
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>القرآن الکریم - تفصیلی صرفی تجزیہ</title>
    {generate_optimized_css()}
</head>
<body>
    <div class="progress-bar" id="progressBar"></div>
    
    <div class="container">
        <div class="header">
            <h1>🕌 القرآن الکریم</h1>
            <h2>تفصیلی صرفی و نحوی تجزیہ</h2>
        </div>
        
        <div class="stats">
            <div class="stat-item">
                <span class="stat-number">{total_words:,}</span>
                <span class="stat-label">کل الفاظ</span>
            </div>
            <div class="stat-item">
                <span class="stat-number">{total_suras}</span>
                <span class="stat-label">سورتیں</span>
            </div>
            <div class="stat-item">
                <span class="stat-number">{total_ayahs:,}</span>
                <span class="stat-label">آیات</span>
            </div>
            <div class="stat-item">
                <span class="stat-number">✓</span>
                <span class="stat-label">مکمل</span>
            </div>
        </div>
        
        <div class="table-container">
            <table id="morphologyTable">
                <thead>
                    <tr>
                        <th>الفاظ<br/>Words</th>
                        <th>ماخذ<br/>Source</th>
                        <th>نوع<br/>Type</th>
                        <th>صنف<br/>Category</th>
                        <th>حروف اصلیہ<br/>Root</th>
                        <th>اردو معانی<br/>Meanings</th>
                        <th>متعلقہ الفاظ<br/>Related</th>
                        <th>اعراب<br/>Case</th>
                        <th>وجہ<br/>Reason</th>
                    </tr>
                </thead>
                <tbody>
""")
            
            current_sura = None
            current_ayah = None
            batch_size = 1000
            
            for i, item in enumerate(combined_data):
                # Progress tracking
                if i % batch_size == 0:
                    progress = (i / total_words) * 100
                    elapsed = time.time() - start_time
                    print(f"   📈 HTML generation: {progress:.1f}% ({i:,}/{total_words:,}) - {elapsed:.1f}s")
                
                # Add Sura header
                if current_sura != item['sura']:
                    current_sura = item['sura']
                    current_ayah = None
                    sura_name = get_sura_name(item['sura'])
                    f.write(f'<tr class="sura-row"><td colspan="9">سورۃ {sura_name} - Sura {item["sura"]}</td></tr>\n')
                
                # Add Ayah header
                if current_ayah != item['ayah']:
                    current_ayah = item['ayah']
                    f.write(f'<tr class="ayah-row"><td colspan="9">آیت {item["ayah"]} - Ayah {item["ayah"]}</td></tr>\n')
                
                # Main word row
                f.write(f'''<tr>
    <td class="col-arabic">{escape_html(item['arabic_word'])}</td>
    <td class="col-urdu">{escape_html(item['word_source'])}</td>
    <td class="col-type">{escape_html(item['word_type'])}</td>
    <td class="col-type">{escape_html(item['word_category'])}</td>
    <td class="col-root">{escape_html(item['root_letters'])}</td>
    <td class="empty-cell">ڈیٹا دستیاب نہیں</td>
    <td class="col-urdu">{escape_html(item['urdu_words'])}</td>
    <td class="col-case">{escape_html(item['grammatical_case'])}</td>
    <td class="empty-cell">تجزیہ درکار</td>
</tr>
''')
            
            # Write footer
            f.write("""                </tbody>
            </table>
        </div>
    </div>
    
    <script>
        window.addEventListener('scroll', function() {
            const scrolled = (window.scrollY / (document.documentElement.scrollHeight - window.innerHeight)) * 100;
            document.getElementById('progressBar').style.width = scrolled + '%';
        });
        
        document.addEventListener('DOMContentLoaded', function() {
            console.log('📖 Quran Analysis Loaded');
            console.log('✓ Total rows:', document.querySelectorAll('#morphologyTable tbody tr').length);
        });
    </script>
</body>
</html>
""")
        
        elapsed = time.time() - start_time
        file_size_mb = os.path.getsize(output_file) / (1024*1024)
        
        print(f"\n✅ HTML generation completed in {elapsed:.1f} seconds!")
        print(f"📄 File: {output_file}")
        print(f"📊 Final Statistics:")
        print(f"   • Words processed: {total_words:,}")
        print(f"   • Suras: {total_suras}")
        print(f"   • Ayahs: {total_ayahs:,}")
        print(f"   • File size: {file_size_mb:.2f} MB")
        print(f"\n🌐 Open '{output_file}' in your browser to view the analysis.")
        
        if file_size_mb > 50:
            print("⚠️  Large file - use modern browser for best performance")
        
        return True
        
    except Exception as e:
        print(f"❌ Error generating HTML: {e}")
        return False

def get_sura_name(sura_number):
    """Get Sura name efficiently"""
    sura_names = {
        '1': 'الفاتحة', '2': 'البقرة', '3': 'آل عمران', '4': 'النساء', '5': 'المائدة',
        '6': 'الأنعام', '7': 'الأعراف', '8': 'الأنفال', '9': 'التوبة', '10': 'يونس'
    }
    return sura_names.get(sura_number, f'سورۃ {sura_number}')

def escape_html(text):
    """Fast HTML escaping"""
    if not text:
        return ''
    return str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def main():
    """Optimized main function"""
    print("🕌 Quran Morphological Analysis Generator (Optimized)")
    print("=" * 60)
    print("📖 Processing large dataset efficiently")
    print("🎯 Memory-optimized for 77K+ words\n")
    
    # Load CSV files
    morphs_df, morphology_df = load_csv_files()
    
    if morphs_df is None or morphology_df is None:
        print("\n❌ Failed to load CSV files.")
        sys.exit(1)
    
    # Process data with optimization
    combined_data = process_combined_data_optimized(morphs_df, morphology_df)
    
    # Generate HTML efficiently
    success = generate_html_optimized(combined_data)
    
    if success:
        print("\n🎉 Generation completed successfully!")
        print("📝 Note: Empty columns show placeholder text as requested")
    else:
        print("\n❌ Generation failed")
        sys.exit(1)

if __name__ == "__main__":
    main()