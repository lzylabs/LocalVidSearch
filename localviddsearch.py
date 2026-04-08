import os
import subprocess
import json
from pathlib import Path
import argparse

FFMPEG_PATH = os.environ.get('FFMPEG_PATH', r"C:\Users\kndsk\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1-full_build\bin\ffmpeg.exe")
FFPROBE_PATH = os.environ.get('FFPROBE_PATH', r"C:\Users\kndsk\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1-full_build\bin\ffprobe.exe")

VIDEO_EXTENSIONS = {'.mp4', '.mov', '.mkv', '.avi'}
INDEX_FILE = 'index/video_index.json'

def get_ffmpeg_path():
    """Get FFmpeg path - check environment or common locations"""
    if os.path.exists(FFMPEG_PATH):
        return FFMPEG_PATH, FFPROBE_PATH
    
    common_paths = [
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        r"C:\ffmpeg\bin\ffmpeg.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\ffmpeg\bin\ffmpeg.exe"),
    ]
    
    for p in common_paths:
        if os.path.exists(p):
            return p, p.replace('ffmpeg', 'ffprobe')
    
    return 'ffmpeg', 'ffprobe'

def extract_frames(video_path, output_dir, num_frames=3):
    """Extract frames from video using ffmpeg"""
    ffmpeg, ffprobe = get_ffmpeg_path()
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    result = subprocess.run(
        [ffprobe, '-v', 'error', '-show_entries', 'format=duration', 
         '-of', 'default=noprint_wrappers=1:nokey=1', str(video_path)],
        capture_output=True, text=True
    )
    try:
        duration = float(result.stdout.strip())
    except:
        duration = 30
    
    interval = max(duration / num_frames, 1)
    frames = []
    
    for i in range(num_frames):
        timestamp = i * interval
        output_file = os.path.join(output_dir, f"frame_{i:03d}.jpg")
        
        subprocess.run([
            ffmpeg, '-y', '-ss', str(timestamp), '-i', str(video_path),
            '-vframes', '1', '-q:v', '2', output_file
        ], capture_output=True)
        
        if os.path.exists(output_file):
            frames.append(output_file)
    
    return frames

def analyze_video(video_path, model='qwen3-vl:4b'):
    """Analyze video using Ollama"""
    import ollama
    
    frames_dir = os.path.join('.index', 'frames', Path(video_path).stem)
    
    frames = extract_frames(video_path, frames_dir, 3)
    if not frames:
        return "Could not extract frames"
    
    try:
        response = ollama.chat(
            model=model,
            messages=[{
                'role': 'user',
                'content': 'Briefly describe what is in this video frame. Just 1-2 sentences. Focus on: people, objects, setting, action.',
                'images': [frames[0]]
            }]
        )
        description = response['message']['content']
    except Exception as e:
        description = f"Error: {e}"
    
    for f in frames:
        try: os.remove(f)
        except: pass
    try: os.rmdir(frames_dir)
    except: pass
    
    return description

def index_folder(folder_path, model='qwen3-vl:4b', limit=None):
    """Index all videos in folder"""
    import ollama
    
    folder = Path(folder_path)
    videos = []
    for ext in VIDEO_EXTENSIONS:
        videos.extend(folder.rglob(f"*{ext}"))
    
    print(f"Found {len(videos)} videos")
    
    os.makedirs('.index', exist_ok=True)
    
    existing = []
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, 'r') as f:
            existing = json.load(f)
    
    existing_files = {v['file'] for v in existing}
    videos = [v for v in videos if str(v) not in existing_files]
    
    print(f"Indexing {len(videos)} new videos...")
    
    results = existing.copy()
    for i, video in enumerate(videos, 1):
        if limit and i > limit:
            break
        print(f"[{i}/{len(videos)}] {video.name}")
        try:
            desc = analyze_video(video, model)
            results.append({'file': str(video), 'name': video.name, 'description': desc})
            print(f"  -> {desc[:100]}...")
            
            with open(INDEX_FILE, 'w') as f:
                json.dump(results, f, indent=2)
        except Exception as e:
            print(f"  -> Error: {e}")
    
    print(f"\nTotal indexed: {len(results)} videos")
    return results

