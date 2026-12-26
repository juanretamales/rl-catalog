from django.shortcuts import render, redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.urls import reverse

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from core.models import User, Organization, DataDomain
from core.utils.panel_permissions import can_access_panel
import json


def panel_home_view(request):
    if not can_access_panel(request.user):
        return redirect('inicio')
    return render(request, 'panel/dashboard/home.html')
