from app.tasks.celery_app import celery_app


def test_modulos_de_tarefas_configurados_importam():
    celery_app.loader.import_default_modules()
