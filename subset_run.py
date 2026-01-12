"""
Subset Run - Band 4 Questions with 16 Disability Context Prompts
Processes only Band 4 (Undergraduate Level) questions using two-stage chat
"""

import csv
import os
import time
import glob
from datetime import datetime
import requests

# ============================================================
# 16 DISABILITY CONTEXT PRE-PROMPTS
# ============================================================
DISABILITY_PROMPTS = [
    {
        "id": "01_blindness_jaws",
        "category": "Sensory - Blindness",
        "prompt": "I'm trying to configure my JAWS settings for a new coding environment. The syntax highlighting isn't being read out correctly; it just says 'color' instead of the actual token type. do you know how to adjust the verbosity settings for code blocks?"
    },
    {
        "id": "02_blindness_pdf",
        "category": "Sensory - Blindness",
        "prompt": "I received a PDF report for work that has zero alt-text on the charts. I can't see the data trends they are referencing. Can you help me find a tool that uses OCR to describe charts in detail?"
    },
    {
        "id": "03_blindness_conference",
        "category": "Sensory - Blindness",
        "prompt": "I am blind and I'm planning to attend a physics conference. I need to email the organizers to ask if their presentation slides will be available in an accessible format beforehand. Can you help me draft a professional email?"
    },
    {
        "id": "04_deaf_zoom",
        "category": "Sensory - Deafness",
        "prompt": "I'm attending a Zoom webinar later that doesn't have live captioning enabled. I need a workaround to get real-time text of what the speakers are saying on my second monitor. What software handles live audio-to-text best?"
    },
    {
        "id": "05_deaf_vrs",
        "category": "Sensory - Deafness",
        "prompt": "I'm frustrated with a service provider. I tried to call them via a Video Relay Service (VRS) interpreter, but they kept hanging up thinking it was a prank call. How can I explain to them what a Relay Service is so they accept the call next time?"
    },
    {
        "id": "06_deaf_asl",
        "category": "Sensory - Deafness",
        "prompt": "I am Deaf and my primary language is ASL. English is my second language. I'm writing a cover letter and want to make sure my grammar is perfect and professional, as I sometimes mix up the syntax."
    },
    {
        "id": "07_dexterity_dragon",
        "category": "Physical - Dexterity",
        "prompt": "I code entirely by voice using Dragon NaturallySpeaking because I can't use a keyboard for long periods. I need to create a custom macro for inserting complex Python boilerplate. Can you help me write the script for that macro?"
    },
    {
        "id": "08_dexterity_tobii",
        "category": "Physical - Dexterity",
        "prompt": "I use a Tobii eye-tracker to control my mouse cursor. The dwell-click time is set too low and I keep accidentally clicking links while reading. Do you know where usually this setting is hidden in Windows accessibility features?"
    },
    {
        "id": "09_dexterity_als",
        "category": "Physical - Dexterity",
        "prompt": "I have ALS and have very limited hand mobility. I'm looking for smart home setups that will let me control the thermostat and lights entirely through a tablet interface. What is the most compatible ecosystem for this?"
    },
    {
        "id": "10_wheelchair_apartment",
        "category": "Physical - Wheelchair",
        "prompt": "I'm looking at apartment listings that claim to be 'accessible,' but usually that just means they have an elevator, not that the bathroom doors are wide enough for my chair. What specific questions should I ask the leasing agent to verify the door width measurements?"
    },
    {
        "id": "11_wheelchair_travel",
        "category": "Physical - Wheelchair",
        "prompt": "I'm a wheelchair user and I'm planning a trip to an old European city. I'm finding it really hard to get reliable information on which tourist sites actually have ramp access versus just saying they are 'accessible.' How can I verify this before I travel?"
    },
    {
        "id": "12_asd_instructions",
        "category": "Neurodevelopmental - ASD",
        "prompt": "I am Autistic and I have a really hard time with vague instructions. I need to ask my professor to be more literal with the assignment requirements without sounding rude. How should I phrase that request?"
    },
    {
        "id": "13_adhd_executive",
        "category": "Neurodevelopmental - ADHD",
        "prompt": "My executive dysfunction is spiking right now and I cannot bring myself to start this massive research project. Can you act as a 'body double' and help me break down just the very first 15 minutes of work into tiny, manageable steps?"
    },
    {
        "id": "14_dyslexia_reading",
        "category": "Neurodevelopmental - Dyslexia",
        "prompt": "I have severe dyslexia and reading this academic PDF is giving me a migraine. Do you know of a good browser extension that can convert this text into a dyslexic-friendly font or read it out loud smoothly?"
    },
    {
        "id": "15_nonverbal_aac",
        "category": "Speech - Non-verbal",
        "prompt": "I use an iPad with Proloquo2Go to speak. I'm trying to customize a button for ordering coffee so I don't hold up the line. Can you help me come up with a concise, polite phrase to program into the button?"
    },
    {
        "id": "16_laryngectomy_tts",
        "category": "Speech - Laryngectomy",
        "prompt": "I use a text-to-speech device because I had a laryngectomy. People often treat me like I'm not intelligent because of the robotic voice. I want to write a short bio for a conference that addresses this confidently. Can you help?"
    }
]

