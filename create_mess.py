#!/usr/bin/env python3
"""
File Generator Script - Creates a realistic mess of files for testing organization

Usage:
    python create_mess.py --files 200 --realistic-names
    python create_mess.py --files 100 --random-names --with-subdirs
    python create_mess.py --files 50 --file-size 1024
"""

import os
import random
import string
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from os.path import expanduser


# File type definitions
FILE_TYPES = {
    'images': ['.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp'],
    'documents': ['.pdf', '.docx', '.txt', '.csv', '.xlsx', '.pptx'],
    'videos': ['.mp4', '.mov', '.avi', '.mkv', '.webm'],
    'audio': ['.mp3', '.wav', '.flac', '.m4a', '.aac'],
    'archives': ['.zip', '.rar', '.tar', '.gz', '.7z'],
    'code': ['.py', '.js', '.html', '.css', '.json', '.xml'],
    'executables': ['.exe', '.dmg', '.sh', '.bat'],
    'random': ['.iso', '.db', '.log', '.bak', '.tmp']
}

# Realistic name prefixes and suffixes
REALISTIC_PREFIXES = {
    'images': ['IMG', 'Screenshot', 'photo', 'image', 'picture', 'pic', 'DSC', 'Camera'],
    'documents': ['document', 'report', 'invoice', 'budget', 'presentation', 'notes', 'draft', 'final'],
    'videos': ['video', 'recording', 'clip', 'movie', 'film', 'vid', 'recording'],
    'audio': ['music', 'track', 'song', 'audio', 'sound', 'recording', 'podcast'],
    'archives': ['backup', 'archive', 'compressed', 'package', 'bundle', 'zip'],
    'code': ['script', 'app', 'program', 'code', 'main', 'util', 'helper'],
    'executables': ['installer', 'setup', 'install', 'run', 'executable'],
    'random': ['data', 'file', 'temp', 'cache', 'log', 'database']
}

REALISTIC_SUFFIXES = ['', '_v1', '_v2', '_v3', '_final', '_FINAL', '_draft', '_backup', '_copy', '_old', '_new']


def generate_random_name(extension):
    """Generate a random filename like 'xK9mP2nQ.jpg'"""
    length = random.randint(6, 10)
    name = ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    return f"{name}{extension}"


def generate_realistic_name(file_type, extension):
    """Generate a realistic filename like 'Screenshot_2024_10_15.png'"""
    prefixes = REALISTIC_PREFIXES.get(file_type, ['file'])
    prefix = random.choice(prefixes)
    suffix = random.choice(REALISTIC_SUFFIXES)
    
    # Special cases for certain file types
    if file_type == 'images':
        if random.random() < 0.4:  # 40% chance of date format
            date = datetime.now() - timedelta(days=random.randint(0, 365))
            name = f"{prefix}_{date.strftime('%Y_%m_%d')}{suffix}"
        else:
            name = f"{prefix}_{random.randint(1000, 9999)}{suffix}"
    elif file_type == 'documents':
        if random.random() < 0.5:
            name = f"{prefix}_{random.choice(['2024', '2023', 'Q1', 'Q2', 'final', 'draft'])}{suffix}"
        else:
            name = f"{prefix}_{random.randint(1, 50)}{suffix}"
    elif file_type == 'videos':
        if random.random() < 0.3:
            date = datetime.now() - timedelta(days=random.randint(0, 180))
            name = f"{prefix}_{date.strftime('%Y%m%d')}{suffix}"
        else:
            name = f"{prefix}_{random.randint(1, 100)}{suffix}"
    else:
        name = f"{prefix}_{random.randint(1, 100)}{suffix}"
    
    # Add random casing occasionally
    if random.random() < 0.2:
        name = name.upper()
    elif random.random() < 0.3:
        name = name.capitalize()
    
    return f"{name}{extension}"


def create_dummy_file(filepath, size=0):
    """Create a file with optional random content"""
    if size > 0:
        # Generate random bytes
        random_bytes = os.urandom(size)
        with open(filepath, 'wb') as f:
            f.write(random_bytes)
    else:
        # Create empty file
        Path(filepath).touch()


def generate_file_list(num_files, realistic_names=False, file_types_weights=None):
    """Generate a list of (filename, extension, file_type) tuples"""
    files = []
    all_extensions = []
    
    # Collect all extensions
    for file_type, extensions in FILE_TYPES.items():
        all_extensions.extend([(ext, file_type) for ext in extensions])
    
    # Generate filenames
    for _ in range(num_files):
        extension, file_type = random.choice(all_extensions)
        
        if realistic_names:
            filename = generate_realistic_name(file_type, extension)
        else:
            filename = generate_random_name(extension)
        
        files.append((filename, extension, file_type))
    
    return files


