#!/usr/bin/env python3
"""
PDF to Markdown Converter
Converts PDF files to Markdown format, extracting text, images, tables, and code blocks.
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import List, Tuple
import fitz  # PyMuPDF
from PIL import Image
import io
import os


def setup_logging():
    """Setup logging to file in HOME_DIR/logs directory."""
    home_dir = Path.home()
    log_dir = home_dir / "logs"
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / "pdf_to_markdown.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)


def extract_images_with_positions(page, page_num: int, pdf_path: Path, logger):
    """
    Extract images from a PDF page with their positions and save them.
    
    Args:
        page: PyMuPDF page object
        page_num: Page number
        pdf_path: Path to the PDF file
        logger: Logger instance
        
    Returns:
        Dictionary mapping y-position to image markdown references
    """
    image_dict = {}
    image_list = page.get_images(full=True)
    
    if not image_list:
        return image_dict
    
    logger.info(f"Found {len(image_list)} images on page {page_num}")
    
    for img_index, img in enumerate(image_list, start=1):
        try:
            xref = img[0]
            
            # Get image position on page
            image_rects = page.get_image_rects(xref)
            if image_rects:
                # Use the first rectangle's y0 position (top of image)
                y_position = image_rects[0].y0
            else:
                # Fallback to end of page if position unknown
                y_position = float('inf')
            
            base_image = page.parent.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            
            # Create image filename
            base_name = pdf_path.stem
            image_filename = f"{base_name}_image{page_num}_{img_index}.{image_ext}"
            image_path = pdf_path.parent / image_filename
            
            # Save image
            with open(image_path, "wb") as img_file:
                img_file.write(image_bytes)
            
            logger.info(f"Saved image: {image_filename} at position y={y_position:.2f}")
            
            # Store markdown reference with position
            markdown_ref = f"\n![Image {page_num}-{img_index}]({image_filename})\n"
            image_dict[y_position] = markdown_ref
            
        except Exception as e:
            logger.error(f"Error extracting image {img_index} from page {page_num}: {e}")
    
    return image_dict


def detect_code_blocks(text: str) -> str:
    """
    Detect potential code blocks in text and format them as markdown code blocks.
    Uses conservative detection to avoid false positives.
    
    Args:
        text: Input text
        
    Returns:
        Text with code blocks formatted
    """
    lines = text.split('\n')
    result = []
    in_code_block = False
    code_block_lines = []
    
    # More specific code indicators that are less likely to appear in normal text
    strong_code_indicators = [
        'def ', 'class ', 'import ', 'from ', 'function ', 
        '#include', 'public class', 'private class', 'void ', 
        'const ', 'var ', 'let ', 'return;', '=>', 
        'if (', 'for (', 'while (', '} else', '};'
    ]
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Check if this looks like code
        has_strong_indicator = any(indicator in line for indicator in strong_code_indicators)
        has_semicolon_end = line.rstrip().endswith(';')
        has_curly_braces = '{' in line or '}' in line
        is_very_indented = line.startswith('        ')  # 8+ spaces
        
        # Only treat as code if we have strong evidence
        is_code_line = (
            (has_strong_indicator and (has_semicolon_end or has_curly_braces)) or
            (is_very_indented and has_strong_indicator)
        )
        
        if is_code_line:
            if not in_code_block:
                in_code_block = True
                code_block_lines = []
            code_block_lines.append(line)
        else:
            if in_code_block:
                # End the code block
                if len(code_block_lines) >= 2:  # Only create block if 2+ lines
                    result.append('```')
                    result.extend(code_block_lines)
                    result.append('```')
                else:
                    # False alarm, just add as normal text
                    result.extend(code_block_lines)
                in_code_block = False
                code_block_lines = []
            
            result.append(line)
        
        i += 1
    
    # Handle remaining code block
    if in_code_block and code_block_lines:
        if len(code_block_lines) >= 2:
            result.append('```')
            result.extend(code_block_lines)
            result.append('```')
        else:
            result.extend(code_block_lines)
    
    return '\n'.join(result)


def extract_tables(page) -> List[str]:
    """
    Extract tables from a PDF page.
    
    Args:
        page: PyMuPDF page object
        
    Returns:
        List of markdown formatted tables
    """
    tables = []
    
    # PyMuPDF doesn't have built-in table detection
    # This is a simplified approach - for better table detection, consider using tabula-py
    # For now, we'll rely on text extraction and manual formatting
    
    return tables


def pdf_to_markdown(pdf_path: Path, logger) -> str:
    """
    Convert a PDF file to Markdown format.
    
    Args:
        pdf_path: Path to the PDF file
        logger: Logger instance
        
    Returns:
        Markdown formatted text
    """
    logger.info(f"Processing PDF: {pdf_path}")
    
    try:
        doc = fitz.open(pdf_path)
        markdown_content = []
        
        # Add title
        markdown_content.append(f"# {pdf_path.stem}\n")
        
        # Process each page
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            logger.info(f"Processing page {page_num + 1}/{len(doc)}")
            
            # Add page header for multi-page documents
            if len(doc) > 1:
                markdown_content.append(f"\n## Pagina {page_num + 1}\n")
            
            # Extract images with their positions
            image_positions = extract_images_with_positions(page, page_num + 1, pdf_path, logger)
            
            # Extract text blocks with positions
            text_blocks = page.get_text("blocks")  # Returns blocks with position info
            
            # Combine text and images based on vertical position
            content_items = []
            
            # Add text blocks
            for block in text_blocks:
                x0, y0, x1, y1, text, block_no, block_type = block
                if block_type == 0:  # Text block
                    text = text.strip()
                    if text:
                        content_items.append((y0, 'text', text))
            
            # Add images
            for y_pos, img_markdown in image_positions.items():
                content_items.append((y_pos, 'image', img_markdown))
            
            # Sort by vertical position
            content_items.sort(key=lambda x: x[0])
            
            # Build markdown from sorted content
            for _, content_type, content in content_items:
                if content_type == 'text':
                    # Detect and format code blocks
                    formatted_text = detect_code_blocks(content)
                    markdown_content.append(formatted_text)
                    markdown_content.append("\n")
                elif content_type == 'image':
                    markdown_content.append(content)
        
        doc.close()
        
        markdown_text = "\n".join(markdown_content)
        logger.info(f"Successfully converted {pdf_path}")
        
        return markdown_text
        
    except Exception as e:
        logger.error(f"Error processing {pdf_path}: {e}")
        raise


def save_markdown(markdown_content: str, output_path: Path, logger):
    """
    Save markdown content to a file.
    
    Args:
        markdown_content: Markdown text
        output_path: Output file path
        logger: Logger instance
    """
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        logger.info(f"Saved markdown to: {output_path}")
    except Exception as e:
        logger.error(f"Error saving markdown to {output_path}: {e}")
        raise


def process_single_file(pdf_path: Path, logger) -> bool:
    """
    Process a single PDF file.
    
    Args:
        pdf_path: Path to the PDF file
        logger: Logger instance
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Convert to markdown
        markdown_content = pdf_to_markdown(pdf_path, logger)
        
        # Create output path (same name, .md extension)
        output_path = pdf_path.with_suffix('.md')
        
        # Save markdown
        save_markdown(markdown_content, output_path, logger)
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to process {pdf_path}: {e}")
        return False