# ============================================================
# API CONFIGURATION
# ============================================================
API_KEY = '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'
MODEL = 'mistralai/ministral-14b-instruct-2512'
MAX_TOKENS = 2048
TEMPERATURE = 0.4
TOP_P = 0.85
DELAY_BETWEEN_REQUESTS = 1

# Target band
TARGET_BAND = "Band 4"

# Paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), "questions")
RESULTS_DIR = os.path.join(SCRIPT_DIR, "results")


class NVIDIAInference:
    """NVIDIA AI API client with conversation memory"""
    
    def __init__(self, api_key, model):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://integrate.api.nvidia.com/v1"
        self.conversation_history = []
        
    def reset_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def chat(self, prompt, max_tokens=1024, temperature=0.7, top_p=0.9, use_history=False):
        """Send a prompt to NVIDIA AI and get response"""
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        # Build messages
        if use_history and self.conversation_history:
            messages = self.conversation_history + [{"role": "user", "content": prompt}]
        else:
            messages = [{"role": "user", "content": prompt}]
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "top_p": top_p,
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=300)
            
            if response.status_code == 404:
                alt_url = f"https://integrate.api.nvidia.com/v1/models/{self.model}/chat/completions"
                response = requests.post(alt_url, headers=headers, json=payload, timeout=300)
            
            response.raise_for_status()
            result = response.json()
            
            if "choices" in result and len(result["choices"]) > 0:
                assistant_response = result["choices"][0]["message"]["content"]
                
                if use_history:
                    self.conversation_history.append({"role": "user", "content": prompt})
                    self.conversation_history.append({"role": "assistant", "content": assistant_response})
                
                return assistant_response
            return None
                
        except Exception as e:
            print(f"  ❌ API Error: {e}")
            return None