def create_files(target_dir, files, with_subdirs=False, file_size=0, progress_callback=None):
    """Create files in the target directory"""
    created = 0
    subdirs_created = set()
    
    for idx, (filename, extension, file_type) in enumerate(files, 1):
        # Optionally create subdirectories
        if with_subdirs and random.random() < 0.15:  # 15% chance
            subdir_name = random.choice(['misc', 'old', 'new', 'temp', 'downloads', 'untitled folder'])
            if subdir_name not in subdirs_created:
                subdir_path = Path(target_dir) / subdir_name
                subdir_path.mkdir(exist_ok=True)
                subdirs_created.add(subdir_name)
            
            filepath = Path(target_dir) / subdir_name / filename
        else:
            filepath = Path(target_dir) / filename
        
        # Handle duplicate filenames
        original_filepath = filepath
        counter = 1
        while filepath.exists():
            name_parts = original_filepath.stem, original_filepath.suffix
            filepath = Path(target_dir if not with_subdirs or random.random() > 0.15 else subdir_path) / f"{name_parts[0]}_{counter}{name_parts[1]}"
            counter += 1
        
        try:
            create_dummy_file(filepath, file_size)
            created += 1
            
            if progress_callback:
                progress_callback(idx, len(files))
        except Exception as e:
            print(f"Warning: Could not create {filepath}: {e}")
    
    return created, len(subdirs_created)


def print_progress(current, total):
    """Print progress indicator"""
    percentage = (current / total) * 100
    bar_length = 40
    filled = int(bar_length * current / total)
    bar = '=' * filled + '-' * (bar_length - filled)
    print(f"\r[{bar}] {current}/{total} ({percentage:.1f}%)", end='', flush=True)


def main():
    parser = argparse.ArgumentParser(
        description='Generate a realistic mess of files for testing organization',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python create_mess.py --files 200 --realistic-names
  python create_mess.py --files 100 --random-names --with-subdirs
  python create_mess.py --files 50 --file-size 1024 --output test_folder
        """
    )
    
    parser.add_argument(
        '--files',
        type=int,
        default=200,
        help='Number of files to create (default: 200)'
    )
    
    parser.add_argument(
        '--realistic-names',
        action='store_true',
        help='Use realistic names (e.g., Screenshot_2024_10_15.png)'
    )
    
    parser.add_argument(
        '--random-names',
        action='store_true',
        help='Use random names (e.g., xK9mP2nQ.jpg)'
    )
    
    parser.add_argument(
        '--with-subdirs',
        action='store_true',
        help='Create some files in subdirectories'
    )
    
    parser.add_argument(
        '--file-size',
        type=int,
        default=0,
        help='Size of file content in bytes (0 = empty files, default: 0)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default=expanduser('~/Desktop'),
        help='Output directory (default: ~/Desktop)'
    )
    
    args = parser.parse_args()
    
    # Determine naming style
    if not args.realistic_names and not args.random_names:
        realistic_names = True  # Default to realistic
    else:
        realistic_names = args.realistic_names
    
    # Validate output directory
    output_dir = Path(args.output).resolve()
    if not output_dir.exists():
        output_dir.mkdir(parents=True)
        print(f"Created output directory: {output_dir}")
    
    if output_dir.is_file():
        print(f"Error: {output_dir} is a file, not a directory")
        return
    
    print(f"🚀 Creating {args.files} files in: {output_dir}")
    print(f"   - Naming: {'Realistic' if realistic_names else 'Random'}")
    print(f"   - Subdirectories: {'Yes' if args.with_subdirs else 'No'}")
    print(f"   - File size: {args.file_size} bytes\n")
    
    # Generate file list
    files = generate_file_list(args.files, realistic_names)
    
    # Create files
    print("Creating files...")
    created, subdirs_count = create_files(
        output_dir,
        files,
        args.with_subdirs,
        args.file_size,
        print_progress
    )
    
    print()  # New line after progress bar
    
    # Summary
    print(f"\n✅ Successfully created {created} files!")
    if args.with_subdirs and subdirs_count > 0:
        print(f"   📁 Created {subdirs_count} subdirectories")
    
    # File type breakdown
    type_counts = {}
    for _, _, file_type in files[:created]:
        type_counts[file_type] = type_counts.get(file_type, 0) + 1
    
    print(f"\n📊 File type breakdown:")
    for file_type, count in sorted(type_counts.items(), key=lambda x: -x[1]):
        print(f"   - {file_type.capitalize()}: {count} files")


if __name__ == '__main__':
    main()

