# Config File Guide - NVIDIA AI Pipeline

## 🎯 Why Use a Config File?

**Benefits:**
- ✅ **No code editing** - Change settings without touching Python
- ✅ **Easy model switching** - Just change one line
- ✅ **Multiple configurations** - Keep different configs for different tasks
- ✅ **Version control friendly** - Track configuration changes
- ✅ **Secure** - Keep API key separate from code

---

## 📝 Config File Structure

The `config.yaml` file has all your settings:

```yaml
# API Configuration
api_key: "nvapi-your-key-here"

# Model Selection
model: "mistralai/mistral-large-2-instruct"

# File Paths
input_file: "prompts.txt"
output_file: "nvidia_responses.json"

# Model Parameters
max_tokens: 1024
temperature: 0.7
top_p: 0.9

# Rate Limiting
delay_between_requests: 1

# Output Options
show_preview: true
preview_length: 100
timestamp_in_filename: false
```

---

## 🚀 Quick Start with Config

### Step 1: First Run (Auto-creates config)
```bash
python3 nvidia_pipeline.py
```
This creates `config.yaml` if it doesn't exist.

### Step 2: Edit Config
```bash
nano config.yaml
```

Change these lines:
```yaml
api_key: "nvapi-paste-your-key-here"
model: "mistralai/mistral-large-2-instruct"
```

### Step 3: Run Again
```bash
python3 nvidia_pipeline.py
```
Done! It uses your settings.

---

## 🎨 Available Models

Simply change the `model:` line in config.yaml:

### Fast & Efficient (Recommended)
```yaml
model: "mistralai/mistral-large-2-instruct"
```
- **Speed:** ⚡⚡⚡ Very Fast (2-3s)
- **Quality:** ⭐⭐⭐⭐ Excellent
- **Best for:** General use, everyday tasks

### Deep Reasoning
```yaml
model: "deepseek-ai/deepseek-r1-distill-llama-70b"
```
- **Speed:** ⚡⚡ Fast (3-4s)
- **Quality:** ⭐⭐⭐⭐⭐ Outstanding reasoning
- **Best for:** Complex problems, detailed analysis

### Most Powerful
```yaml
model: "nvidia/llama-3.1-nemotron-70b-instruct"
```
- **Speed:** ⚡⚡ Fast (2-3s)
- **Quality:** ⭐⭐⭐⭐⭐ Excellent
- **Best for:** High accuracy needed, complex tasks

### Quick & Light
```yaml
model: "meta/llama-3.1-8b-instruct"
```
- **Speed:** ⚡⚡⚡⚡ Blazing fast (1-2s)
- **Quality:** ⭐⭐⭐ Good
- **Best for:** Simple queries, maximum speed

### Google's Model
```yaml
model: "google/gemma-2-27b-it"
```
- **Speed:** ⚡⚡⚡ Very Fast (2-3s)
- **Quality:** ⭐⭐⭐⭐ Great
- **Best for:** Balanced performance

---

## ⚙️ Configuration Options Explained

### API Configuration
```yaml
api_key: "nvapi-your-key-here"
```
Get your free key from: https://build.nvidia.com/

### Model Selection
```yaml
model: "mistralai/mistral-large-2-instruct"
```
Choose which AI model to use.

### File Paths
```yaml
input_file: "prompts.txt"
output_file: "nvidia_responses.json"
```
Where to read prompts and save results.

### Model Parameters

**max_tokens** (256-4096)
```yaml
max_tokens: 1024  # Default: good balance
max_tokens: 512   # Shorter responses, faster
max_tokens: 2048  # Longer, more detailed responses
```

**temperature** (0.0-1.0)
```yaml
temperature: 0.3  # Focused, deterministic
temperature: 0.7  # Balanced (default)
temperature: 0.9  # Creative, varied
```

**top_p** (0.0-1.0)
```yaml
top_p: 0.9  # Default: good diversity
top_p: 0.7  # More focused
top_p: 0.95 # More diverse
```

### Rate Limiting
```yaml
delay_between_requests: 1  # Seconds between prompts
delay_between_requests: 2  # If hitting rate limits
```

### Output Options

**show_preview**
```yaml
show_preview: true   # Show response preview in console
show_preview: false  # Only show in JSON file
```

**preview_length**
```yaml
preview_length: 100  # Characters to show in preview
preview_length: 200  # Longer preview
```

**timestamp_in_filename**
```yaml
timestamp_in_filename: false  # nvidia_responses.json
timestamp_in_filename: true   # nvidia_responses_20241219_143000.json
```

---

## 📋 Example Configurations

### 1. Fast Processing (Speed Priority)
```yaml
# config_fast.yaml
api_key: "nvapi-your-key"
model: "meta/llama-3.1-8b-instruct"
input_file: "prompts.txt"
output_file: "fast_responses.json"
max_tokens: 512
temperature: 0.7
top_p: 0.9
delay_between_requests: 1
show_preview: true
preview_length: 100
timestamp_in_filename: false
```

**Use it:**
```bash
cp config_fast.yaml config.yaml
python3 nvidia_pipeline.py
```