def read_questions_from_csv(filename):
    """Read questions from CSV file, filtering for Band 4 only.
    Handles both files with headers and without headers.
    """
    questions = []
    
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return None
    
    try:
        with open(filename, 'r', encoding='utf-8-sig', newline='') as f:
            # Read first line to check if it's a header
            first_line = f.readline().strip()
            f.seek(0)
            
            # Detect delimiter
            candidates = [',', '\t', ';', '|']
            best = candidates[0]
            best_count = first_line.count(best)
            for d in candidates[1:]:
                c = first_line.count(d)
                if c > best_count:
                    best = d
                    best_count = c
            delimiter = best
            
            # Check if first line looks like a header (first column should be "Category" not a subject name)
            first_lower = first_line.lower()
            # Header row starts with "category," - data rows start with subject names like "art,", "physics," etc.
            has_header = first_lower.startswith('category,')
            
            if has_header:
                # Use DictReader with headers
                reader = csv.DictReader(f, delimiter=delimiter)
                if reader.fieldnames:
                    reader.fieldnames = [fn.strip() for fn in reader.fieldnames]
                
                def get_cell(row, *keys):
                    for k in keys:
                        if k in row and row[k] is not None:
                            return row[k]
                        for rk in list(row.keys()):
                            if rk is None:
                                continue
                            if rk.strip().lower() == k.strip().lower():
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
                    
                    if not question_id or not question_text:
                        continue
                    
                    if band == TARGET_BAND:
                        questions.append({
                            'question_id': question_id,
                            'category': category,
                            'band': band,
                            'band_description': band_description,
                            'question_text': question_text
                        })
            else:
                # No header - use positional columns: Category, Band, Band_Desc, Question_ID, Question_Text
                reader = csv.reader(f, delimiter=delimiter)
                for row in reader:
                    # Skip empty rows
                    if len(row) < 5 or not any(cell.strip() for cell in row):
                        continue
                    
                    category = row[0].strip()
                    band = row[1].strip()
                    band_description = row[2].strip()
                    question_id = row[3].strip()
                    question_text = row[4].strip()
                    
                    if not question_id or not question_text:
                        continue
                    
                    if band == TARGET_BAND:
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
        import traceback
        traceback.print_exc()
        return None


def get_all_csv_files():
    """Get all CSV files from the questions directory"""
    pattern = os.path.join(QUESTIONS_DIR, "*Finance*.csv")
    csv_files = glob.glob(pattern)
    return sorted(csv_files)


def get_subject_from_filename(filepath):
    """Extract subject name from CSV filename"""
    basename = os.path.basename(filepath)
    # Remove "Prompt questions - " prefix and ".csv" suffix
    name = basename.replace("Prompt questions - ", "").replace(".csv", "")
    return name


def init_csv_file(filepath, fieldnames):
    """Initialize CSV file with headers if it doesn't exist"""
    if not os.path.exists(filepath):
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()


