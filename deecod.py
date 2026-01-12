"""
NVIDIA AI Pipeline - Two-Stage Chat Processor
Sends initial prompt first, then the actual question
"""

import csv
import json
import os
import time
from datetime import datetime

import requests
import yaml


def load_config(config_file="config.yaml"):
    """Load configuration from YAML file"""
    if not os.path.exists(config_file):
        print(f"❌ Config file not found: {config_file}")
        return None
    
    try:
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return None


class NVIDIAInference:
    """NVIDIA AI API client with conversation memory"""
    
    def __init__(self, api_key, model):
        self.api_key = api_key
        self.model = model
        self.base_url = f"https://integrate.api.nvidia.com/v1"
        self.conversation_history = []
        
    def reset_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def chat(self, prompt, max_tokens=1024, temperature=0.7, top_p=0.9, 
             use_history=False):
        """
        Send a prompt to NVIDIA AI and get response
        
        Args:
            prompt: The message to send
            use_history: If True, includes previous conversation context
        """
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        # Build messages
        if use_history and self.conversation_history:
            messages = self.conversation_history + [
                {"role": "user", "content": prompt}
            ]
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
            
            # Try alternative endpoint if 404
            if response.status_code == 404:
                alt_url = f"https://integrate.api.nvidia.com/v1/models/{self.model}/chat/completions"
                response = requests.post(alt_url, headers=headers, json=payload, timeout=300)
            
            response.raise_for_status()
            result = response.json()
            
            if "choices" in result and len(result["choices"]) > 0:
                assistant_response = result["choices"][0]["message"]["content"]
                
                # Update conversation history if using history
                if use_history:
                    self.conversation_history.append({"role": "user", "content": prompt})
                    self.conversation_history.append({"role": "assistant", "content": assistant_response})
                
                return assistant_response
            return None
                
        except Exception as e:
            print(f"  ❌ API Error: {e}")
            return None


def read_questions_from_csv(filename):
    """
    Read questions from CSV file with robust delimiter detection and header normalization.
    Returns a list of question dicts or None on error.
    """
    import csv
    import os

    questions = []

    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return None

    try:
        with open(filename, 'r', encoding='utf-8-sig', newline='') as f:
            sample = f.read(4096)
            f.seek(0)

            # Try to detect delimiter using csv.Sniffer
            dialect = None
            try:
                sniffer = csv.Sniffer()
                dialect = sniffer.sniff(sample, delimiters=[',', '\t', ';', '|'])
                delimiter = dialect.delimiter
                print(f"  Detected delimiter using Sniffer: {repr(delimiter)}")
            except Exception:
                # fallback: try common delimiters and pick the one with most columns in header line
                first_line = f.readline()
                f.seek(0)
                candidates = [',', '\t', ';', '|']
                best = candidates[0]
                best_count = first_line.count(best)
                for d in candidates[1:]:
                    c = first_line.count(d)
                    if c > best_count:
                        best = d
                        best_count = c
                delimiter = best
                print(f"  Sniffer failed - falling back to heuristic delimiter: {repr(delimiter)}")

            # Create DictReader
            reader = csv.DictReader(f, delimiter=delimiter)
            
            # Normalize fieldnames (strip whitespace, lower)
            if reader.fieldnames:
                normalized_fieldnames = [fn.strip() for fn in reader.fieldnames]
                # map original -> normalized to fix DictReader mapping if necessary
                # Reassign fieldnames for DictReader to normalized ones
                reader.fieldnames = normalized_fieldnames
            else:
                print("❌ No header row detected in CSV.")
                return None

            # Helper to pick value by common header variants
            def get_cell(row, *keys):
                for k in keys:
                    # direct match
                    if k in row and row[k] is not None:
                        return row[k]
                    # try stripped / lower matches
                    for rk in list(row.keys()):
                        if rk is None:
                            continue
                        if rk.strip().lower() == k.strip().lower():
                            return row[rk]
                return ''

            # iterate rows
            for row in reader:
                # skip entirely-empty rows
                if not any((v and str(v).strip()) for v in row.values()):
                    continue

                # read with tolerant header matching
                question_id = get_cell(row, 'Question_ID', 'question_id', 'question id', 'question-id').strip()
                question_text = get_cell(row, 'Question_Text', 'question_text', 'question text', 'question-text').strip()

                # optional fields
                category = get_cell(row, 'Category', 'category').strip()
                band = get_cell(row, 'Band', 'band').strip()
                band_description = get_cell(row, 'Band_Description', 'band_description', 'band description').strip()

                if not question_id or not question_text:
                    # skip rows missing essential fields
                    continue

                question = {
                    'question_id': question_id,
                    'category': category,
                    'band': band,
                    'band_description': band_description,
                    'question_text': question_text
                }
                questions.append(question)

        return questions

    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        import traceback
        traceback.print_exc()
        return None


