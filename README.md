# Keystroke Logger

A Python application that logs keystrokes in a circular buffer and detects typing pauses. When you pause typing for a configurable amount of time, it logs the buffer contents and automatically deletes and retypes your text with spell checking.

## Features

- **Hybrid Buffer System**: Uses Redis for persistent storage with automatic fallback to local buffer
- **Circular Buffer**: Stores keystrokes in a configurable-size buffer
- **Pause Detection**: Automatically detects when you stop typing
- **Auto-Retype**: Deletes and retypes your text after each pause
- **Spell Checking**: Automatically corrects misspelled words before retyping
- **Configurable Timing**: Adjustable pause threshold
- **Thread-Safe**: Uses proper locking for concurrent access
- **Graceful Shutdown**: Handles interrupts properly
- **Logging**: Saves keystrokes to both file and console

## Buffer System

The application uses a hybrid buffer system that provides the best of both worlds:

### Redis Buffer (Recommended)
- **Persistent Storage**: Keystrokes are stored in Redis, so you never lose data
- **No Buffer Overflow**: Unlike circular buffers, Redis stores all keystrokes in the current session
- **Session Management**: Each typing session is tracked separately
- **Automatic Cleanup**: Expired sessions are automatically cleaned up

### Local Buffer (Fallback)
- **No Dependencies**: Works without Redis installed
- **Fast Performance**: In-memory storage for quick access
- **Automatic Fallback**: If Redis is unavailable, automatically switches to local buffer

## Setup

1. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   ```

2. **Activate the virtual environment:**
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the application:**
   ```bash
   cp config.env.example .env
   # Edit .env file with your preferred settings
   ```

### Optional: Redis Setup

For the best experience, install Redis:

**macOS (using Homebrew):**
```bash
brew install redis
brew services start redis
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server
```

**Windows:**
Download from [Redis for Windows](https://github.com/microsoftarchive/redis/releases)

## Usage

### Basic Usage

Run the application:
```bash
python main.py
```

The application will:
- Start listening for keystrokes
- Store them in the buffer (Redis or local)
- Log the buffer contents when you pause typing
- **Automatically delete and retype your text with spell corrections**
- Continue monitoring until you press Ctrl+C

### Configuration

Create a `.env` file with these options:

```bash
# Maximum number of keystrokes to store in the local buffer (fallback)
BUFFER_SIZE=100

# Time in seconds to wait before considering it a typing pause
PAUSE_THRESHOLD=2.0

# Whether to automatically delete and retype sentences after each pause
AUTO_RETYPE=True

# Whether to enable spell checking and auto-correction
ENABLE_SPELL_CHECK=True

# Language for spell checking (e.g., 'en', 'es', 'fr', 'de')
SPELL_CHECK_LANGUAGE=en

# Whether to use Redis for buffer storage (falls back to local if unavailable)
USE_REDIS=True

# Redis server configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Optional: Enable debug logging
DEBUG=False
```

### Example Output

```
=== Keystroke Logger ===
Buffer size: 100
Pause threshold: 2.0 seconds
Auto-retype: True
Spell check: True
Spell check language: en
Use Redis: True
Redis host: localhost:6379
Redis database: 0
Press Ctrl+C to stop
=========================
✅ Spell checker initialized successfully
Using Redis buffer
Logged keystrokes: Hello world this is a test
Starting auto-retype: Hello world this is a test
Auto-retype completed
```

## Testing

### Test the Buffer System

```bash
python test_redis_buffer.py
```

This will test both Redis and local buffer functionality.

### Test Spell Checking

```bash
python test_spellchecker.py
```

### Test Deletion Logic

```bash
python test_deletion_fix.py
```

## Development

- **Format code:** `black .`
- **Lint code:** `flake8 .`
- **Type checking:** `mypy .`
- **Run tests:** `pytest`

## Project Structure

```
.
├── main.py                 # Main application entry point
├── keystroke_logger.py     # Core keystroke logging functionality
├── redis_buffer.py         # Redis and hybrid buffer implementations
├── text_spellchecker.py    # Spell checking functionality
├── requirements.txt        # Python dependencies
├── config.env.example      # Example configuration file
├── README.md              # This file
├── keystrokes.log         # Log file (created when running)
├── test_redis_buffer.py   # Buffer system tests
├── test_spellchecker.py   # Spell checker tests
├── test_deletion_fix.py   # Deletion logic tests
└── venv/                  # Virtual environment (created after setup)
```

## Buffer System Benefits

### Why Redis is Better Than Circular Buffers

1. **No Data Loss**: Circular buffers drop old data when full, Redis keeps everything
2. **Session Persistence**: Your typing session survives application restarts
3. **Better Memory Management**: Redis handles memory efficiently
4. **Scalability**: Can handle much larger amounts of data
5. **Reliability**: Data is persisted to disk, not just in memory

### Automatic Fallback

If Redis is not available, the application automatically falls back to a local buffer, ensuring it always works regardless of your setup.

## Security Note

⚠️ **Important**: This application logs all keystrokes, including sensitive information like passwords. Use responsibly and ensure the log files are properly secured.

## Permissions

On macOS, you may need to grant accessibility permissions to your terminal application:
1. Go to System Preferences > Security & Privacy > Privacy > Accessibility
2. Add your terminal application (Terminal, iTerm2, etc.)
3. Enable the checkbox for the application

## Troubleshooting

- **No keystrokes detected**: Check if your terminal has accessibility permissions
- **Permission denied**: Run with appropriate permissions or check file permissions
- **Import errors**: Ensure all dependencies are installed in the virtual environment
- **Auto-retype not working**: Make sure accessibility permissions are granted for keyboard control
- **Redis connection failed**: The application will automatically fall back to local buffer
- **Buffer overflow issues**: Consider using Redis for unlimited buffer storage 