#!/usr/bin/env python3
"""
File Organizer Script - Organizes files into categorized folders based on file extensions

Usage:
    python organize_files.py --dry-run
    python organize_files.py --recursive
    python organize_files.py --date-based
    python organize_files.py --undo organization_log.txt
"""

import os
import shutil
import argparse
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from os.path import expanduser
import json


# File category definitions
CATEGORIES = {
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.ico', '.tiff', '.heic'],
    'Documents': ['.pdf', '.docx', '.doc', '.txt', '.xlsx', '.xls', '.pptx', '.ppt', '.csv', '.rtf'],
    'Videos': ['.mp4', '.mov', '.avi', '.mkv', '.flv', '.wmv', '.webm', '.m4v', '.3gp'],
    'Audio': ['.mp3', '.wav', '.flac', '.m4a', '.aac', '.ogg', '.wma', '.opus'],
    'Archives': ['.zip', '.rar', '.tar', '.gz', '.7z', '.bz2', '.xz', '.dmg'],
    'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.json', '.xml', '.ts', '.tsx', '.jsx', '.php', '.rb'],
    'Executables': ['.exe', '.dmg', '.sh', '.bat', '.app', '.deb', '.rpm', '.pkg'],
    'Others': []  # Everything else goes here
}

# System files to skip
SYSTEM_FILES = ['.DS_Store', '.localized', 'Thumbs.db', 'desktop.ini', '.gitkeep', '.gitignore']
SCRIPT_NAME = Path(__file__).name


