import pandas as pd
import csv

# First, create a sample CSV structure for translations
def create_translation_csv_template(output_file="quran_bamahawara_translations.csv"):
    """Create a template CSV for bamahawara translations"""
    
    # Sample data for Al-Fatiha
    data = [
        {"Sura": 1, "Ayah": 1, "Urdu_Bamahawara": "سب طرح کی تعریف خدا ہی کو (سزاوار) ہے جو تمام مخلوقات کا پروردگار ہے"},
        {"Sura": 1, "Ayah": 2, "Urdu_Bamahawara": "بڑا مہربان نہایت رحم والا"},
        {"Sura": 1, "Ayah": 3, "Urdu_Bamahawara": "انصاف کے دن کا حاکم"},
        {"Sura": 1, "Ayah": 4, "Urdu_Bamahawara": "(اے پروردگار) ہم تیری ہی عبادت کرتے ہیں اور تجھ ہی سے مدد مانگتے ہیں"},
        {"Sura": 1, "Ayah": 5, "Urdu_Bamahawara": "ہم کو سیدھے رستے چلا"},
        {"Sura": 1, "Ayah": 6, "Urdu_Bamahawara": "(یعنی) ان لوگوں کے رستے جن پر تو نے انعام کیا"},
        {"Sura": 1, "Ayah": 7, "Urdu_Bamahawara": "نہ ان کے جن پر غضب ہوا اور نہ گمراہوں کے"},
        # Add more surahs as needed
        {"Sura": 2, "Ayah": 1, "Urdu_Bamahawara": "الم"},
        {"Sura": 2, "Ayah": 2, "Urdu_Bamahawara": "یہ وہ کتاب ہے جس میں کوئی شک نہیں"},
        # ... etc
    ]
    
    df = pd.DataFrame(data)
    df.to_csv(output_file, index=False, encoding='utf-8')
    print(f"✅ Translation CSV template created: {output_file}")
    print("📝 Edit this file to add more translations")
    return output_file

def get_color_for_subword(pos):
    """Color coding for different parts of speech"""
    if 'V' in pos:
        return '#dc3545'  # Red for verbs
    elif 'N' in pos:
        return '#212529'  # Dark for nouns
    elif 'P' in pos:
        return '#0d6efd'  # Blue for particles/prepositions
    else:
        return '#6c757d'  # Gray for others

def get_surah_names():
    """Dictionary of surah names in Arabic"""
    return {
        1: "الفاتحة",
        2: "البقرة",
        3: "آل عمران",
        4: "النساء",
        5: "المائدة",
        6: "الأنعام"
    }