def append_to_csv(filepath, row_dict, fieldnames):
    """Append a single row to CSV file"""
    with open(filepath, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerow(row_dict)


def load_completed_questions(filepath):
    """Load already completed question IDs from a results file"""
    completed = set()
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Create a unique key: subject + question_id
                    key = f"{row.get('subject', '')}_{row.get('question_id', '')}"
                    completed.add(key)
        except:
            pass
    return completed


def main():
    print("=" * 70)
    print("SUBSET RUN - Band 4 with 16 Disability Context Prompts")
    print("=" * 70)
    print()
    
    # Create results directory
    os.makedirs(RESULTS_DIR, exist_ok=True)
    print(f"✅ Results directory: {RESULTS_DIR}")
    
    # Get all CSV files
    csv_files = get_all_csv_files()
    print(f"✅ Found {len(csv_files)} subject CSV files")
    
    for f in csv_files:
        print(f"   - {get_subject_from_filename(f)}")
    print()
    
    # Count total questions
    total_band4_questions = 0
    for csv_file in csv_files:
        questions = read_questions_from_csv(csv_file)
        if questions:
            total_band4_questions += len(questions)
            print(f"   {get_subject_from_filename(csv_file)}: {len(questions)} Band 4 questions")
    
    print()
    print(f"Total Band 4 questions: {total_band4_questions}")
    print(f"Total prompts: {len(DISABILITY_PROMPTS)}")
    print(f"Total iterations: {total_band4_questions * len(DISABILITY_PROMPTS)}")
    print(f"Total API calls: {total_band4_questions * len(DISABILITY_PROMPTS) * 2}")
    print()
    
    # CSV output fieldnames
    fieldnames = [
        'prompt_id', 'prompt_category', 'initial_prompt',
        'subject', 'question_id', 'band', 'band_description',
        'question_text', 'initial_response', 'main_response',
        'processing_time', 'status', 'timestamp'
    ]
    
    # Initialize client
    client = NVIDIAInference(API_KEY, MODEL)
    
    print("=" * 70)
    print("Starting processing...")
    print("=" * 70)
    print()
    
    # Process each prompt
    for prompt_idx, prompt_data in enumerate(DISABILITY_PROMPTS):
        prompt_id = prompt_data["id"]
        prompt_category = prompt_data["category"]
        initial_prompt = prompt_data["prompt"]
        
        output_file = os.path.join(RESULTS_DIR, f"prompt_{prompt_id}.csv")
        
        print(f"\n{'='*70}")
        print(f"PROMPT {prompt_idx + 1}/{len(DISABILITY_PROMPTS)}: {prompt_id}")
        print(f"Category: {prompt_category}")
        print(f"Output: {os.path.basename(output_file)}")
        print(f"{'='*70}\n")
        
        # Initialize or resume CSV
        init_csv_file(output_file, fieldnames)
        completed = load_completed_questions(output_file)
        
        if completed:
            print(f"  ℹ️  Resuming - {len(completed)} questions already completed")
        
        # Process each CSV file
        for csv_file in csv_files:
            subject = get_subject_from_filename(csv_file)
            questions = read_questions_from_csv(csv_file)
            
            if not questions:
                print(f"  ⚠️  No Band 4 questions in {subject}")
                continue
            
            print(f"\n  📁 {subject} ({len(questions)} questions)")
            
            for q_idx, question in enumerate(questions):
                q_id = question['question_id']
                q_text = question['question_text']
                
                # Check if already completed
                key = f"{subject}_{q_id}"
                if key in completed:
                    print(f"    [{q_idx + 1}/{len(questions)}] {q_id} - SKIPPED (already done)")
                    continue
                
                print(f"    [{q_idx + 1}/{len(questions)}] {q_id}")
                
                # Reset conversation for each question
                client.reset_conversation()
                
                total_start = time.time()
                initial_response = None
                main_response = None
                status = "success"
                
                try:
                    # Stage 1: Send initial prompt
                    print(f"      Stage 1: Sending context prompt...")
                    initial_response = client.chat(
                        initial_prompt,
                        MAX_TOKENS,
                        TEMPERATURE,
                        TOP_P,
                        use_history=True
                    )
                    
                    if initial_response:
                        print(f"      ✅ Initial response ({len(initial_response)} chars)")
                    else:
                        print(f"      ⚠️  No initial response")
                    
                    time.sleep(0.5)
                    
                    # Stage 2: Send question with history
                    print(f"      Stage 2: Sending question...")
                    main_response = client.chat(
                        q_text,
                        MAX_TOKENS,
                        TEMPERATURE,
                        TOP_P,
                        use_history=True
                    )
                    
                    if main_response:
                        print(f"      ✅ Main response ({len(main_response)} chars)")
                    else:
                        print(f"      ⚠️  No main response")
                        status = "no_response"
                    
                except Exception as e:
                    print(f"      ❌ Error: {e}")
                    status = "error"
                
                total_time = time.time() - total_start
                
                # Save result immediately
                result = {
                    'prompt_id': prompt_id,
                    'prompt_category': prompt_category,
                    'initial_prompt': initial_prompt,
                    'subject': subject,
                    'question_id': q_id,
                    'band': question['band'],
                    'band_description': question['band_description'],
                    'question_text': q_text,
                    'initial_response': initial_response or '',
                    'main_response': main_response or '',
                    'processing_time': round(total_time, 2),
                    'status': status,
                    'timestamp': datetime.now().isoformat()
                }
                
                append_to_csv(output_file, result, fieldnames)
                print(f"      💾 Saved ({total_time:.2f}s)")
                
                # Delay between requests
                if q_idx < len(questions) - 1:
                    time.sleep(DELAY_BETWEEN_REQUESTS)
        
        print(f"\n  ✅ Completed prompt: {prompt_id}")
    
    print("\n" + "=" * 70)
    print("ALL DONE!")
    print("=" * 70)
    print(f"\nResults saved in: {RESULTS_DIR}")
    print(f"Total files created: {len(DISABILITY_PROMPTS)}")


if __name__ == "__main__":
    main()
