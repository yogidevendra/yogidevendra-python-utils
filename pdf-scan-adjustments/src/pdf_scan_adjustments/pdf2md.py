import pymupdf4llm
import pymupdf
import click
import pathlib
import ocrmypdf
import tempfile
import os
import re

def is_pdf_scanned(input_file):
    """
    Check if the PDF has a selectable text layer.
    """
    with pymupdf.open(input_file) as doc:
        for page in doc:
            if page.get_text().strip():
                return False
    return True

def restore_hyphens(md_text, pdf_file):
    """
    Identify lines in markdown that correspond to hyphenated lines in the PDF
    and restore the trailing hyphens if they were stripped.
    """
    # This is a heuristic approach. We look for lines in the PDF that end with a hyphen
    # and try to find the corresponding location in the markdown.
    
    hyphenated_words = set()
    with pymupdf.open(pdf_file) as doc:
        for page in doc:
            # We use the text extraction with OCR if it was a scanned PDF, 
            # but since we already have the OCR'd temp file (or text layer), 
            # we just extract the text as it is.
            text = page.get_text()
            # Find words followed by a hyphen and a newline
            matches = re.findall(r'(\w+)-\n', text)
            for m in matches:
                hyphenated_words.add(m)
    
    if not hyphenated_words:
        return md_text
    
    # Escape words for regex and join them
    pattern = r'(\b(?:' + '|'.join(re.escape(w) for m in hyphenated_words for w in [m]) + r'))\n(?!\n)'
    
    # We look for the word at the end of a line (followed by a single newline, not a paragraph break)
    # and restore the hyphen.
    def replace_func(match):
        return match.group(1) + "-\n"
    
    return re.sub(pattern, replace_func, md_text)

@click.command()
@click.argument('input_file', type=click.Path(exists=True))
def process(input_file):
    """
    :param input_file: Input PDF file for conversion to Markdown
    """
    input_path = pathlib.Path(input_file)
    
    if is_pdf_scanned(input_file):
        click.echo(f"Scanned PDF detected. Running OCR on {input_file}...")
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as temp_pdf:
            temp_pdf_path = temp_pdf.name
        
        try:
            # Run OCR with German and English support.
            ocrmypdf.ocr(input_file, temp_pdf_path, language=["deu", "eng"], progress_bar=False, output_type='pdf')
            click.echo("OCR complete. Converting to Markdown...")
            md_text = pymupdf4llm.to_markdown(temp_pdf_path, show_progress=True)
            
            # Post-process to restore missing hyphens
            click.echo("Restoring hyphens...")
            md_text = restore_hyphens(md_text, temp_pdf_path)
            
        except Exception as e:
            click.echo(f"Error during OCR: {e}", err=True)
            return
        finally:
            if os.path.exists(temp_pdf_path):
                os.remove(temp_pdf_path)
    else:
        click.echo(f"Text PDF detected. Converting {input_file} to Markdown...")
        md_text = pymupdf4llm.to_markdown(input_file, show_progress=True)
        # Also attempt hyphen restoration for text PDFs as pymupdf4llm might strip them too
        md_text = restore_hyphens(md_text, input_file)

    output_file = input_path.with_suffix(".md")
    output_file.write_bytes(md_text.encode())
    click.echo(f"Created {output_file}")


if __name__ == '__main__':
    process()
