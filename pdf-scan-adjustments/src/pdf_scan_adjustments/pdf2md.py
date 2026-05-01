import pymupdf4llm
import click
import pathlib

@click.command()
@click.argument('input_file', type=click.Path(exists=True))
def process(input_file):
    """
    :param input_file: Input PDF file for ocr
    """
    md_text = pymupdf4llm.to_markdown(input_file)
    output_file = pathlib.Path(input_file).with_suffix(".md")
    pathlib.Path(output_file).write_bytes(md_text.encode())


if __name__ == '__main__':
    process()
