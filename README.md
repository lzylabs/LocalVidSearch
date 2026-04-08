# LocalVidSearch

Semantic video search using local Ollama models. Index your videos and search them with natural language queries.

## Features

- **Local processing** - Uses your Ollama models, no API keys needed
- **Multi-model support** - Works with qwen3-vl, gemma3, llama3.2-vision, etc.
- **Simple CLI** - Index folders, search with natural language
- **Frame extraction** - Extracts key frames and analyzes with vision model

## Requirements

- [Ollama](https://ollama.com/) installed with a vision model
- FFmpeg (optional - for frame extraction)
- Python 3.11+

## Installation

```bash
git clone https://github.com/yourusername/localviddsearch.git
cd localviddsearch
pip install -r requirements.txt
```

## Setup

1. Install Ollama and pull a vision model:
```bash
ollama pull qwen3-vl:4b
# or
ollama pull gemma3:4b
# or  
ollama pull llama3.2:latest
```

2. Test your model:
```bash
ollama list
```

## Usage

### Index videos

```bash
python localviddsearch.py index "path/to/videos" --model qwen3-vl:4b
```

Options:
- `--model` - Ollama model to use (default: qwen3-vl:4b)
- `--frames` - Number of frames to extract per video (default: 3)

### Search videos

```bash
python localviddsearch.py search "person sitting on bench"
```

Options:
- `--limit` - Number of results to show (default: 5)

### Interactive mode

```bash
python localviddsearch.py interactive --model qwen3-vl:4b
```

## Examples

```bash
# Index your vacation videos
python localviddsearch.py index "./vacation" --model gemma3:4b

# Search for specific content
python localviddsearch.py search "beach sunset"
python localviddsearch.py search "person talking"
python localviddsearch.py search "car driving"
```

## Project Structure

```
localviddsearch/
├── localviddsearch.py    # Main CLI script
├── requirements.txt      # Python dependencies
├── README.md            # This file
└── index/               # Created automatically - stores video index
```

## Supported Models

Tested with:
- `qwen3-vl:4b` - Fast, good quality
- `gemma3:4b` - Google's model
- `llama3.2:latest` - Meta's model
- `gemma4:e4b` - Latest Gemma

Any Ollama vision-capable model should work.

## Notes

- First run downloads the model (several GB)
- Indexing speed depends on your hardware
- Search is instant after indexing
- Index is stored locally in `index/` folder