import queue
import pathlib

from pypdf import PdfReader, PdfWriter
import click
import math


@click.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.argument('output', type=click.Path(), required=False)
def process(input_file, output):
    """
    :param input: Input PDF file for duplexing
    :param output: Output PDF file
    :type input: path
    """
    if output is None:
        output = pathlib.Path(input_file).with_stem("duplex_" + pathlib.Path(input_file).stem)

    reader = PdfReader(input_file)
    writer = PdfWriter()

    mid = math.ceil(len(reader.pages)/2)
    odd_queue = queue.Queue()
    even_queue = queue.Queue()

    for i in range(mid):
        odd_queue.put(reader.pages[i])

    for i in reversed(range(mid, len(reader.pages))):
        even_queue.put(reader.pages[i])

    while not odd_queue.empty():
        writer.add_page(odd_queue.get())
        if not even_queue.empty():
            writer.add_page(even_queue.get())

    with open(output, "wb") as f:
        writer.write(f)


if __name__ == '__main__':
    process()
