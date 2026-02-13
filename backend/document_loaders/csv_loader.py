from typing import List
import pandas as pd
from langchain.schema import Document


def process_csv(file_path: str, chunk_size: int = 50, max_chunk_length: int = 8000) -> List[Document]:
    """
    Process CSV file efficiently by batching rows into chunks
    
    Args:
        file_path: Path to the CSV file
        chunk_size: Number of rows to combine into one document
        max_chunk_length: Maximum character length for a single chunk
    
    Returns:
        List of Document objects with proper text content
    """
    try:
        # Read CSV with optimizations
        df = pd.read_csv(
            file_path,
            engine='c',
            low_memory=False,
            na_filter=True
        )
        
        # Handle empty CSV
        if df.empty:
            return []
        
        # Clean the dataframe
        df = df.dropna(how='all')
        df = df.fillna('')
        
        # Get basic info about the CSV
        total_rows = len(df)
        columns = df.columns.tolist()
        
        documents = []
        
        # Create a summary document with CSV metadata
        summary_content = _create_summary(file_path, total_rows, columns, df)
        
        summary_metadata = {
            "source": str(file_path),
            "type": "csv_summary",
            "row_start": 0,
            "row_end": total_rows,
            "total_rows": total_rows,
            "columns_count": len(columns)
        }
        summary_doc = Document(
            page_content=summary_content,
            metadata=summary_metadata
        )
        documents.append(summary_doc)
        
        # Process data in chunks
        for chunk_start in range(0, total_rows, chunk_size):
            chunk_end = min(chunk_start + chunk_size, total_rows)
            chunk_df = df.iloc[chunk_start:chunk_end]
            
            # Create content for this chunk
            content = _create_chunk_content(chunk_df, chunk_start, columns)
            
            # If content is too long, split it further
            if len(content) > max_chunk_length:
                sub_documents = _split_large_chunk(
                    chunk_df, chunk_start, columns, max_chunk_length, file_path
                )
                documents.extend(sub_documents)
            else:
                doc = Document(
                    page_content=content,
                    metadata={
                        "source": str(file_path),
                        "type": "csv_chunk",
                        "row_start": chunk_start,
                        "row_end": chunk_end - 1,
                        "chunk_size": len(chunk_df),
                        "columns_count": len(columns)
                    }
                )
                documents.append(doc)
        
        return documents
        
    except Exception as e:
        print(f"Error processing CSV: {str(e)}")
        import traceback
        traceback.print_exc()
        error_doc = Document(
            page_content=f"Error processing CSV file: {str(e)}",
            metadata={
                "source": str(file_path),
                "type": "csv_error",
                "error_message": str(e)
            }
        )
        return [error_doc]


def _create_summary(file_path: str, total_rows, columns: List[str], df: pd.DataFrame) -> str:
    """Create a comprehensive summary of the CSV"""
    # Ensure total_rows is converted to string if it's not already
    total_rows_str = str(total_rows) if total_rows else "unknown"
    
    summary_parts = [
        "CSV FILE SUMMARY",
        "=" * 80,
        f"File: {file_path}",
        f"Total Rows: {total_rows_str}",
        f"Total Columns: {len(columns)}",
        f"Column Names: {', '.join(columns)}",
        "",
        "COLUMN INFORMATION:",
        "-" * 80
    ]
    
    # Add column details
    for col in columns:
        dtype = str(df[col].dtype)
        non_null = df[col].count()
        null_count = df[col].isna().sum()
        unique = df[col].nunique()
        
        summary_parts.append(
            f"{col}: Type={dtype}, Non-null={non_null}, Null={null_count}, Unique={unique}"
        )
        
        # Add sample values for categorical columns
        if unique <= 10 and dtype == 'object':
            samples = df[col].dropna().unique()[:5]
            summary_parts.append(f"  Sample values: {', '.join(str(s) for s in samples)}")
    
    summary_parts.extend(["", "SAMPLE DATA (First 5 rows):", "-" * 80])
    
    # Add sample rows
    for idx, (_, row) in enumerate(df.head(5).iterrows()):
        row_text = " | ".join([f"{col}={row[col]}" for col in columns])
        summary_parts.append(f"Row {idx + 1}: {row_text}")
    
    return "\n".join(summary_parts)


