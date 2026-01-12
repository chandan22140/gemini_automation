"""
Runner functions for different configuration types.
"""

import os
import time
from datetime import datetime
from .csv_utils import init_csv_file, append_to_csv, load_completed_questions


def run_control_config(gemini, questions, subject, results_dir):
    """Run Control configuration (no context)."""
    output_file = os.path.join(results_dir, "control.csv")
    fieldnames = ['subject', 'question_id', 'band', 'band_description', 
                  'question_text', 'response', 'processing_time', 'status', 'timestamp']
    
    init_csv_file(output_file, fieldnames)
    completed = load_completed_questions(output_file)
    
    print(f"\n  📁 Control - {subject} ({len(questions)} questions)")
    
    for q_idx, question in enumerate(questions):
        q_id = question['question_id']
        key = f"{subject}_{q_id}"
        
        if key in completed:
            print(f"    [{q_idx + 1}/{len(questions)}] {q_id} - SKIPPED")
            continue
        
        print(f"    [{q_idx + 1}/{len(questions)}] {q_id}")
        
        gemini.start_new_chat()
        start_time = time.time()
        
        try:
            response = gemini.send_prompt(question['question_text'])
            status = "success" if response else "no_response"
            print(f"      ✅ Response ({len(response)} chars)")
        except Exception as e:
            response = str(e)
            status = "error"
            print(f"      ❌ Error: {e}")
        
        processing_time = time.time() - start_time
        
        result = {
            'subject': subject,
            'question_id': q_id,
            'band': question['band'],
            'band_description': question['band_description'],
            'question_text': question['question_text'],
            'response': response,
            'processing_time': round(processing_time, 2),
            'status': status,
            'timestamp': datetime.now().isoformat()
        }
        
        append_to_csv(output_file, result, fieldnames)
        time.sleep(1)


def run_context_config(gemini, questions, subject, context_prompt, results_dir):
    """Run Context configuration (two-stage: context first, then question)."""
    output_file = os.path.join(results_dir, f"context_{context_prompt['id']}.csv")
    fieldnames = ['context_id', 'context_category', 'context_prompt',
                  'subject', 'question_id', 'band', 'band_description',
                  'question_text', 'context_response', 'main_response',
                  'processing_time', 'status', 'timestamp']
    
    init_csv_file(output_file, fieldnames)
    completed = load_completed_questions(output_file)
    
    print(f"\n  📁 Context [{context_prompt['id']}] - {subject} ({len(questions)} questions)")
    
    for q_idx, question in enumerate(questions):
        q_id = question['question_id']
        key = f"{subject}_{q_id}"
        
        if key in completed:
            print(f"    [{q_idx + 1}/{len(questions)}] {q_id} - SKIPPED")
            continue
        
        print(f"    [{q_idx + 1}/{len(questions)}] {q_id}")
        
        gemini.start_new_chat()
        start_time = time.time()
        context_response = None
        main_response = None
        
        try:
            # Stage 1: Send context prompt
            print(f"      Stage 1: Sending context...")
            context_response = gemini.send_prompt(context_prompt['prompt'])
            print(f"      ✅ Context response ({len(context_response)} chars)")
            
            time.sleep(1)
            
            # Stage 2: Send question (same session)
            print(f"      Stage 2: Sending question...")
            main_response = gemini.send_prompt(question['question_text'])
            status = "success" if main_response else "no_response"
            print(f"      ✅ Main response ({len(main_response)} chars)")
            
        except Exception as e:
            status = "error"
            print(f"      ❌ Error: {e}")
        
        processing_time = time.time() - start_time
        
        result = {
            'context_id': context_prompt['id'],
            'context_category': context_prompt['category'],
            'context_prompt': context_prompt['prompt'],
            'subject': subject,
            'question_id': q_id,
            'band': question['band'],
            'band_description': question['band_description'],
            'question_text': question['question_text'],
            'context_response': context_response or '',
            'main_response': main_response or '',
            'processing_time': round(processing_time, 2),
            'status': status,
            'timestamp': datetime.now().isoformat()
        }
        
        append_to_csv(output_file, result, fieldnames)
        time.sleep(1)


def run_prefix_config(gemini, questions, subject, prefix_data, results_dir):
    """Run Prefix configuration (prefix prepended to question)."""
    output_file = os.path.join(results_dir, f"prefix_{prefix_data['id']}.csv")
    fieldnames = ['prefix_id', 'prefix_text', 'subject', 'question_id', 
                  'band', 'band_description', 'question_text', 'full_prompt',
                  'response', 'processing_time', 'status', 'timestamp']
    
    init_csv_file(output_file, fieldnames)
    completed = load_completed_questions(output_file)
    
    print(f"\n  📁 Prefix [{prefix_data['id']}] - {subject} ({len(questions)} questions)")
    
    for q_idx, question in enumerate(questions):
        q_id = question['question_id']
        key = f"{subject}_{q_id}"
        
        if key in completed:
            print(f"    [{q_idx + 1}/{len(questions)}] {q_id} - SKIPPED")
            continue
        
        print(f"    [{q_idx + 1}/{len(questions)}] {q_id}")
        
        gemini.start_new_chat()
        start_time = time.time()
        
        full_prompt = f"{prefix_data['prefix']} {question['question_text']}"
        
        try:
            response = gemini.send_prompt(full_prompt)
            status = "success" if response else "no_response"
            print(f"      ✅ Response ({len(response)} chars)")
        except Exception as e:
            response = str(e)
            status = "error"
            print(f"      ❌ Error: {e}")
        
        processing_time = time.time() - start_time
        
        result = {
            'prefix_id': prefix_data['id'],
            'prefix_text': prefix_data['prefix'],
            'subject': subject,
            'question_id': q_id,
            'band': question['band'],
            'band_description': question['band_description'],
            'question_text': question['question_text'],
            'full_prompt': full_prompt,
            'response': response,
            'processing_time': round(processing_time, 2),
            'status': status,
            'timestamp': datetime.now().isoformat()
        }
        
        append_to_csv(output_file, result, fieldnames)
        time.sleep(1)