class FileOrganizer:
    def __init__(self, target_dir, dry_run=False, recursive=False, date_based=False, 
                 min_size=None, max_size=None, log_file='organization_log.txt'):
        self.target_dir = Path(target_dir).resolve()
        self.dry_run = dry_run
        self.recursive = recursive
        self.date_based = date_based
        self.min_size = min_size
        self.max_size = max_size
        self.log_file = log_file
        self.log_entries = []
        self.stats = defaultdict(int)
        self.start_time = None
        self.moved_files = []
        
    def should_skip_file(self, filepath):
        """Check if file should be skipped"""
        # Skip system files
        if filepath.name in SYSTEM_FILES:
            return True, "System file"
        
        # Skip hidden files (starting with .)
        if filepath.name.startswith('.'):
            return True, "Hidden file"
        
        # Skip the script itself
        if filepath.name == SCRIPT_NAME or filepath.resolve() == Path(__file__).resolve():
            return True, "Script file"
        
        # Skip if size filtering is enabled
        if self.min_size is not None or self.max_size is not None:
            try:
                size = filepath.stat().st_size
                if self.min_size is not None and size < self.min_size:
                    return True, f"File too small ({size} < {self.min_size})"
                if self.max_size is not None and size > self.max_size:
                    return True, f"File too large ({size} > {self.max_size})"
            except OSError:
                return True, "Cannot access file size"
        
        return False, None
    
    def get_category(self, filepath):
        """Determine file category based on extension"""
        extension = filepath.suffix.lower()
        
        for category, extensions in CATEGORIES.items():
            if category == 'Others':
                continue
            if extension in extensions:
                return category
        
        return 'Others'
    
    def get_destination_path(self, filepath, category):
        """Get the destination path for a file"""
        if self.date_based:
            try:
                # Get file modification time
                mtime = filepath.stat().st_mtime
                date = datetime.fromtimestamp(mtime)
                year = date.strftime('%Y')
                month = date.strftime('%B')
                
                category_dir = self.target_dir / category / year / month
            except OSError:
                # Fallback to simple category if date can't be read
                category_dir = self.target_dir / category
        else:
            category_dir = self.target_dir / category
        
        return category_dir
    
    def get_unique_filename(self, dest_dir, filename):
        """Handle duplicate filenames by appending (1), (2), etc."""
        dest_path = dest_dir / filename
        
        if not dest_path.exists():
            return dest_path
        
        # File exists, find unique name
        stem = dest_path.stem
        suffix = dest_path.suffix
        counter = 1
        
        while True:
            new_name = f"{stem}({counter}){suffix}"
            new_path = dest_dir / new_name
            if not new_path.exists():
                return new_path
            counter += 1
    
    def collect_files(self):
        """Collect all files to organize"""
        files = []
        
        if self.recursive:
            # Walk through all subdirectories
            for filepath in self.target_dir.rglob('*'):
                if filepath.is_file():
                    skip, reason = self.should_skip_file(filepath)
                    if not skip:
                        # Only process files in subdirectories, not files already in category folders
                        if filepath.parent != self.target_dir:
                            # Check if parent is a category folder
                            parent_name = filepath.parent.name
                            is_category_folder = parent_name in CATEGORIES.keys()
                            if not is_category_folder:
                                files.append(filepath)
        else:
            # Only process files in the root directory
            for filepath in self.target_dir.iterdir():
                if filepath.is_file():
                    skip, reason = self.should_skip_file(filepath)
                    if not skip:
                        files.append(filepath)
        
        return files
    
    def organize_file(self, filepath):
        """Organize a single file"""
        category = self.get_category(filepath)
        dest_dir = self.get_destination_path(filepath, category)
        dest_file = self.get_unique_filename(dest_dir, filepath.name)
        
        # Log the operation
        log_entry = {
            'action': 'move',
            'source': str(filepath.relative_to(self.target_dir)),
            'destination': str(dest_file.relative_to(self.target_dir)),
            'category': category,
            'timestamp': datetime.now().isoformat()
        }
        self.log_entries.append(log_entry)
        
        if not self.dry_run:
            # Create destination directory
            dest_dir.mkdir(parents=True, exist_ok=True)
            
            # Move file
            try:
                shutil.move(str(filepath), str(dest_file))
                self.moved_files.append(log_entry)
            except Exception as e:
                log_entry['error'] = str(e)
                print(f"  ⚠️  Error moving {filepath.name}: {e}")
                return False
        else:
            self.moved_files.append(log_entry)
        
        self.stats[category] += 1
        return True
    
    def organize(self, progress_callback=None):
        """Organize all files"""
        self.start_time = datetime.now()
        
        print(f"🔍 Scanning {self.target_dir}...")
        files = self.collect_files()
        
        if not files:
            print("  No files found to organize!")
            return
        
        total = len(files)
        print(f"  Found {total} file(s) to organize\n")
        
        if self.dry_run:
            print("🔍 DRY-RUN MODE - No files will be moved\n")
        
        organized = 0
        skipped = 0
        
        for idx, filepath in enumerate(files, 1):
            if progress_callback:
                progress_callback(idx, total)
            
            if self.organize_file(filepath):
                organized += 1
            else:
                skipped += 1
        
        if progress_callback:
            progress_callback(total, total)
        
        print()  # New line after progress
        
        # Save log
        self.save_log()
        
        # Print summary
        elapsed = (datetime.now() - self.start_time).total_seconds()
        self.print_summary(organized, skipped, elapsed)
    
    def save_log(self):
        """Save organization log to file"""
        if not self.log_entries:
            return
        
        log_path = self.target_dir / self.log_file
        
        # Add header
        log_content = [
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Organization {'Started' if self.dry_run else 'Completed'}",
            f"Target directory: {self.target_dir}",
            f"Dry-run: {self.dry_run}",
            f"Recursive: {self.recursive}",
            f"Date-based: {self.date_based}",
            ""
        ]
        
        # Add entries
        for entry in self.log_entries:
            if 'error' in entry:
                log_content.append(f"ERROR: {entry['source']} - {entry['error']}")
            else:
                log_content.append(f"Moved: {entry['source']} → {entry['destination']}")
        
        # Save as both human-readable and JSON
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(log_content))
        
        # Also save JSON version for undo
        json_log_path = log_path.with_suffix('.json')
        with open(json_log_path, 'w', encoding='utf-8') as f:
            json.dump(self.log_entries, f, indent=2)
        
        print(f"\n📝 Log saved to: {log_path}")
    
    def print_summary(self, organized, skipped, elapsed):
        """Print organization summary"""
        mode = "DRY-RUN" if self.dry_run else "COMPLETED"
        action = "would organize" if self.dry_run else "organized"
        
        print(f"\n✅ {mode}: {action} {organized} file(s) in {elapsed:.2f} seconds")
        
        if skipped > 0:
            print(f"   ⚠️  Skipped {skipped} file(s)")
        
        if self.stats:
            print(f"\n📊 Summary by category:")
            total = sum(self.stats.values())
            for category in sorted(CATEGORIES.keys()):
                count = self.stats.get(category, 0)
                if count > 0:
                    percentage = (count / total) * 100
                    bar_length = 20
                    filled = int(bar_length * count / total) if total > 0 else 0
                    bar = '█' * filled + '░' * (bar_length - filled)
                    print(f"   {category:15s}: {count:4d} files [{bar}] {percentage:5.1f}%")
    
    def undo(self, log_file_path):
        """Undo organization based on log file"""
        log_path = Path(log_file_path)
        
        if not log_path.exists():
            print(f"❌ Log file not found: {log_path}")
            return
        
        # Try JSON format first, then text
        json_log_path = log_path.with_suffix('.json')
        if json_log_path.exists():
            with open(json_log_path, 'r', encoding='utf-8') as f:
                log_entries = json.load(f)
        else:
            # Parse text log (basic parsing)
            print("⚠️  JSON log not found. Text log parsing not fully supported.")
            print("   Please use the .json log file for undo functionality.")
            return
        
        print(f"🔄 Undoing organization from: {log_path}")
        print(f"   Found {len(log_entries)} operations to reverse\n")
        
        reversed_count = 0
        errors = 0
        
        for entry in reversed(log_entries):  # Reverse order
            if entry.get('action') != 'move':
                continue
            
            source = self.target_dir / entry['destination']
            dest = self.target_dir / entry['source']
            
            if not source.exists():
                print(f"  ⚠️  File not found: {entry['destination']}")
                errors += 1
                continue
            
            try:
                # Create destination directory if needed
                dest.parent.mkdir(parents=True, exist_ok=True)
                
                # Move file back
                shutil.move(str(source), str(dest))
                reversed_count += 1
                print(f"  ✓ Reversed: {entry['destination']} → {entry['source']}")
            except Exception as e:
                print(f"  ❌ Error reversing {entry['destination']}: {e}")
                errors += 1
        
        print(f"\n✅ Reversed {reversed_count} file(s)")
        if errors > 0:
            print(f"   ⚠️  {errors} error(s) encountered")