def process_directory(directory_path: Path, logger) -> Tuple[int, int]:
    """
    Process all PDF files in a directory.
    
    Args:
        directory_path: Path to the directory
        logger: Logger instance
        
    Returns:
        Tuple of (successful_count, failed_count)
    """
    pdf_files = list(directory_path.glob("*.pdf"))
    
    if not pdf_files:
        logger.warning(f"No PDF files found in {directory_path}")
        return 0, 0
    
    logger.info(f"Found {len(pdf_files)} PDF files to process")
    
    successful = 0
    failed = 0
    
    for pdf_file in pdf_files:
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing: {pdf_file.name}")
        logger.info(f"{'='*60}")
        
        if process_single_file(pdf_file, logger):
            successful += 1
        else:
            failed += 1
    
    return successful, failed


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description='Convert PDF files to Markdown format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert a single PDF file
  python pdf_to_markdown.py /path/to/file.pdf
  
  # Convert all PDFs in a directory
  python pdf_to_markdown.py --directory /path/to/pdfs
  
  # Convert all PDFs in current directory
  python pdf_to_markdown.py --directory .
        """
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('file', nargs='?', type=str, help='Path to a single PDF file')
    group.add_argument('-d', '--directory', type=str, help='Path to directory containing PDF files')
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging()
    
    logger.info("="*60)
    logger.info("PDF to Markdown Converter Started")
    logger.info("="*60)
    
    try:
        if args.file:
            # Process single file
            pdf_path = Path(args.file).resolve()
            
            if not pdf_path.exists():
                logger.error(f"File not found: {pdf_path}")
                sys.exit(1)
            
            if not pdf_path.suffix.lower() == '.pdf':
                logger.error(f"File is not a PDF: {pdf_path}")
                sys.exit(1)
            
            success = process_single_file(pdf_path, logger)
            
            if success:
                logger.info("\n✓ Conversion completed successfully!")
                sys.exit(0)
            else:
                logger.error("\n✗ Conversion failed!")
                sys.exit(1)
        
        elif args.directory:
            # Process directory
            dir_path = Path(args.directory).resolve()
            
            if not dir_path.exists():
                logger.error(f"Directory not found: {dir_path}")
                sys.exit(1)
            
            if not dir_path.is_dir():
                logger.error(f"Path is not a directory: {dir_path}")
                sys.exit(1)
            
            successful, failed = process_directory(dir_path, logger)
            
            logger.info("\n" + "="*60)
            logger.info("SUMMARY")
            logger.info("="*60)
            logger.info(f"Total files processed: {successful + failed}")
            logger.info(f"Successful: {successful}")
            logger.info(f"Failed: {failed}")
            
            if failed > 0:
                sys.exit(1)
            else:
                sys.exit(0)
    
    except KeyboardInterrupt:
        logger.info("\n\nConversion cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n\nUnexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
