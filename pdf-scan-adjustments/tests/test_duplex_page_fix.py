from click.testing import CliRunner
from pdf_scan_adjustments.duplex_page_fix import process
import pathlib
import shutil
from pypdf import PdfReader

def test_duplex_page_fix_cli(mocker, tmp_path):
    # Mock PdfReader and PdfWriter
    mock_reader_cls = mocker.patch('pdf_scan_adjustments.duplex_page_fix.PdfReader')
    mock_writer_cls = mocker.patch('pdf_scan_adjustments.duplex_page_fix.PdfWriter')
    
    mock_reader = mock_reader_cls.return_value
    mock_writer = mock_writer_cls.return_value
    
    # Simulate a 4-page PDF
    # Original order: 0, 1, 2, 3
    # First half: 0, 1
    # Second half: 2, 3 -> reversed: 3, 2
    # Expected reordered: 0, 3, 1, 2
    mock_pages = ["page0", "page1", "page2", "page3"]
    mock_reader.pages = mock_pages
    
    input_file = tmp_path / "input.pdf"
    input_file.write_bytes(b"mock pdf")
    output_file = tmp_path / "output.pdf"
    
    runner = CliRunner()
    result = runner.invoke(process, [str(input_file), str(output_file)])
    
    assert result.exit_code == 0
    
    # Verify pages were added in correct order: 0, 3, 1, 2
    assert mock_writer.add_page.call_count == 4
    calls = [mocker.call("page0"), mocker.call("page3"), mocker.call("page1"), mocker.call("page2")]
    mock_writer.add_page.assert_has_calls(calls)
    
    # Verify writer wrote to the output file
    assert mock_writer.write.call_count == 1

def test_duplex_page_fix_odd_pages(mocker, tmp_path):
    # Mock PdfReader and PdfWriter
    mock_reader_cls = mocker.patch('pdf_scan_adjustments.duplex_page_fix.PdfReader')
    mock_writer_cls = mocker.patch('pdf_scan_adjustments.duplex_page_fix.PdfWriter')
    
    mock_reader = mock_reader_cls.return_value
    mock_writer = mock_writer_cls.return_value
    
    # Simulate a 5-page PDF
    # mid = ceil(5/2) = 3
    # First half (Odd queue): pages[0], pages[1], pages[2]
    # Second half (Even queue, reversed): pages[4], pages[3]
    # Expected reordered: 0, 4, 1, 3, 2
    mock_pages = ["page0", "page1", "page2", "page3", "page4"]
    mock_reader.pages = mock_pages
    
    input_file = tmp_path / "input.pdf"
    input_file.write_bytes(b"mock pdf")
    output_file = tmp_path / "output.pdf"
    
    runner = CliRunner()
    result = runner.invoke(process, [str(input_file), str(output_file)])
    
    assert result.exit_code == 0
    
    # Verify pages were added in correct order: 0, 4, 1, 3, 2
    assert mock_writer.add_page.call_count == 5
    calls = [mocker.call("page0"), mocker.call("page4"), mocker.call("page1"), mocker.call("page3"), mocker.call("page2")]
    mock_writer.add_page.assert_has_calls(calls)

def test_duplex_page_fix_integration(tmp_path):
    # Use the static sample PDF from tests/data
    original_sample = pathlib.Path(__file__).parent / "data" / "sample_5pages.pdf"
    input_file = tmp_path / "test_input.pdf"
    shutil.copy(original_sample, input_file)
    
    runner = CliRunner()
    # Testing optional output feature - it should create duplex_test_input.pdf
    result = runner.invoke(process, [str(input_file)])
    
    assert result.exit_code == 0
    
    output_file = tmp_path / "duplex_test_input.pdf"
    assert output_file.exists()
    
    reader = PdfReader(output_file)
    assert len(reader.pages) == 5
    
    # Expected reordered content (1-based): Page 1, Page 5, Page 2, Page 4, Page 3
    expected_pages = [1, 5, 2, 4, 3]
    
    for i, page_num in enumerate(expected_pages):
        text = reader.pages[i].extract_text()
        assert f"Page {page_num}" in text
        assert f"Sentence one on page {page_num}" in text
        assert f"Sentence two on page {page_num}" in text