### 2. High Quality (Quality Priority)
```yaml
# config_quality.yaml
api_key: "nvapi-your-key"
model: "nvidia/llama-3.1-nemotron-70b-instruct"
input_file: "prompts.txt"
output_file: "quality_responses.json"
max_tokens: 2048
temperature: 0.3
top_p: 0.8
delay_between_requests: 2
show_preview: true
preview_length: 150
timestamp_in_filename: false
```

### 3. Creative Writing
```yaml
# config_creative.yaml
api_key: "nvapi-your-key"
model: "mistralai/mistral-large-2-instruct"
input_file: "creative_prompts.txt"
output_file: "creative_responses.json"
max_tokens: 1024
temperature: 0.9
top_p: 0.95
delay_between_requests: 1
show_preview: true
preview_length: 200
timestamp_in_filename: true
```

### 4. Code Generation
```yaml
# config_code.yaml
api_key: "nvapi-your-key"
model: "deepseek-ai/deepseek-r1-distill-llama-70b"
input_file: "code_prompts.txt"
output_file: "code_responses.json"
max_tokens: 2048
temperature: 0.2
top_p: 0.7
delay_between_requests: 2
show_preview: true
preview_length: 150
timestamp_in_filename: false
```

---

## 🔄 Switching Between Configs

### Method 1: Multiple Config Files
```bash
# Create different configs
cp config.yaml config_default.yaml
nano config.yaml  # Edit for current task

# Switch back
cp config_default.yaml config.yaml
```

### Method 2: Use Different Config Files
Save configs with descriptive names:
- `config_fast.yaml` - For speed
- `config_quality.yaml` - For quality
- `config_creative.yaml` - For creative tasks

Then copy the one you need:
```bash
cp config_quality.yaml config.yaml
python3 nvidia_pipeline.py
```

---

## 💡 Best Practices

### 1. Keep API Key Secure
```yaml
# ✅ Good - in config.yaml (add to .gitignore)
api_key: "nvapi-actual-key"

# ❌ Bad - hardcoded in Python
NVIDIA_API_KEY = "nvapi-actual-key"
```

### 2. Use Descriptive Output Files
```yaml
# For batch jobs
output_file: "batch1_results.json"
output_file: "research_data_20241219.json"

# With timestamps
timestamp_in_filename: true  # Auto-adds timestamp
```

### 3. Tune Parameters for Your Task

**For factual queries:**
```yaml
temperature: 0.3  # More focused
top_p: 0.8
```

**For creative tasks:**
```yaml
temperature: 0.9  # More creative
top_p: 0.95
```

**For code:**
```yaml
temperature: 0.2  # Very focused
top_p: 0.7
max_tokens: 2048  # Longer code snippets
```

### 4. Adjust Rate Limiting
```yaml
# If you get rate limit errors:
delay_between_requests: 2  # Slow down

# For small batches:
delay_between_requests: 1  # Default

# For testing:
delay_between_requests: 0.5  # Faster
```

---

## 🔐 Security Tips

### Never Commit API Keys to Git

**.gitignore:**
```
config.yaml
*.yaml
nvapi-*
```

### Use Environment Variables (Advanced)
```yaml
# config.yaml
api_key: "${NVIDIA_API_KEY}"
```

Then:
```bash
export NVIDIA_API_KEY="nvapi-your-key"
python3 nvidia_pipeline.py
```

### Keep Separate Configs
- `config.yaml` - Your actual config (gitignored)
- `config.example.yaml` - Template (committed to git)

```yaml
# config.example.yaml
api_key: "nvapi-YOUR_API_KEY_HERE"
model: "mistralai/mistral-large-2-instruct"
# ... rest of config
```

---

## 🐛 Troubleshooting

### "Config file not found"
**Cause:** No config.yaml exists  
**Fix:** Run script once - it creates default config

### "API Key not configured"
**Cause:** api_key still has placeholder  
**Fix:** Edit config.yaml with real API key

### "Model not found"
**Cause:** Typo in model name  
**Fix:** Copy exact model name from https://build.nvidia.com/

### YAML parsing error
**Cause:** Invalid YAML syntax  
**Fix:** Check indentation, quotes, colons

**Valid:**
```yaml
model: "mistralai/mistral-large-2-instruct"
```

**Invalid:**
```yaml
model "mistralai/mistral-large-2-instruct"  # Missing colon
model: mistralai/mistral-large-2-instruct  # Missing quotes
```

---

## ✅ Quick Reference

**Change model:**
```yaml
model: "your-chosen-model"
```

**Change speed/quality:**
```yaml
temperature: 0.3  # More focused
temperature: 0.9  # More creative
```

**Change output:**
```yaml
output_file: "my_results.json"
timestamp_in_filename: true
```

**Rate limiting:**
```yaml
delay_between_requests: 2  # Slow down
```

---

## 🎯 Next Steps

1. **Edit** `config.yaml` with your settings
2. **Test** with a few prompts
3. **Create** multiple configs for different tasks
4. **Switch** configs as needed

That's it! Config files make everything easier! 🚀
