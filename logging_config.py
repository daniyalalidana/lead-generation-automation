"""
Centralized logging configuration for production monitoring.
Provides both file and console logging with different levels.
"""
import logging
import sys
from pathlib import Path
from datetime import datetime


def setup_logging(
    log_level: str = "INFO",
    log_file: str = "lead_generation.log",
    log_dir: str = "logs"
) -> logging.Logger:
    """
    Configure production-grade logging with file and console handlers.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Log file name
        log_dir: Directory for log files
        
    Returns:
        Configured root logger
    """
    # Create logs directory
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)
    
    # Add timestamp to log file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file_path = log_path / f"{timestamp}_{log_file}"
    
    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # File handler - detailed logs
    file_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler = logging.FileHandler(log_file_path, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)  # Log everything to file
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Console handler - cleaner output
    console_formatter = logging.Formatter(
        '%(levelname)s | %(message)s'
    )
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper()))
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # Suppress noisy third-party loggers
    logging.getLogger('aiohttp').setLevel(logging.WARNING)
    logging.getLogger('asyncio').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    
    logger.info(f"Logging initialized - File: {log_file_path}")
    
    return logger


class ProgressLogger:
    """Helper class for tracking and logging progress during batch processing."""
    
    def __init__(self, total: int, update_interval: int = 10):
        self.total = total
        self.processed = 0
        self.successful = 0
        self.failed = 0
        self.update_interval = update_interval
        self.start_time = datetime.now()
        self.logger = logging.getLogger(__name__)
    
    def log_progress(self, success: bool = True):
        """Log progress and statistics."""
        self.processed += 1
        if success:
            self.successful += 1
        else:
            self.failed += 1
        
        # Log every N items or at completion
        if self.processed % self.update_interval == 0 or self.processed == self.total:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            rate = self.processed / elapsed if elapsed > 0 else 0
            remaining = (self.total - self.processed) / rate if rate > 0 else 0
            
            progress_pct = (self.processed / self.total * 100) if self.total > 0 else 0
            
            self.logger.info(
                f"Progress: {self.processed}/{self.total} ({progress_pct:.1f}%) | "
                f"Success: {self.successful} | Failed: {self.failed} | "
                f"Rate: {rate:.1f}/s | ETA: {remaining:.0f}s"
            )
    
    def log_summary(self):
        """Log final summary statistics."""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        
        self.logger.info("=" * 70)
        self.logger.info("EXTRACTION SUMMARY")
        self.logger.info("=" * 70)
        self.logger.info(f"Total processed: {self.processed}")
        self.logger.info(f"Successful:      {self.successful} ({self.successful/self.processed*100:.1f}%)")
        self.logger.info(f"Failed:          {self.failed} ({self.failed/self.processed*100:.1f}%)")
        self.logger.info(f"Total time:      {elapsed:.1f}s")
        self.logger.info(f"Average rate:    {self.processed/elapsed:.1f} leads/s")
        self.logger.info("=" * 70)