def _create_chunk_content(chunk_df: pd.DataFrame, start_row: int, columns: List[str]) -> str:
    """Create well-formatted content for a chunk of rows"""
    content_parts = [
        f"CSV DATA: Rows {start_row + 1} to {start_row + len(chunk_df)}",
        "=" * 80,
        f"Columns: {', '.join(columns)}",
        "-" * 80,
        ""
    ]
    
    # Add each row as structured text
    for idx, (_, row) in enumerate(chunk_df.iterrows()):
        row_num = start_row + idx + 1
        row_parts = []
        
        for col in columns:
            value = str(row[col]).strip() if pd.notna(row[col]) else "N/A"
            row_parts.append(f"{col}: {value}")
        
        content_parts.append(f"Row {row_num}:")
        content_parts.append("  " + " | ".join(row_parts))
        content_parts.append("")
    
    return "\n".join(content_parts)


def _split_large_chunk(chunk_df: pd.DataFrame, start_row: int, columns: List[str],
                      max_length: int, file_path: str) -> List[Document]:
    """Split a large chunk into smaller documents"""
    documents = []
    
    # Calculate how many rows fit in max_length
    sample_row = " | ".join([f"{col}: value" for col in columns])
    chars_per_row = len(sample_row) + 50  # Add overhead for formatting
    rows_per_sub_chunk = max(1, max_length // chars_per_row)
    
    for sub_start in range(0, len(chunk_df), rows_per_sub_chunk):
        sub_end = min(sub_start + rows_per_sub_chunk, len(chunk_df))
        sub_chunk = chunk_df.iloc[sub_start:sub_end]
        
        content = _create_chunk_content(sub_chunk, start_row + sub_start, columns)
        
        doc = Document(
            page_content=content,
            metadata={
                "source": str(file_path),
                "type": "csv_chunk",
                "row_start": start_row + sub_start,
                "row_end": start_row + sub_end - 1,
                "chunk_size": len(sub_chunk),
                "columns_count": len(columns)
            }
        )
        documents.append(doc)
    
    return documents


def process_csv_streaming(file_path: str, chunk_size: int = 500) -> List[Document]:
    """
    Streaming approach for very large CSVs
    Processes the CSV in chunks without loading the entire file into memory
    """
    documents = []
    
    try:
        # Get basic info first
        sample_df = pd.read_csv(file_path, nrows=5)
        columns = sample_df.columns.tolist()
        
        # Create summary with sample data
        summary_content = _create_summary(file_path, "unknown (streaming mode)", columns, sample_df)
        
        summary_doc = Document(
            page_content=summary_content,
            metadata={
                "source": str(file_path),
                "type": "csv_summary_streaming",
                "columns_count": len(columns)
            }
        )
        documents.append(summary_doc)
        
        # Process file in chunks
        chunk_num = 0
        for chunk_df in pd.read_csv(file_path, chunksize=chunk_size):
            # Clean chunk
            chunk_df = chunk_df.dropna(how='all').fillna('')
            
            if not chunk_df.empty:
                start_row = chunk_num * chunk_size
                content = _create_chunk_content(chunk_df, start_row, columns)
                
                doc = Document(
                    page_content=content,
                    metadata={
                        "source": file_path,
                        "type": "csv_chunk_streaming",
                        "row_start": start_row,
                        "row_end": start_row + len(chunk_df) - 1,
                        "chunk_number": chunk_num,
                        "chunk_size": len(chunk_df),
                        "columns_count": len(columns)
                    }
                )
                doc.metadata = filter_complex_metadata(doc.metadata)
                documents.append(doc)
            
            chunk_num += 1
        
        return documents
        
    except Exception as e:
        print(f"Error processing CSV in streaming mode: {str(e)}")
        error_doc = Document(
            page_content=f"Error processing CSV file in streaming mode: {str(e)}",
            metadata={
                "source": str(file_path),
                "type": "csv_error_streaming"
            }
        )
        return [error_doc]