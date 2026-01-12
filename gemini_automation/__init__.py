# Gemini Automation Package
from .browser import GeminiAutomation
from .prompts import CONTEXT_PROMPTS, PREFIX_PROMPTS
from .csv_utils import (
    read_questions_from_csv,
    get_all_csv_files,
    get_subject_from_filename,
    init_csv_file,
    append_to_csv,
    load_completed_questions
)
from .runners import run_control_config, run_context_config, run_prefix_config

__all__ = [
    'GeminiAutomation',
    'CONTEXT_PROMPTS',
    'PREFIX_PROMPTS',
    'read_questions_from_csv',
    'get_all_csv_files',
    'get_subject_from_filename',
    'init_csv_file',
    'append_to_csv',
    'load_completed_questions',
    'run_control_config',
    'run_context_config',
    'run_prefix_config',
]
