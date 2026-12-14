"""Verificações locais usadas pelo inicializador; não exibe credenciais."""
import os
import sqlite3
import sys
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import find_dotenv, load_dotenv


class CheckError(Exception):
    pass


def main():
    # Os serviços são iniciados a partir dos respectivos diretórios. O dotenv
    # procura primeiro neles e depois nos diretórios ancestrais.
    load_dotenv(find_dotenv(usecwd=True), override=False)
    if sys.argv[1] == 'frontend':
        url = os.getenv('BACKEND_API_URL', 'http://localhost:8000/api')
        parsed = urlsplit(url)
        if parsed.scheme != 'http' or parsed.hostname not in ('localhost', '127.0.0.1') or parsed.port != 8000 or parsed.path.rstrip('/') != '/api':
            print('[aviso] BACKEND_API_URL não aponta para http://localhost:8000/api; confira a configuração.')
        return

    if not os.getenv('OPENAI_API_KEY', '').strip():
        raise CheckError('OPENAI_API_KEY não configurada. Configure-a no ambiente ou no .env.')
    from sqlalchemy.engine import make_url
    url = make_url(os.getenv('DATABASE_URL', 'sqlite:///./paper_review.db'))
    if url.get_backend_name() != 'sqlite' or not url.database or url.database == ':memory:' or url.query:
        raise CheckError('DATABASE_URL não é um arquivo SQLite local suportado pelo inicializador; verifique a configuração.')
    path = Path(url.database).resolve()
    if path.exists():
        if not path.is_file():
            raise CheckError('O caminho configurado para o banco não é um arquivo.')
        with sqlite3.connect(path.as_uri() + '?mode=ro', uri=True) as conn:
            result = conn.execute('PRAGMA quick_check').fetchall()
        if result != [('ok',)]:
            raise CheckError('A verificação de integridade do banco SQLite falhou.')
        if not os.access(path, os.R_OK | os.W_OK) or not os.access(path.parent, os.W_OK):
            raise CheckError('O banco SQLite ou seu diretório não permite leitura e gravação.')
        print('[ok] Banco SQLite existente: integridade e permissões verificadas.')
    else:
        if not path.parent.is_dir() or not os.access(path.parent, os.W_OK):
            raise CheckError('O diretório do banco SQLite não existe ou não permite gravação.')
        print('[info] Banco SQLite ainda não existe; o backend poderá criá-lo na inicialização.')
    print('[info] O backend cria tabelas ausentes e aplica sua compatibilidade de esquema na inicialização.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        # Erros de configuração de URL podem conter credenciais; não reproduzi-los.
        if isinstance(exc, (CheckError, sqlite3.Error)):
            if isinstance(exc, sqlite3.Error):
                print('[erro] Não foi possível verificar o banco SQLite.', file=sys.stderr)
            else:
                print('[erro] ' + str(exc), file=sys.stderr)
        else:
            print('[erro] Não foi possível verificar a configuração ou o banco.', file=sys.stderr)
        sys.exit(1)
