#!/bin/bash
# Email Agent Sync Script - runs daily via cron or launchd

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

cd "$SCRIPT_DIR"

python3 << 'EOF'
import sys
sys.path.insert(0,'src')
from agent import EmailAgent
agent = EmailAgent()
agent.run_once()
EOF
