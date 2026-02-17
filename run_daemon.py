#!/usr/bin/env python3
"""
Email Agent Daemon Runner

Runs the email sync agent continuously with automatic daily triggers.
"""

import sys
import os
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / 'src'))

from agent import EmailAgent

if __name__ == '__main__':
    print("Starting Email Agent Daemon...")
    print("=" * 60)
    print("The agent will sync emails every 24 hours.")
    print("Press Ctrl+C to stop.\n")
    
    agent = EmailAgent()
    agent.start(daemon=False)
