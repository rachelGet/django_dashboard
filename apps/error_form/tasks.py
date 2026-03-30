from celery import shared_task
from apps.error_form.models import ProblemReport

@shared_task
def process_problem_report(report_id):
    try:
        report = ProblemReport.objects.get(id=report_id)
        # Aquí puedes agregar lógica para procesar el reporte, como enviarlo por correo
        # Por ejemplo, puedes actualizar el estado del reporte
        report.status = 'pending'
        report.save()
    except ProblemReport.DoesNotExist:
        pass