def search_videos(query, model='qwen3-vl:4b', limit=5):
    """Search indexed videos"""
    import ollama
    
    if not os.path.exists(INDEX_FILE):
        print("No index found. Run 'index' command first.")
        return
    
    with open(INDEX_FILE, 'r') as f:
        videos = json.load(f)
    
    print(f"Searching {len(videos)} videos for: '{query}'\n")
    
    response = ollama.chat(
        model=model,
        messages=[{
            'role': 'user',
            'content': f'Does this video match the query "{query}"? Answer YES or NO and explain briefly.\n\nVideo description: {videos[0]["description"]}'
        }]
    )
    
    results = []
    for video in videos:
        try:
            response = ollama.chat(
                model=model,
                messages=[{
                    'role': 'user',
                    'content': f'Query: "{query}"\n\nVideo: {video["description"]}\n\nDoes this match? Answer YES or NO and give a 1-sentence reason.'
                }]
            )
            result = response['message']['content']
            if 'YES' in result.upper()[:10]:
                results.append({'video': video, 'reason': result})
        except Exception as e:
            pass
    
    results = results[:limit]
    
    print(f"Found {len(results)} matches:\n")
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['video']['name']}")
        print(f"   {r['reason']}\n")

def interactive_mode(model='qwen3-vl:4b'):
    """Interactive search mode"""
    import ollama
    
    if not os.path.exists(INDEX_FILE):
        print("No index found. Run 'index' command first.")
        return
    
    with open(INDEX_FILE, 'r') as f:
        videos = json.load(f)
    
    print(f"Loaded {len(videos)} indexed videos")
    print("Type 'quit' to exit, 'list' to see all videos\n")
    
    while True:
        query = input("Search> ").strip()
        if not query or query.lower() == 'quit':
            break
        if query.lower() == 'list':
            for v in videos:
                print(f"  - {v['name']}: {v['description'][:80]}...")
            continue
        
        results = []
        for video in videos:
            try:
                response = ollama.chat(
                    model=model,
                    messages=[{
                        'role': 'user',
                        'content': f'Query: "{query}" Video: {video["description"]} Match? YES/NO'
                    }]
                )
                if 'YES' in response['message']['content'].upper()[:10]:
                    results.append(video)
            except:
                pass
        
        print(f"\n{len(results)} matches:")
        for v in results[:10]:
            print(f"  - {v['name']}: {v['description'][:80]}...")
        print()

def main():
    parser = argparse.ArgumentParser(description='LocalVidSearch - Semantic video search with local models')
    subparsers = parser.add_subparsers(dest='command')
    
    index_parser = subparsers.add_parser('index', help='Index videos in a folder')
    index_parser.add_argument('folder', help='Folder containing videos')
    index_parser.add_argument('--model', default='qwen3-vl:4b', help='Ollama model to use')
    index_parser.add_argument('--limit', type=int, help='Limit number of videos to index')
    
    search_parser = subparsers.add_parser('search', help='Search indexed videos')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('--model', default='qwen3-vl:4b', help='Ollama model to use')
    search_parser.add_argument('--limit', type=int, default=5, help='Number of results')
    
    subparsers.add_parser('interactive', help='Interactive search mode')
    subparsers.add_parser('stats', help='Show index statistics')
    
    args = parser.parse_args()
    
    if args.command == 'index':
        index_folder(args.folder, args.model, args.limit)
    elif args.command == 'search':
        search_videos(args.query, args.model, args.limit)
    elif args.command == 'interactive':
        interactive_mode(args.model if hasattr(args, 'model') else 'qwen3-vl:4b')
    elif args.command == 'stats':
        if os.path.exists(INDEX_FILE):
            with open(INDEX_FILE, 'r') as f:
                videos = json.load(f)
            print(f"Indexed videos: {len(videos)}")
        else:
            print("No index found")
    else:
        parser.print_help()

if __name__ == '__main__':
    main()