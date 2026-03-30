# -*- encoding: utf-8 -*-
"""
Copyright (c) 2019 - present AppSeed.us
"""

from django.urls import path, re_path
from .form import *

urlpatterns = [
        path('reports/', report_list, name='report_list'),
        path('test/', report_problem, name='report_problem'),
]