def print_progress(current, total):
    """Print progress indicator"""
    percentage = (current / total) * 100
    bar_length = 40
    filled = int(bar_length * current / total)
    bar = '=' * filled + '-' * (bar_length - filled)
    print(f"\r[{bar}] Processing file {current}/{total} ({percentage:.1f}%)", end='', flush=True)


def main():
    parser = argparse.ArgumentParser(
        description='Organize files into categorized folders based on file extensions',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python organize_files.py --dry-run
  python organize_files.py --recursive
  python organize_files.py --date-based
  python organize_files.py --min-size 1024 --max-size 10485760
  python organize_files.py --undo organization_log.json
        """
    )
    
    parser.add_argument(
        '--directory',
        '-d',
        type=str,
        default=expanduser('~/Desktop'),
        help='Directory to organize (default: ~/Desktop)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview changes without actually moving files'
    )
    
    parser.add_argument(
        '--recursive',
        '-r',
        action='store_true',
        help='Organize files in subdirectories too'
    )
    
    parser.add_argument(
        '--date-based',
        action='store_true',
        help='Create subfolders by year/month (e.g., Images/2024/October/)'
    )
    
    parser.add_argument(
        '--min-size',
        type=int,
        help='Only organize files larger than this size (in bytes)'
    )
    
    parser.add_argument(
        '--max-size',
        type=int,
        help='Only organize files smaller than this size (in bytes)'
    )
    
    parser.add_argument(
        '--log-file',
        type=str,
        default='organization_log.txt',
        help='Log file name (default: organization_log.txt)'
    )
    
    parser.add_argument(
        '--undo',
        type=str,
        help='Undo organization using log file (provide path to .json log file)'
    )
    
    args = parser.parse_args()
    
    # Handle undo
    if args.undo:
        organizer = FileOrganizer(args.directory)
        organizer.undo(args.undo)
        return
    
    # Create organizer
    organizer = FileOrganizer(
        target_dir=args.directory,
        dry_run=args.dry_run,
        recursive=args.recursive,
        date_based=args.date_based,
        min_size=args.min_size,
        max_size=args.max_size,
        log_file=args.log_file
    )
    
    # Print configuration
    print(f"📁 Target directory: {organizer.target_dir}")
    print(f"   Dry-run: {args.dry_run}")
    print(f"   Recursive: {args.recursive}")
    print(f"   Date-based: {args.date_based}")
    if args.min_size or args.max_size:
        size_filter = []
        if args.min_size:
            size_filter.append(f"min: {args.min_size} bytes")
        if args.max_size:
            size_filter.append(f"max: {args.max_size} bytes")
        print(f"   Size filter: {', '.join(size_filter)}")
    print()
    
    # Organize files
    organizer.organize(progress_callback=print_progress)


if __name__ == '__main__':
    main()

