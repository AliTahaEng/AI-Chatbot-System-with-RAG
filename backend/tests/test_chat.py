import io
from threading import Thread

import pytest
from docx import Document as Docx
from fpdf import FPDF
from PIL import Image

from src.main import create_app

RULE = 'Returns are accepted within thirty days. '
HANDBOOK = RULE * 15 + 'The warehouse code is KESTREL. ' + RULE * 15


def upload(client, name, content):
    file = (io.BytesIO(content), name)
    return client.post('/api/documents', data={'file': file}, content_type='multipart/form-data')


def ask(client, text):
    chat = client.post('/api/conversations', json={'title': 'Test'}).json['id']
    return client.post(f'/api/conversations/{chat}/messages', json={'message': text})


def test_an_answer_is_written_from_the_uploaded_document(client, gemini):
    gemini.answer = 'It is KESTREL.'
    upload(client, 'other.txt', b'Cats like fish')
    assert upload(client, 'handbook.txt', HANDBOOK.encode()).json['chunks_created'] == 2

    response = ask(client, 'What is the warehouse code?')

    assert response.json['ai_response']['content'] == 'It is KESTREL.'
    assert response.json['relevant_documents'][0]['metadata']['original_filename'] == 'handbook.txt'
    # The fact stands late in its passage of 1,000 letters: the model must get passages whole
    assert 'The warehouse code is KESTREL.' in gemini.requests[-1]


def test_a_follow_up_question_carries_the_conversation(client, gemini):
    chat = client.post('/api/conversations', json={}).json['id']
    client.post(f'/api/conversations/{chat}/messages', json={'message': 'My name is Sam'})
    client.post(f'/api/conversations/{chat}/messages', json={'message': 'What is my name?'})

    prompt = gemini.requests[-1]

    assert 'user: My name is Sam' in prompt and 'assistant: An answer' in prompt
    assert prompt.count('What is my name?') == 1


def pdf():
    document = FPDF()
    document.add_page()
    document.set_font('Helvetica')
    document.cell(text='Invoice 42 from a PDF')
    return bytes(document.output())


def docx():
    document, file = Docx(), io.BytesIO()
    document.add_paragraph('Invoice 42 from a DOCX')
    document.save(file)
    return file.getvalue()


@pytest.mark.parametrize('name, content', [('a.pdf', pdf()), ('b.docx', docx()), ('c.txt', b'Invoice 42 from a TXT')])
def test_the_text_of_each_file_type_is_read(client, name, content):
    response = upload(client, name, content)

    assert response.status_code == 201
    assert 'Invoice 42 from a' in response.json['document']['content_preview']


@pytest.mark.parametrize('encoding', ['utf-8', 'utf-8-sig', 'utf-16'])
def test_arabic_text_is_read_as_it_was_saved(client, encoding):
    response = upload(client, 'سياسة.txt', 'مدة الإرجاع ثلاثون يوماً'.encode(encoding))
    assert response.json['document']['content_preview'] == 'مدة الإرجاع ثلاثون يوماً'


def test_a_text_in_an_unknown_encoding_says_what_to_do(client, data_dir):
    response = upload(client, 'old.txt', 'مدة الإرجاع ثلاثون يوماً'.encode('windows-1256'))
    assert response.status_code == 422 and 'UTF-8' in response.json['error']
    assert list((data_dir / 'uploads').iterdir()) == []


def test_a_picture_is_described_by_the_model(client, gemini):
    gemini.answer = 'DESCRIPTION: a red square'
    file = io.BytesIO()
    Image.new('RGB', (8, 8), 'red').save(file, 'PNG')

    response = upload(client, 'square.png', file.getvalue())

    assert 'a red square' in response.json['document']['content_preview']


def test_a_name_in_another_script_is_kept_and_never_used_as_a_path(client, data_dir):
    response = upload(client, '../../تقرير.txt', b'Hello')

    assert response.json['document']['original_filename'] == 'تقرير.txt'
    assert [f.suffix for f in (data_dir / 'uploads').iterdir()] == ['.txt']


def test_deleting_a_document_forgets_it(client, gemini, data_dir):
    document = upload(client, 'handbook.txt', HANDBOOK.encode()).json['document']['id']

    assert client.delete(f'/api/documents/{document}').status_code == 204

    ask(client, 'What is the warehouse code?')
    assert 'KESTREL' not in gemini.requests[-1]
    assert list((data_dir / 'uploads').iterdir()) == []


def test_a_failed_answer_leaves_no_half_conversation(client, gemini):
    gemini.answer = RuntimeError('quota')
    chat = client.post('/api/conversations', json={}).json['id']

    response = client.post(f'/api/conversations/{chat}/messages', json={'message': 'Hello'})

    assert response.status_code == 500
    assert 'quota' not in response.text
    assert client.get(f'/api/conversations/{chat}').json['messages'] == []


def test_a_file_that_cannot_be_read_is_not_kept(client, data_dir):
    assert upload(client, 'broken.pdf', b'not a pdf').status_code == 500
    assert upload(client, 'empty.txt', b' ').status_code == 422
    assert list((data_dir / 'uploads').iterdir()) == []
    assert client.get('/api/documents').json == []


@pytest.mark.parametrize('method, path', [
    ('get', '/api/conversations/99'), ('delete', '/api/conversations/99'), ('delete', '/api/documents/99'),
])
def test_what_does_not_exist_is_not_found(client, method, path):
    assert getattr(client, method)(path).status_code == 404


@pytest.mark.parametrize('body', [{'message': ''}, {'message': 5}, {'message': 'x' * 10_001}, ['message'], None])
def test_a_wrong_message_is_refused(client, body):
    chat = client.post('/api/conversations', json={}).json['id']

    assert client.post(f'/api/conversations/{chat}/messages', json=body).status_code == 400


def test_a_program_is_refused_and_so_is_a_huge_file(client):
    assert upload(client, 'run.exe', b'MZ').status_code == 400
    assert upload(client, 'big.txt', b'x' * (21 * 1024 * 1024)).status_code == 413


def test_without_a_key_the_app_starts_and_says_what_is_missing(tmp_path):
    client = create_app(tmp_path).test_client()

    assert client.get('/api/stats').status_code == 200
    response = ask(client, 'Hello')
    assert (response.status_code, response.json) == (503, {'error': 'GEMINI_API_KEY is not set'})


def test_times_say_their_zone(client):
    assert client.post('/api/conversations', json={}).json['updated_at'].endswith('+00:00')


def test_others_can_write_while_a_document_is_being_indexed(client):
    rag_service = client.application.extensions['rag_service']
    embed, statuses = rag_service.embed, []

    def slow_embed(texts):
        other = Thread(target=lambda: statuses.append(
            client.application.test_client().post('/api/conversations', json={}).status_code
        ))
        other.start()
        other.join()
        return embed(texts)

    rag_service.embed = slow_embed

    assert upload(client, 'handbook.txt', HANDBOOK.encode()).status_code == 201
    assert statuses == [201]
