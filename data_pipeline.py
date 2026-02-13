"""
Data pipeline for processing lead CSVs with memory-efficient generators.
Handles large datasets without loading everything into memory.
"""
import csv
import logging
from typing import Generator, Iterator, List
from pathlib import Path

from models import LeadInput, LeadOutput, EmailExtractionResult


class LeadDataPipeline:
    """
    Memory-efficient CSV processor using generators.
    Can handle millions of rows without memory issues.
    """
    
    def __init__(self, chunk_size: int = 100):
        self.chunk_size = chunk_size
        self.logger = logging.getLogger(__name__)
    
    def read_leads_generator(self, csv_path: str) -> Generator[LeadInput, None, None]:
        """
        Generator that yields LeadInput objects one at a time.
        Memory efficient - doesn't load entire CSV.
        
        Args:
            csv_path: Path to input CSV file
            
        Yields:
            LeadInput objects validated by Pydantic
        """
        csv_file = Path(csv_path)
        
        if not csv_file.exists():
            self.logger.error(f"CSV file not found: {csv_path}")
            raise FileNotFoundError(f"CSV file not found: {csv_path}")
        
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row_num, row in enumerate(reader, start=2):  # Start at 2 (1 is header)
                try:
                    # Normalize column names (handle case variations)
                    normalized_row = {k.lower().strip().replace(' ', '_'): v 
                                     for k, v in row.items()}
                    
                    lead = LeadInput(
                        business_name=normalized_row.get('business_name', ''),
                        phone=normalized_row.get('phone'),
                        address=normalized_row.get('address'),
                        website=normalized_row.get('website')
                    )
                    
                    yield lead
                    
                except Exception as e:
                    self.logger.warning(f"Skipping invalid row {row_num}: {str(e)}")
                    continue
    
    def read_leads_chunked(
        self,
        csv_path: str
    ) -> Generator[List[LeadInput], None, None]:
        """
        Generator that yields chunks of LeadInput objects.
        Optimized for batch processing.
        
        Args:
            csv_path: Path to input CSV file
            
        Yields:
            Lists of LeadInput objects (chunk_size elements each)
        """
        chunk = []
        
        for lead in self.read_leads_generator(csv_path):
            chunk.append(lead)
            
            if len(chunk) >= self.chunk_size:
                yield chunk
                chunk = []
        
        # Yield remaining items
        if chunk:
            yield chunk
    
    def write_results_streaming(
        self,
        results_iterator: Iterator[LeadOutput],
        output_path: str,
        mode: str = 'w'
    ):
        """
        Write results to CSV as they arrive (streaming).
        Memory efficient - doesn't accumulate results in memory.
        
        Args:
            results_iterator: Iterator yielding LeadOutput objects
            output_path: Path to output CSV file
            mode: File mode ('w' for overwrite, 'a' for append)
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        first_result = True
        rows_written = 0
        
        with open(output_file, mode, encoding='utf-8', newline='') as f:
            writer = None
            
            for result in results_iterator:
                result_dict = result.dict()
                
                # Initialize writer with field names from first result
                if first_result:
                    writer = csv.DictWriter(f, fieldnames=result_dict.keys())
                    if mode == 'w':  # Only write header in write mode
                        writer.writeheader()
                    first_result = False
                
                writer.writerow(result_dict)
                rows_written += 1
                
                # Flush every 10 rows to ensure data is written
                if rows_written % 10 == 0:
                    f.flush()
        
        self.logger.info(f"Wrote {rows_written} results to {output_path}")
    
    def write_results_batch(
        self,
        results: List[LeadOutput],
        output_path: str
    ):
        """
        Write a batch of results to CSV.
        
        Args:
            results: List of LeadOutput objects
            output_path: Path to output CSV file
        """
        if not results:
            self.logger.warning("No results to write")
            return
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8', newline='') as f:
            fieldnames = results[0].dict().keys()
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            for result in results:
                writer.writerow(result.dict())
        
        self.logger.info(f"Wrote {len(results)} results to {output_path}")
    
    def count_rows(self, csv_path: str) -> int:
        """
        Efficiently count rows in CSV without loading into memory.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            Number of data rows (excluding header)
        """
        with open(csv_path, 'r', encoding='utf-8') as f:
            return sum(1 for _ in f) - 1  # Subtract header row