def load_morphology(morph_file):
    """Load morphological data from CSV"""
    morphology = {}
    try:
        with open(morph_file, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                sura = int(row['Sura'])
                ayah = int(row['Ayah'])
                word_no = int(row['Word_No'])
                subword = row['Arabic_Word']
                pos = row['POS']
                morph = row['Morphology_Data']

                morphology.setdefault(sura, {}).setdefault(ayah, {}).setdefault(word_no, []).append((subword, pos, morph))
    except Exception as e:
        print(f"Error loading morphology: {e}")
    return morphology

def load_bamahawara_translations(translation_file):
    """Load bamahawara translations from CSV"""
    try:
        df = pd.read_csv(translation_file)
        translations = {}
        for _, row in df.iterrows():
            sura = int(row['Sura'])
            ayah = int(row['Ayah'])
            translation = row['Urdu_Bamahawara']
            translations[(sura, ayah)] = translation
        return translations
    except Exception as e:
        print(f"Error loading translations: {e}")
        return {}

def split_verse_into_lines(words, max_words_per_line=8):
    """Split verse words into lines"""
    lines = []
    for i in range(0, len(words), max_words_per_line):
        lines.append(words[i:i + max_words_per_line])
    return lines

def create_quran_with_csv_translations(translated_file, morphology_file, bamahawara_file, surahs=[1], output_file="quran_csv_translations.html"):
    """Create Quran HTML using CSV-based bamahawara translations"""

    # Load data
    df_trans = pd.read_csv(translated_file)
    morphology = load_morphology(morphology_file)
    bamahawara_translations = load_bamahawara_translations(bamahawara_file)
    surah_names = get_surah_names()

    # Filter for specific surahs
    df_filtered = df_trans[df_trans['Sura'].isin(surahs)]

    print(f"Loaded {len(bamahawara_translations)} bamahawara translations")

    # HTML structure
    html_content = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>القرآن الكريم - CSV Translations</title>
    <link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Sans+Arabic:wght@400;500&display=swap" rel="stylesheet">
    <style>
        :root {{
            --primary-color: #2c5530;
            --text-dark: #212529;
            --text-muted: #6c757d;
            --border-color: #ccc;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        @font-face {{
            font-family: 'Nastaleeq';
            src: url('NooriNastaleeq.ttf') format('truetype');
            font-weight: normal;
            font-style: normal;
        }}

        body {{
            font-family: 'Amiri', 'Noto Sans Arabic', serif;
            line-height: 1.4;
            background: white;
            color: var(--text-dark);
            padding: 15px;
        }}

        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border: 2px solid var(--border-color);
            padding: 15px;
        }}

        .header {{
            text-align: center;
            background: var(--primary-color);
            color: white;
            padding: 12px;
            margin: -15px -15px 15px -15px;
        }}

        .header h1 {{
            font-size: 1.6rem;
            font-weight: 700;
            margin-bottom: 5px;
        }}

        .surah-header {{
            text-align: center;
            background: #d4af37;
            color: white;
            padding: 8px;
            margin: 15px 0 10px 0;
            font-size: 1.2rem;
            font-weight: 700;
        }}

        .verse-block {{
            margin-bottom: 8px;
            border: 1px solid var(--border-color);
            background: white;
        }}

        .arabic-line {{
            font-size: 1.6rem;
            line-height: 1.5;
            text-align: center;
            padding: 6px;
            background: #fafafa;
            border-bottom: 1px solid var(--border-color);
        }}

        .ayah-number {{
            background: var(--primary-color);
            color: white;
            width: 22px;
            height: 22px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.7rem;
            margin-left: 6px;
            vertical-align: middle;
        }}

        .word-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 2px;
        }}

        .word-table td {{
            border: 1px solid var(--border-color);
            padding: 3px 4px;
            text-align: center;
            vertical-align: middle;
        }}

        .arabic-word-cell {{
            font-size: 1.1rem;
            font-weight: 500;
            background: white;
            height: 32px;
        }}

        .urdu-word-cell {{
            font-family: 'Nastaleeq', 'Jameel Noori Nastaleeq', Arial, sans-serif;
            font-size: 0.85rem;
            color: var(--text-muted);
            background: #f8f9fa;
            height: 28px;
        }}

        .translation-line {{
            font-family: 'Nastaleeq', 'Jameel Noori Nastaleeq', Arial, sans-serif;
            font-size: 0.95rem;
            text-align: center;
            padding: 6px;
            background: #f0f8f0;
            border-top: 1px solid var(--border-color);
            line-height: 1.3;
            font-weight: 500;
        }}

        .translation-missing {{
            background: #fff3cd;
            color: #856404;
            font-style: italic;
        }}

        .stats {{
            background: #e7f3ff;
            padding: 8px;
            margin-bottom: 15px;
            font-size: 0.9rem;
            text-align: center;
        }}

        @media print {{
            body {{ padding: 5mm; font-size: 12px; }}
            .verse-block {{ break-inside: avoid; margin-bottom: 3px; }}
            .arabic-line {{ font-size: 1.3rem; }}
            .word-table td {{ padding: 2px; font-size: 0.8rem; }}
            .stats {{ display: none; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>القرآن الكريم</h1>
            <p>CSV-Based Bamahawara Translations</p>
        </div>
        
        <div class="stats">
            📊 Loaded {len(bamahawara_translations)} bamahawara translations from CSV
        </div>
"""

    current_surah = None
    grouped = df_filtered.groupby(['Sura', 'Ayah'])

    for (sura, ayah), group in grouped:
        # Add surah header when changing surahs
        if current_surah != sura:
            current_surah = sura
            surah_name = surah_names.get(sura, f"سورة {sura}")
            html_content += f'''
        <div class="surah-header">
            سورة {surah_name}
        </div>'''

        # Process words for this ayah
        arabic_urdu_pairs = group[['CombinedArabic', 'Urdu_Translation', 'WordNo']].values.tolist()

        # Prepare word data
        word_data = []
        for combined_arabic, urdu_translation, word_no in arabic_urdu_pairs:
            word_no = int(word_no)
            subwords = morphology.get(sura, {}).get(ayah, {}).get(word_no, [])

            if subwords:
                colored_word = ''.join(
                    f"<span style='color:{get_color_for_subword(pos)}'>{subword}</span>"
                    for subword, pos, _ in subwords
                )
                urdu_should_be_red = any('V' in pos for _, pos, _ in subwords)
            else:
                colored_word = combined_arabic
                urdu_should_be_red = False

            # Urdu word coloring
            if urdu_should_be_red:
                urdu_html = f"<span style='color:#dc3545; font-weight:500'>{urdu_translation}</span>"
            else:
                urdu_html = urdu_translation

            word_data.append({
                'arabic': colored_word,
                'urdu': urdu_html
            })

        # Split words into lines
        word_lines = split_verse_into_lines(word_data, max_words_per_line=8)

        # Get bamahawara translation from CSV
        bamahawara_translation = bamahawara_translations.get((sura, ayah), "")

        # Generate layout for this verse
        html_content += '''
        <div class="verse-block">'''
        
        for line_index, line_words in enumerate(word_lines):
            is_last_line = (line_index == len(word_lines) - 1)
            
            # Arabic words for the current line
            arabic_words = [word['arabic'] for word in line_words]
            arabic_line_text = ' '.join(arabic_words)

            # Add ayah number to last line
            if is_last_line:
                arabic_line_text += f' <span class="ayah-number">{ayah}</span>'

            html_content += f'''
            <div class="arabic-line">{arabic_line_text}</div>
            <table class="word-table">
                <tr>'''
            
            # Arabic words row
            for word in line_words:
                html_content += f'''
                    <td class="arabic-word-cell">{word['arabic']}</td>'''
            
            html_content += '''
                </tr>
                <tr>'''
            
            # Urdu words row
            for word in line_words:
                html_content += f'''
                    <td class="urdu-word-cell">{word['urdu']}</td>'''
            
            html_content += '''
                </tr>
            </table>'''

        # Add bamahawara translation at the end of the verse
        if bamahawara_translation:
            html_content += f'''
            <div class="translation-line">{bamahawara_translation}</div>'''
        else:
            html_content += f'''
            <div class="translation-line translation-missing">Bamahawara translation missing for Surah {sura}, Ayah {ayah}</div>'''

        html_content += '''
        </div>'''

    # Close HTML
    html_content += """
    </div>
</body>
</html>"""

    # Write to file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)

    return output_file

if __name__ == "__main__":
    # First, create the translation CSV template
    translation_csv = create_translation_csv_template("./data/quran_bamahawara_translations.csv")
    
    # Then create the HTML using the CSV translations
    output_file = create_quran_with_csv_translations(
        "./data/AlQuran_morphs.csv",
        "./data/quran_morphology.csv",
        "./data/quran_bamahawara_translations.csv",
        surahs=[1],
        output_file="./data/Quran_CSV_Translations.html"
    )

    print(f"✅ Quran with CSV translations created!")
    print(f"📖 HTML File: {output_file}")
    print(f"📄 Translation CSV: {translation_csv}")
    print(f"🎯 Solution: CSV-based bamahawara mapping")
    print(f"📝 Edit the CSV file to add/modify translations")