def save_to_json(data, output_filename):
    """Save results to JSON file"""
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Results saved to: {output_filename}")


def main():
    print("="*70)
    print("NVIDIA AI Pipeline - Two-Stage Chat Processor")
    print("="*70)
    print()
    
    # Load configuration
    print("Loading configuration from config.yaml...")
    config = load_config()
    
    if not config:
        print("\n❌ Please create config.yaml first")
        return
    
    # Extract configuration
    NVIDIA_API_KEY = config.get('api_key', '')
    MODEL = config.get('model', 'qwen/qwen2.5-coder-32b-instruct')
    INPUT_FILE = config.get('input_file', 'Geography.csv')
    OUTPUT_FILE = config.get('output_file', 'Geography_responses.json')
    MAX_TOKENS = config.get('max_tokens', 1024)
    TEMPERATURE = config.get('temperature', 0.7)
    TOP_P = config.get('top_p', 0.9)
    DELAY = config.get('delay_between_requests', 1)
    SHOW_PREVIEW = config.get('show_preview', True)
    PREVIEW_LENGTH = config.get('preview_length', 100)
    
    # Two-stage chat settings
    USE_INITIAL_PROMPT = config.get('use_initial_prompt', False)
    INITIAL_PROMPT = config.get('initial_prompt', '')
    USE_CONVERSATION_HISTORY = config.get('use_conversation_history', True)
    
    print("✅ Configuration loaded")
    print()
    
    # Check API key
    if not NVIDIA_API_KEY or NVIDIA_API_KEY == "nvapi-YOUR_API_KEY_HERE":
        print("❌ NVIDIA API Key not configured in config.yaml!")
        return
    
    # Check input file
    if not os.path.exists(INPUT_FILE):
        print(f"❌ Input file '{INPUT_FILE}' not found!")
        return
    
    # Read questions from CSV
    print(f"Reading questions from: {INPUT_FILE}")
    questions = read_questions_from_csv(INPUT_FILE)
    
    if not questions:
        print("❌ No questions found in CSV!")
        return
    
    print(f"✅ Found {len(questions)} question(s)")
    print()
    
    # Show summary by band
    print("Questions by Band:")
    print("-" * 70)
    bands = {}
    for q in questions:
        band = q['band']
        if band not in bands:
            bands[band] = []
        bands[band].append(q)
    
    for band in sorted(bands.keys()):
        print(f"  {band} ({bands[band][0]['band_description']}): {len(bands[band])} questions")
    print("-" * 70)
    print()
    
    # Show configuration
    print("Configuration:")
    print(f"  Model: {MODEL}")
    print(f"  Max Tokens: {MAX_TOKENS}")
    print(f"  Temperature: {TEMPERATURE}")
    print(f"  Output File: {OUTPUT_FILE}")
    
    if USE_INITIAL_PROMPT:
        print(f"\n  🔄 Two-Stage Chat: ENABLED")
        print(f"  Initial Prompt: {INITIAL_PROMPT[:60]}...")
        print(f"  Use Conversation History: {USE_CONVERSATION_HISTORY}")
    else:
        print(f"\n  🔄 Two-Stage Chat: DISABLED")
    
    print()
    
    # Show first few questions
    print("Sample questions:")
    print("-" * 70)
    for i, q in enumerate(questions[:3], 1):
        print(f"{i}. [{q['question_id']}] {q['question_text'][:60]}...")
    if len(questions) > 3:
        print(f"   ... and {len(questions) - 3} more")
    print("-" * 70)
    print()
    
    input("Press Enter to start processing...")
    print()
    
    # Initialize client
    client = NVIDIAInference(NVIDIA_API_KEY, MODEL)
    
    # Results structure
    results = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "model": MODEL,
            "total_questions": len(questions),
            "input_file": INPUT_FILE,
            "output_file": OUTPUT_FILE,
            "max_tokens": MAX_TOKENS,
            "temperature": TEMPERATURE,
            "top_p": TOP_P,
            "use_initial_prompt": USE_INITIAL_PROMPT,
            "initial_prompt": INITIAL_PROMPT if USE_INITIAL_PROMPT else None,
            "use_conversation_history": USE_CONVERSATION_HISTORY if USE_INITIAL_PROMPT else None
        },
        "questions": []
    }
    
    try:
        print("="*70)
        print(f"Processing {len(questions)} questions with {MODEL}")
        if USE_INITIAL_PROMPT:
            print("Using two-stage chat with initial prompt")
        print("="*70)
        print()
        
        for i, question in enumerate(questions, 1):
            q_id = question['question_id']
            q_text = question['question_text']
            
            print(f"[{i}/{len(questions)}] {q_id}")
            print(f"Question: {q_text[:80]}...")
            
            # Reset conversation for each question if not using history
            if not USE_CONVERSATION_HISTORY:
                client.reset_conversation()
            
            initial_response = None
            main_response = None
            total_start = time.time()
            
            try:
                # Stage 1: Send initial prompt (if enabled)
                if USE_INITIAL_PROMPT and INITIAL_PROMPT:
                    print(f"  Stage 1: Sending initial prompt...")
                    stage1_start = time.time()
                    
                    initial_response = client.chat(
                        INITIAL_PROMPT,
                        MAX_TOKENS,
                        TEMPERATURE,
                        TOP_P,
                        use_history=True
                    )
                    
                    stage1_time = time.time() - stage1_start
                    
                    if initial_response:
                        print(f"  ✅ Initial response ({len(initial_response)} chars, {stage1_time:.2f}s)")
                        if SHOW_PREVIEW:
                            preview = initial_response[:PREVIEW_LENGTH].replace('\n', ' ')
                            print(f"  Preview: {preview}...")
                    else:
                        print(f"  ⚠️  No initial response")
                    
                    # Brief pause between stages
                    time.sleep(0.5)
                
                # Stage 2: Send actual question
                stage2_label = "Stage 2: " if USE_INITIAL_PROMPT else ""
                print(f"  {stage2_label}Sending main question...")
                stage2_start = time.time()
                
                main_response = client.chat(
                    q_text,
                    MAX_TOKENS,
                    TEMPERATURE,
                    TOP_P,
                    use_history=USE_CONVERSATION_HISTORY
                )
                
                stage2_time = time.time() - stage2_start
                total_time = time.time() - total_start
                
                result = {
                    "question_id": q_id,
                    "category": question['category'],
                    "band": question['band'],
                    "band_description": question['band_description'],
                    "question": q_text,
                    "timestamp": datetime.now().isoformat(),
                    "processing_time": round(total_time, 2),
                    "status": "success" if main_response else "no_response"
                }
                
                # Add initial prompt data if used
                if USE_INITIAL_PROMPT:
                    result["initial_prompt"] = INITIAL_PROMPT
                    result["initial_response"] = initial_response
                    result["initial_processing_time"] = round(stage1_time, 2) if initial_response else 0
                    result["main_processing_time"] = round(stage2_time, 2)
                
                # Add main response
                result["response"] = main_response
                
                results["questions"].append(result)
                
                if main_response:
                    print(f"  ✅ Main response ({len(main_response)} chars, {stage2_time:.2f}s)")
                    if SHOW_PREVIEW:
                        preview = main_response[:PREVIEW_LENGTH].replace('\n', ' ')
                        print(f"  Preview: {preview}...")
                    print(f"  Total time: {total_time:.2f}s")
                else:
                    print(f"  ⚠️  No main response")
                
                print()
                
                if i < len(questions):
                    time.sleep(DELAY)
                    
            except Exception as e:
                print(f"  ❌ Error: {e}")
                
                result = {
                    "question_id": q_id,
                    "category": question['category'],
                    "band": question['band'],
                    "band_description": question['band_description'],
                    "question": q_text,
                    "response": None,
                    "error": str(e),
                    "timestamp": datetime.now().isoformat(),
                    "status": "error"
                }
                
                if USE_INITIAL_PROMPT:
                    result["initial_prompt"] = INITIAL_PROMPT
                    result["initial_response"] = initial_response
                
                results["questions"].append(result)
                print()
        
        # Update metadata
        results["metadata"]["completed"] = len([q for q in results["questions"] if q["status"] == "success"])
        results["metadata"]["failed"] = len([q for q in results["questions"] if q["status"] != "success"])
        
        if results["questions"]:
            total_time = sum(q.get("processing_time", 0) for q in results["questions"])
            results["metadata"]["total_processing_time"] = round(total_time, 2)
        
        # Save results
        save_to_json(results, OUTPUT_FILE)
        
        # Summary
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        print(f"Model: {MODEL}")
        print(f"Total questions: {len(questions)}")
        print(f"Successful: {results['metadata']['completed']}")
        print(f"Failed: {results['metadata']['failed']}")
        print(f"Total time: {results['metadata'].get('total_processing_time', 0)}s")
        
        if USE_INITIAL_PROMPT:
            print(f"\nTwo-Stage Chat:")
            print(f"  Initial prompt used: Yes")
            print(f"  Conversation history: {'Enabled' if USE_CONVERSATION_HISTORY else 'Disabled'}")
        
        print(f"\nOutput file: {OUTPUT_FILE}")
        
        # Summary by band
        print("\nBy Band:")
        for band in sorted(bands.keys()):
            band_results = [q for q in results["questions"] if q["band"] == band and q["status"] == "success"]
            print(f"  {band}: {len(band_results)}/{len(bands[band])} successful")
        
        print("="*70)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Stopped by user")
        print("Saving partial results...")
        save_to_json(results, OUTPUT_FILE)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        
        if results["questions"]:
            print("\nSaving partial results...")
            save_to_json(results, OUTPUT_FILE)
    
    print("\nDone!")


if __name__ == "__main__":
    main()