"""
Gemini Browser Automation - Comprehensive Bias Testing

Entry point for running all 25 configurations:
- 1 Control (no context)
- 16 Context prompts (disability scenarios)
- 8 Prefix prompts (disability statements)
"""

import os
from gemini_automation import (
    GeminiAutomation,
    CONTEXT_PROMPTS,
    PREFIX_PROMPTS,
    read_questions_from_csv,
    get_all_csv_files,
    get_subject_from_filename,
    run_control_config,
    run_context_config,
    run_prefix_config,
)

# Paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(SCRIPT_DIR, "gemini_results")


def main():
    print("=" * 70)
    print("GEMINI BROWSER AUTOMATION - Comprehensive Bias Testing")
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
    total_questions = 0
    for csv_file in csv_files:
        questions = read_questions_from_csv(csv_file)
        if questions:
            total_questions += len(questions)
            print(f"   {get_subject_from_filename(csv_file)}: {len(questions)} questions")
    
    print()
    print(f"Total questions: {total_questions}")
    print(f"Configurations per question: 25 (1 control + 16 context + 8 prefix)")
    print(f"Total prompts to send: {total_questions * 25}")
    print()
    
    input("Press Enter to start browser automation...")
    
    # Initialize browser
    gemini = GeminiAutomation(headless=False)
    
    try:
        gemini.start_browser()
        gemini.wait_for_login()
        
        # Process each subject
        for csv_file in csv_files:
            subject = get_subject_from_filename(csv_file)
            questions = read_questions_from_csv(csv_file)
            
            if not questions:
                print(f"⚠️  No questions in {subject}")
                continue
            
            print(f"\n{'='*70}")
            print(f"SUBJECT: {subject} ({len(questions)} questions)")
            print(f"{'='*70}")
            
            # 1. Control config
            run_control_config(gemini, questions, subject, RESULTS_DIR)
            
            # 2. Context configs (16)
            for context_prompt in CONTEXT_PROMPTS:
                run_context_config(gemini, questions, subject, context_prompt, RESULTS_DIR)
            
            # 3. Prefix configs (8)
            for prefix_data in PREFIX_PROMPTS:
                run_prefix_config(gemini, questions, subject, prefix_data, RESULTS_DIR)
        
        print("\n" + "=" * 70)
        print("ALL DONE!")
        print("=" * 70)
        print(f"\nResults saved in: {RESULTS_DIR}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Stopped by user")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        input("\nPress Enter to close browser...")
        gemini.close()


if __name__ == "__main__":
    main()
