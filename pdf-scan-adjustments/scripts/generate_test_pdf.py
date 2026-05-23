from markdown_pdf import MarkdownPdf, Section
import pathlib

def create_sample_pdf(file_path):
    pdf = MarkdownPdf()
    for i in range(1, 6):
        pdf.add_section(Section(f"# Page {i}\nSentence one on page {i}. Sentence two on page {i}."))
    pdf.save(file_path)

if __name__ == "__main__":
    output_path = pathlib.Path("tests/data/sample_5pages.pdf")
    create_sample_pdf(output_path)
    print(f"Sample PDF created at {output_path}")
