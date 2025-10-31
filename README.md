# 🗂️ Desktop Organizer

A Python toolset for creating realistic file messes and organizing them automatically by file type, perfect for demonstrations and desktop cleanup.

## 📋 Features

### File Generator (`create_mess.py`)
Creates a realistic mess of files with:
- **Multiple file types**: Images, Documents, Videos, Audio, Archives, Code, Executables, and more
- **Realistic or random naming**: Choose between realistic names (e.g., `Screenshot_2024_10_15.png`) or random names (e.g., `xK9mP2nQ.jpg`)
- **Customizable**: Control number of files, file sizes, and subdirectory creation
- **Progress tracking**: Real-time progress bar and summary statistics

### File Organizer (`organize_files.py`)
Organizes files into categorized folders with:
- **Smart categorization**: Automatically sorts files by extension into logical categories
- **Safety features**: Skips system files, handles duplicates, dry-run mode
- **Advanced options**: Date-based organization, size filtering, recursive mode, undo functionality
- **Detailed logging**: Creates logs for tracking and reversing operations

## 🚀 Quick Start

### Installation

No dependencies required! Uses only Python standard library.

```bash
git clone <your-repo-url>
cd desktop_organizer
```

### Basic Usage

**Step 1: Create a mess**
```bash
python create_mess.py --files 200 --realistic-names
```

**Step 2: Organize it**
```bash
# Preview what will happen (dry-run)
python organize_files.py --dry-run

# Actually organize
python organize_files.py
```

## 📖 Detailed Usage

### `create_mess.py` - File Generator

Create realistic file messes on your Desktop (default location).

```bash
python create_mess.py [OPTIONS]
```

**Options:**
- `--files N` - Number of files to create (default: 200)
- `--realistic-names` - Use realistic names like `Screenshot_2024_10_15.png`
- `--random-names` - Use random names like `xK9mP2nQ.jpg`
- `--with-subdirs` - Create some files in subdirectories (makes it messier!)
- `--file-size BYTES` - Size of file content in bytes (default: 0 = empty files)
- `--output PATH` - Output directory (default: ~/Desktop)

**Examples:**
```bash
# Create 200 files with realistic names on Desktop
python create_mess.py --files 200 --realistic-names

# Create 100 random files in subdirectories
python create_mess.py --files 100 --random-names --with-subdirs

# Create 50 files with 1KB content each
python create_mess.py --files 50 --file-size 1024

# Create files in a specific folder
python create_mess.py --output test_folder --files 150
```

### `organize_files.py` - File Organizer

Organize files into categorized folders.

```bash
python organize_files.py [OPTIONS]
```

**Options:**
- `--directory PATH` / `-d PATH` - Directory to organize (default: ~/Desktop)
- `--dry-run` - Preview changes without actually moving files
- `--recursive` / `-r` - Organize files in subdirectories too
- `--date-based` - Create subfolders by year/month (e.g., `Images/2024/October/`)
- `--min-size BYTES` - Only organize files larger than this size
- `--max-size BYTES` - Only organize files smaller than this size
- `--log-file NAME` - Log file name (default: `organization_log.txt`)
- `--undo LOG_FILE` - Undo organization using log file

**Examples:**
```bash
# Preview what will happen
python organize_files.py --dry-run

# Organize Desktop
python organize_files.py

# Organize with date-based folders (great for photos!)
python organize_files.py --date-based

# Organize files in subdirectories recursively
python organize_files.py --recursive

# Only organize files between 1KB and 10MB
python organize_files.py --min-size 1024 --max-size 10485760

# Undo previous organization
python organize_files.py --undo organization_log.json
```

## 📁 File Categories

Files are organized into these categories:

- **Images**: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.svg`, `.webp`, `.ico`, `.tiff`, `.heic`
- **Documents**: `.pdf`, `.docx`, `.doc`, `.txt`, `.xlsx`, `.xls`, `.pptx`, `.ppt`, `.csv`, `.rtf`
- **Videos**: `.mp4`, `.mov`, `.avi`, `.mkv`, `.flv`, `.wmv`, `.webm`, `.m4v`, `.3gp`
- **Audio**: `.mp3`, `.wav`, `.flac`, `.m4a`, `.aac`, `.ogg`, `.wma`, `.opus`
- **Archives**: `.zip`, `.rar`, `.tar`, `.gz`, `.7z`, `.bz2`, `.xz`, `.dmg`
- **Code**: `.py`, `.js`, `.html`, `.css`, `.java`, `.cpp`, `.json`, `.xml`, `.ts`, `.tsx`, `.jsx`, `.php`, `.rb`
- **Executables**: `.exe`, `.dmg`, `.sh`, `.bat`, `.app`, `.deb`, `.rpm`, `.pkg`
- **Others**: Everything else

## 🎬 Perfect for Videos & Demos

These scripts are designed with content creators in mind:

1. **Before filming**: Run `create_mess.py` with 150-200 files
2. **During filming**: 
   - Show the chaos on Desktop
   - Run `organize_files.py` with progress counter visible
   - Show the organized result
3. **Visual elements**: 
   - Real-time file count
   - Progress bars
   - Timer
   - Final statistics

## 📝 Log Files

The organizer creates detailed logs:
- `organization_log.txt` - Human-readable log
- `organization_log.json` - JSON format for undo functionality

Use `--undo` with the JSON file to reverse organization:
```bash
python organize_files.py --undo organization_log.json
```

## ⚙️ Safety Features

- **System file protection**: Automatically skips `.DS_Store`, `Thumbs.db`, hidden files
- **Script protection**: Never moves the script itself
- **Duplicate handling**: Automatically renames duplicates (e.g., `file(1).pdf`, `file(2).pdf`)
- **Dry-run mode**: Preview all changes before making them
- **Undo support**: Reverse organization using log files

## 📊 Example Output

```
🚀 Creating 200 files in: ~/Desktop
   - Naming: Realistic
   - Subdirectories: No
   - File size: 0 bytes

Creating files...
[========================================] 200/200 (100.0%)

✅ Successfully created 200 files!

📊 File type breakdown:
   - Images: 45 files
   - Documents: 67 files
   - Videos: 23 files
   - Audio: 18 files
   - Code: 12 files
   - Others: 35 files
```

```
✅ COMPLETED: organized 200 file(s) in 2.34 seconds

📊 Summary by category:
   Images          :   45 files [█████████░░░░░░░░░░░] 22.50%
   Documents       :   67 files [██████████████░░░░░░] 33.50%
   Videos          :   23 files [█████░░░░░░░░░░░░░░░] 11.50%
   Audio           :   18 files [████░░░░░░░░░░░░░░░]  9.00%
   Code            :   12 files [███░░░░░░░░░░░░░░░░░]  6.00%
   Others          :   35 files [███████░░░░░░░░░░░░░] 17.50%
```

## 🛠️ Requirements

- Python 3.6+ (uses only standard library - no dependencies!)

## 📄 License

MIT License - feel free to use and modify for your projects!

## 🤝 Contributing

Contributions welcome! Feel free to:
- Add more file types
- Improve naming algorithms
- Add new organization features
- Fix bugs or improve documentation

## 📧 Contact

For questions or suggestions, open an issue on GitHub.

---

**Happy organizing! 🎉**

