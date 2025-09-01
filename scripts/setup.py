#!/usr/bin/env python3
"""Setup script for Multi-Agent Conversational Search."""

import asyncio
import logging
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def setup_system():
    """Initialize the system."""
    logger.info("🚀 Setting up Multi-Agent Conversational Search system...")
    
    # Check environment
    try:
        from src.config.settings import settings
        logger.info("✅ Configuration loaded successfully")
    except Exception as e:
        logger.error(f"❌ Configuration error: {e}")
        logger.error("Please check your .env file")
        return False
    
    # Initialize components (mock for now)
    logger.info("📦 Initializing system components...")
    await asyncio.sleep(1)  # Simulate setup time
    
    logger.info("✅ System setup completed successfully!")
    logger.info("🎯 Run 'python scripts/run.py' to start the system")
    
    return True

if __name__ == "__main__":
    success = asyncio.run(setup_system())
    sys.exit(0 if success else 1)
