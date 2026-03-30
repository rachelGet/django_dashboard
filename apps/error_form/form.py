from celery.bin.celery import report
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import ProblemReport
from .forms import ProblemReportForm
from .tasks import process_problem_report
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse


@login_required
def report_problem(request):
    if request.method == 'POST':
        form = ProblemReportForm(request.POST)
        if form.is_valid():
            report = form.save()
            process_problem_report.delay(report.id)
            return JsonResponse({'status': 'success', 'message': '¡Problema reportado exitosamente!'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Error al reportar el problema.'})
    else:
        form = ProblemReportForm()
    return render(request, 'error_form/main.html', {'form': form})

@login_required
def report_list(request):
    reports = ProblemReport.objects.all()
    if request.method == 'POST':
        report_ids = request.POST.getlist('reports')
        if report_ids:
            ProblemReport.objects.filter(id__in=report_ids).update(status='solved')
            return JsonResponse({'status': 'success', 'message': 'Reportes actualizados correctamente.'})
        else:
            return JsonResponse({'status': 'error', 'message': 'No se seleccionaron reportes.'})
    return render(request, 'error_form/report_list.html', {'reports': reports})
