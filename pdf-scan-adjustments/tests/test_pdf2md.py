from click.testing import CliRunner
from pdf_scan_adjustments.pdf2md import process, join_hyphens
import pathlib
import pymupdf

def test_join_hyphens(mocker):
    # Mock pymupdf.open to return a mock document
    mock_doc = mocker.MagicMock()
    mock_page = mocker.MagicMock()
    # Return text that has hyphenated words: "hyphen-\nated"
    mock_page.get_text.return_value = "This is a hyphen-\nated word in the PDF."
    mock_doc.__iter__.return_value = [mock_page]
    mock_doc.__enter__.return_value = mock_doc
    
    mocker.patch('pymupdf.open', return_value=mock_doc)
    
    md_text = "This is a hyphen\nated word in the markdown."
    # The expected output should have the newline removed: "hyphenated"
    expected_output = "This is a hyphenated word in the markdown."
    
    result = join_hyphens(md_text, "dummy.pdf")
    assert result == expected_output

def test_join_hyphens_multiple(mocker):
    # Mock pymupdf.open
    mock_doc = mocker.MagicMock()
    mock_page = mocker.MagicMock()
    mock_page.get_text.return_value = "First word-\nsecond word-\nthird."
    mock_doc.__iter__.return_value = [mock_page]
    mock_doc.__enter__.return_value = mock_doc
    
    mocker.patch('pymupdf.open', return_value=mock_doc)
    
    md_text = "First word\nsecond word\nthird."
    expected_output = "First wordsecond wordthird."
    
    result = join_hyphens(md_text, "dummy.pdf")
    assert result == expected_output

def test_join_hyphens_no_match(mocker):
    # Mock pymupdf.open
    mock_doc = mocker.MagicMock()
    mock_page = mocker.MagicMock()
    mock_page.get_text.return_value = "No hyphens here."
    mock_doc.__iter__.return_value = [mock_page]
    mock_doc.__enter__.return_value = mock_doc
    
    mocker.patch('pymupdf.open', return_value=mock_doc)
    
    md_text = "No hyphens here."
    result = join_hyphens(md_text, "dummy.pdf")
    assert result == md_text

def test_join_hyphens_paragraph_break(mocker):
    # If there is a double newline (paragraph break), it should NOT be joined
    mock_doc = mocker.MagicMock()
    mock_page = mocker.MagicMock()
    mock_page.get_text.return_value = "hyphen-\nated"
    mock_doc.__iter__.return_value = [mock_page]
    mock_doc.__enter__.return_value = mock_doc
    
    mocker.patch('pymupdf.open', return_value=mock_doc)
    
    md_text = "hyphen\n\nated" # Paragraph break
    result = join_hyphens(md_text, "dummy.pdf")
    assert result == md_text # Should remain unchanged

def test_join_hyphens_with_preserved_hyphen(mocker):
    # Test that words are joined even if the hyphen is preserved in the markdown
    mock_doc = mocker.MagicMock()
    mock_page = mocker.MagicMock()
    mock_page.get_text.return_value = "This is a hyphen-\nated word."
    mock_doc.__iter__.return_value = [mock_page]
    mock_doc.__enter__.return_value = mock_doc
    
    mocker.patch('pymupdf.open', return_value=mock_doc)
    
    md_text = "This is a hyphen-\nated word."
    expected_output = "This is a hyphenated word."
    
    result = join_hyphens(md_text, "dummy.pdf")
    assert result == expected_output

def test_pdf2md_cli_text(mocker, tmp_path):
    # Mock is_pdf_scanned to return False (text PDF)
    mocker.patch('pdf_scan_adjustments.pdf2md.is_pdf_scanned', return_value=False)
    # Mock pymupdf4llm.to_markdown
    mock_to_md = mocker.patch('pymupdf4llm.to_markdown', return_value="# Mocked Markdown Content")
    # Mock join_hyphens to just return the text
    mocker.patch('pdf_scan_adjustments.pdf2md.join_hyphens', side_effect=lambda x, y: x)
    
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
    # Mock join_hyphens to just return the text
    mocker.patch('pdf_scan_adjustments.pdf2md.join_hyphens', side_effect=lambda x, y: x)
    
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
