import os

# Precisa vir antes de qualquer import de `app`: settings é criado na importação
os.environ.setdefault("SECRET_KEY", "chave-somente-para-testes-0000000000")
os.environ.setdefault("DB_PASSWORD", "teste")
os.environ.setdefault("FERNET_KEY", "0" * 43 + "=")
os.environ["RATE_LIMIT_STORAGE_URL"] = "memory://"
os.environ["INVITE_CODE"] = "convite-de-teste"
