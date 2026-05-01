from deep_translator import GoogleTranslator
import click
import pathlib

def translate_large_text(text, source='de', target='en'):
    translator = GoogleTranslator(source=source, target=target)
    lines = text.splitlines(keepends=True)
    chunks = []
    current_chunk = ""
    for line in lines:
        if len(current_chunk) + len(line) < 4500:
            current_chunk += line
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = line
    if current_chunk:
        chunks.append(current_chunk)

    translated_chunks = []
    for chunk in chunks:
        translated = translator.translate(chunk)
        # Deep-translator often strips trailing newlines, so we restore one if needed
        if chunk.endswith('\n') and not translated.endswith('\n'):
            translated += '\n'
        translated_chunks.append(translated)
    return "".join(translated_chunks)


@click.command()
@click.argument('input_file', type=click.Path(exists=True))
def process(input_file):
    """
    :param input_file: Input PDF file for ocr
    """
    input_path = pathlib.Path(input_file)
    with open(input_path, 'r') as f:
        text = f.read()

    translation = translate_large_text(text, source='de', target='en')
    output_file = input_path.with_stem("tr_" + input_path.stem)
    output_file.write_text(translation)


if __name__ == '__main__':
    process()


