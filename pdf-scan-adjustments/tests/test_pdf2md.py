from click.testing import CliRunner
from pdf_scan_adjustments.pdf2md import process
import pathlib

def test_pdf2md_cli_text(mocker, tmp_path):
    # Mock is_pdf_scanned to return False (text PDF)
    mocker.patch('pdf_scan_adjustments.pdf2md.is_pdf_scanned', return_value=False)
    # Mock pymupdf4llm.to_markdown
    mock_to_md = mocker.patch('pymupdf4llm.to_markdown', return_value="# Mocked Markdown Content")
    # Mock restore_hyphens to just return the text
    mocker.patch('pdf_scan_adjustments.pdf2md.restore_hyphens', side_effect=lambda x, y: x)
    
    # Create a dummy PDF file
    input_file = tmp_path / "test.pdf"
    input_file.write_bytes(b"%PDF-1.4 mock content")
    
    runner = CliRunner()
    result = runner.invoke(process, [str(input_file)])
    
    assert result.exit_code == 0
    
    # Check if the output file was created with .md extension
    output_file = tmp_path / "test.md"
    assert output_file.exists()
    assert output_file.read_text() == "# Mocked Markdown Content"
    
    # Verify mock was called with correct input
    mock_to_md.assert_called_once_with(str(input_file), show_progress=True)

def test_pdf2md_cli_scanned(mocker, tmp_path):
    # Mock is_pdf_scanned to return True (scanned PDF)
    mocker.patch('pdf_scan_adjustments.pdf2md.is_pdf_scanned', return_value=True)
    # Mock ocrmypdf.ocr
    mock_ocr = mocker.patch('ocrmypdf.ocr')
    # Mock pymupdf4llm.to_markdown
    mock_to_md = mocker.patch('pymupdf4llm.to_markdown', return_value="# Mocked OCR Content")
    # Mock restore_hyphens to just return the text
    mocker.patch('pdf_scan_adjustments.pdf2md.restore_hyphens', side_effect=lambda x, y: x)
    
    # Create a dummy PDF file
    input_file = tmp_path / "scanned.pdf"
    input_file.write_bytes(b"%PDF-1.4 mock scanned")
    
    runner = CliRunner()
    result = runner.invoke(process, [str(input_file)])
    
    assert result.exit_code == 0
    
    # Check if the output file was created
    output_file = tmp_path / "scanned.md"
    assert output_file.exists()
    assert output_file.read_text() == "# Mocked OCR Content"
    
    # Verify OCR was called
    assert mock_ocr.called
    # The first argument should be the input file
    assert mock_ocr.call_args[0][0] == str(input_file)
    
    # Verify to_markdown was called with the temp file
    assert mock_to_md.called
