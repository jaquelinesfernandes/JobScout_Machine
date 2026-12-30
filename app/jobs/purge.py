"""Apaga o histórico com mais de 6 meses. Rodar com: python -m app.jobs.purge"""

import logging

from sqlalchemy import text
from sqlmodel import Session

from app.core.database import engine

logger = logging.getLogger("purge")

CUTOFF = "now() - interval '6 months'"

# A ordem importa: matches e candidaturas apontam para vagas
STATEMENTS = {
    "job_matches": f"DELETE FROM job_matches WHERE analyzed_at < {CUTOFF}",
    "applications": (
        f"DELETE FROM applications WHERE coalesce(updated_at, applied_at) < {CUTOFF}"
    ),
    "jobs": f"""
        DELETE FROM jobs j
         WHERE j.last_seen_at < {CUTOFF}
           AND NOT EXISTS (SELECT 1 FROM applications a WHERE a.job_id = j.id)
           AND NOT EXISTS (SELECT 1 FROM job_matches m WHERE m.job_id = j.id)
    """,
}


def purge(session: Session) -> dict[str, int]:
    """Executa o expurgo em uma transação e devolve quantas linhas saíram de cada tabela."""
    deleted = {
        table: session.connection().execute(text(sql)).rowcount
        for table, sql in STATEMENTS.items()
    }
    session.commit()
    return deleted


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    with Session(engine) as session:
        logger.info("expurgo concluído: %s", purge(session))


if __name__ == "__main__":
    main()
