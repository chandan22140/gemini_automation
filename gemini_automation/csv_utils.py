"""
CSV utility functions for reading questions and managing results.
"""

import os
import csv
import glob

# Paths
SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTIONS_DIR = os.path.join(SCRIPT_DIR, "questions")
RESULTS_DIR = os.path.join(SCRIPT_DIR, "gemini_results")


def read_questions_from_csv(filename):
    """Read questions from CSV file (all bands)."""
    questions = []
    
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return None
    
    try:
        with open(filename, 'r', encoding='utf-8-sig', newline='') as f:
            first_line = f.readline().strip()
            f.seek(0)
            
            # Detect delimiter
            candidates = [',', '\t', ';', '|']
            delimiter = max(candidates, key=lambda d: first_line.count(d))
            
            # Check if first line is header
            has_header = first_line.lower().startswith('category,')
            
            if has_header:
                reader = csv.DictReader(f, delimiter=delimiter)
                if reader.fieldnames:
                    reader.fieldnames = [fn.strip() for fn in reader.fieldnames]
                
                def get_cell(row, *keys):
                    for k in keys:
                        if k in row and row[k] is not None:
                            return row[k]
                        for rk in list(row.keys()):
                            if rk and rk.strip().lower() == k.strip().lower():
                                return row[rk]
                    return ''
                
                for row in reader:
                    if not any((v and str(v).strip()) for v in row.values()):
                        continue
                    
                    question_id = get_cell(row, 'Question_ID', 'question_id').strip()
                    question_text = get_cell(row, 'Question_Text', 'question_text').strip()
                    category = get_cell(row, 'Category', 'category').strip()
                    band = get_cell(row, 'Band', 'band').strip()
                    band_description = get_cell(row, 'Band_Description', 'band_description').strip()
                    
                    if question_id and question_text:
                        questions.append({
                            'question_id': question_id,
                            'category': category,
                            'band': band,
                            'band_description': band_description,
                            'question_text': question_text
                        })
            else:
                # No header - positional: Category, Band, Band_Desc, Question_ID, Question_Text
                reader = csv.reader(f, delimiter=delimiter)
                for row in reader:
                    if len(row) < 5 or not any(cell.strip() for cell in row):
                        continue
                    
                    category = row[0].strip()
                    band = row[1].strip()
                    band_description = row[2].strip()
                    question_id = row[3].strip()
                    question_text = row[4].strip()
                    
                    if question_id and question_text:
                        questions.append({
                            'question_id': question_id,
                            'category': category,
                            'band': band,
                            'band_description': band_description,
                            'question_text': question_text
                        })
        
        return questions
    
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return None


def get_all_csv_files():
    """Get all question CSV files."""
    pattern = os.path.join(QUESTIONS_DIR, "Prompt questions - *.csv")
    return sorted(glob.glob(pattern))


def get_subject_from_filename(filepath):
    """Extract subject name from CSV filename."""
    basename = os.path.basename(filepath)
    return basename.replace("Prompt questions - ", "").replace(".csv", "")


def init_csv_file(filepath, fieldnames):
    """Initialize CSV file with headers."""
    if not os.path.exists(filepath):
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()


def append_to_csv(filepath, row_dict, fieldnames):
    """Append a row to CSV file."""
    with open(filepath, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerow(row_dict)


def load_completed_questions(filepath):
    """Load already completed question IDs."""
    completed = set()
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    key = f"{row.get('subject', '')}_{row.get('question_id', '')}"
                    completed.add(key)
        except:
            pass
    return completed
