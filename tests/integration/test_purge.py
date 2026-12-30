from datetime import UTC, datetime, timedelta

from sqlmodel import select

from app.jobs.purge import purge
from app.models import Application, Job, JobMatch, Resume, User
from app.models.job import Platform

OLD = datetime.now(UTC) - timedelta(days=200)
RECENT = datetime.now(UTC) - timedelta(days=150)


def add(session, obj):
    session.add(obj)
    session.commit()
    return obj


def make_job(session, name, last_seen_at):
    return add(
        session,
        Job(
            platform=Platform.indeed,
            content_hash=name,
            title=name,
            company="Empresa",
            url="https://example.com",
            last_seen_at=last_seen_at,
        ),
    )


def test_expurgo_apaga_apenas_o_que_passou_de_6_meses(session):
    user = add(session, User(email="a@example.com", password_hash="x", name="A"))
    resume = add(session, Resume(user_id=user.id, title="CV", created_at=OLD))

    make_job(session, "velha-sem-uso", OLD)
    make_job(session, "recente", RECENT)
    kept_by_application = make_job(session, "velha-com-processo-ativo", OLD)
    old_application_job = make_job(session, "velha-com-processo-parado", OLD)

    # Antiga, mas movimentada há pouco: fica
    add(session, Application(
        user_id=user.id, job_id=kept_by_application.id, applied_at=OLD, updated_at=RECENT
    ))
    add(session, Application(user_id=user.id, job_id=old_application_job.id, applied_at=OLD))
    add(session, JobMatch(
        user_id=user.id, job_id=old_application_job.id, resume_id=resume.id,
        score=80, analyzed_at=OLD,
    ))

    assert purge(session) == {"job_matches": 1, "applications": 1, "jobs": 2}

    assert {job.title for job in session.exec(select(Job))} == {
        "recente",
        "velha-com-processo-ativo",
    }
    assert len(session.exec(select(Application)).all()) == 1
    assert session.exec(select(Resume)).one()
    assert session.exec(select(User)).one()

    assert purge(session) == {"job_matches": 0, "applications": 0, "jobs": 0}
