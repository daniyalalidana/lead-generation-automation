"""
Production-grade lead generation automation system.
Refactored from junior-level code to enterprise scale.

Author: Senior Web Automation Engineer
Environment: Fedora Linux
Optimized for: High-scale concurrent extraction (100+ websites)
"""
import asyncio
import sys
from pathlib import Path

from config import ScraperConfig
from models import LeadInput, LeadOutput
from email_hunter import EmailHunter
from data_pipeline import LeadDataPipeline
from logging_config import setup_logging, ProgressLogger


async def process_leads_concurrent(
    input_csv: str,
    output_csv: str,
    config: ScraperConfig
):
    """
    Main orchestration function - processes leads with full concurrency.
    
    This is the production-grade replacement for the junior-level script.
    Handles hundreds of concurrent requests without crashing.
    
    Args:
        input_csv: Path to input CSV with lead data
        output_csv: Path to output CSV for results
        config: Scraper configuration object
    """
    logger = setup_logging(
        log_level=config.log_level,
        log_file=config.log_file
    )
    
    logger.info("=" * 70)
    logger.info("LEAD GENERATION AUTOMATION - PRODUCTION MODE")
    logger.info("=" * 70)
    logger.info(f"Input:  {input_csv}")
    logger.info(f"Output: {output_csv}")
    logger.info(f"Concurrency: {config.max_concurrent_requests} parallel requests")
    logger.info(f"Mode: {'Generator (memory efficient)' if config.use_generator else 'Batch'}")
    
    # Initialize components
    pipeline = LeadDataPipeline(chunk_size=config.chunk_size)
    
    # Count total rows for progress tracking
    try:
        total_leads = pipeline.count_rows(input_csv)
        logger.info(f"Total leads to process: {total_leads}")
    except FileNotFoundError as e:
        logger.error(str(e))
        return
    
    progress = ProgressLogger(total=total_leads, update_interval=10)
    all_results = []
    
    # Process with async email hunter
    async with EmailHunter(config) as hunter:
        
        if config.use_generator:
            # MEMORY EFFICIENT MODE - Process in chunks
            for chunk in pipeline.read_leads_chunked(input_csv):
                # Prepare batch for concurrent processing
                urls_and_names = [
                    (lead.website, lead.business_name)
                    for lead in chunk if lead.website
                ]
                
                # Extract emails concurrently for entire chunk
                extraction_results = await hunter.extract_emails_batch(urls_and_names)
                
                # Combine input data with extraction results
                for lead, result in zip(chunk, extraction_results):
                    output = LeadOutput.from_input_and_result(lead, result)
                    all_results.append(output)
                    
                    # Track progress
                    progress.log_progress(success=bool(result.emails))
        
        else:
            # BATCH MODE - Load all into memory (only for small datasets)
            all_leads = list(pipeline.read_leads_generator(input_csv))
            
            urls_and_names = [
                (lead.website, lead.business_name)
                for lead in all_leads if lead.website
            ]
            
            logger.info(f"Processing {len(urls_and_names)} leads in batch mode...")
            
            extraction_results = await hunter.extract_emails_batch(urls_and_names)
            
            for lead, result in zip(all_leads, extraction_results):
                output = LeadOutput.from_input_and_result(lead, result)
                all_results.append(output)
                progress.log_progress(success=bool(result.emails))
    
    # Write results
    pipeline.write_results_batch(all_results, output_csv)
    
    # Final statistics
    progress.log_summary()
    
    # Calculate success metrics
    emails_found = sum(1 for r in all_results if r.email not in ["Not Found", "Error"])
    logger.info(f"✓ Emails found: {emails_found}/{total_leads} ({emails_found/total_leads*100:.1f}%)")
    logger.info(f"✓ Results saved to: {output_csv}")


async def process_single_lead(url: str, business_name: str = "Test Business"):
    """
    Utility function to test email extraction on a single URL.
    Useful for debugging and validation.
    
    Example:
        asyncio.run(process_single_lead("https://example.com", "Example Corp"))
    """
    config = ScraperConfig()
    setup_logging(log_level="DEBUG")
    
    async with EmailHunter(config) as hunter:
        result = await hunter.extract_emails(url, business_name)
        
        print("\n" + "=" * 70)
        print(f"Business: {result.business_name}")
        print(f"Website:  {result.website}")
        print(f"Status:   {result.status.value}")
        print(f"Emails:   {result.all_emails}")
        print(f"Pages:    {', '.join(result.pages_checked)}")
        print(f"Time:     {result.extraction_time:.2f}s")
        print("=" * 70)
        
        return result


def main():
    """Entry point for production lead generation."""
    
    # Initialize configuration
    config = ScraperConfig(
        input_csv="dentist_leads_with_sites.csv",
        output_csv="upwork_portfolio_final.csv",
        max_concurrent_requests=50,    # Optimized for Fedora
        timeout=15,
        use_generator=True,            # Memory efficient mode
        log_level="INFO"
    )
    
    # Run async processing
    asyncio.run(process_leads_concurrent(
        input_csv=config.input_csv,
        output_csv=config.output_csv,
        config=config
    ))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Process interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {str(e)}")
        sys.exit(1)
