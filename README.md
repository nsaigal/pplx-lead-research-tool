# 🔬 Perplexity Lead Research Tool

AI-powered lead research using Perplexity Sonar API. Research sales leads and generate personalized outreach messages automatically.

## What it does

- 🔍 **Research leads** from CSV data using AI
- 🤖 **Generate outreach** messages based on findings  
- 📊 **Track costs** across different Sonar models
- 📝 **Export results** to organized markdown files

## Quick start

```bash
# Install
pip install -r requirements.txt

# Set API key
export PERPLEXITY_API_KEY=your_key_here

# Run (uses leads.csv and prompts.yaml by default)
python main.py

# Custom files
python main.py --csv my_leads.csv --prompts my_prompts.yaml
```

## Setup

1. **Get API key** from [Perplexity](https://www.perplexity.ai/settings/api)
2. **Copy prompts**: `cp prompts.example.yaml prompts.yaml`
3. **Customize prompts** in `prompts.yaml` (company name, value prop, etc.)
4. **Add your leads** to `leads.csv`. Use the format from `leads.example.csv`

## Leads CSV format

```csv
Name,Title,Facility,Location
John Doe,CMO,City Hospital,NYC
Jane Smith,VP IT,Regional Medical,LA
```

## How it works

1. **Reads CSV** → processes each lead
2. **AI research** → finds relevant info using Sonar API with search grounding
3. **Generates outreach** → personalized messages based on findings
4. **Saves results** → individual markdown files for each lead (`lead.example.md`)

## Files

```
├── main.py              # Main script
├── sonar_api.py         # API wrapper  
├── prompts.yaml         # AI prompts (customize this)
├── leads.csv            # Your leads
└── leads/               # Output folder
    └── [name].md        # Individual results
```

## Customization

Edit `prompts.yaml` to:
- Set company name, your name/title
- Update value proposition
- Modify lead criteria (hospital size, tech stack, etc.)
- Customize example emails

## Perplexity Sonar API

This showcases practical Sonar API usage:
- **Web search integration** with real-time data
- **Structured output** via JSON schemas  
- **Cost optimization** across models
- **Citation management** for sources

[API Docs](https://docs.perplexity.ai/)

## API models & costs

| Model | Prompt | Completion | Citations | Search | Reasoning |
|-------|--------|------------|-----------|--------|-----------|
| sonar | $1/M | $1/M | - | - | - |
| sonar-pro | $3/M | $15/M | - | - | - |
| sonar-reasoning | $1/M | $5/M | - | - | - |
| sonar-reasoning-pro | $2/M | $8/M | - | - | - |
| sonar-deep-research | $2/M | $8/M | $2/M | $5/M | $3/M |

*M = million tokens*

## License

Educational/demo use. Comply with [Perplexity ToS](https://www.perplexity.ai/terms).