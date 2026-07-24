from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from apps.core.mixins import AdminRequiredMixin
from .filters import ScheduleFilter
from .forms import TrainForm, StationForm, RouteStopFormSet, CsvImportForm
from .importers import import_schedule
from .models import Train, Station, RouteStop


# ---------- Публичное расписание ----------

class ScheduleListView(LoginRequiredMixin, ListView):
    model = RouteStop
    template_name = 'trains/schedule_list.html'
    context_object_name = 'stops'
    paginate_by = settings.SCHEDULE_PAGE_SIZE

    def get_queryset(self):
        qs = RouteStop.objects.select_related('train', 'station').order_by(
            'departure_time', 'train__number', 'stop_order'
        )
        self.filterset = ScheduleFilter(self.request.GET, queryset=qs)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['filterset'] = self.filterset
        return ctx


class TrainDetailView(LoginRequiredMixin, DetailView):
    model = Train
    template_name = 'trains/train_detail.html'
    context_object_name = 'train'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['stops'] = self.object.stops.select_related('station').order_by('stop_order')
        return ctx


# ---------- Админка: поезда ----------

class TrainListView(AdminRequiredMixin, ListView):
    model = Train
    template_name = 'trains/train_list.html'
    context_object_name = 'trains'
    paginate_by = 50


class TrainCreateView(AdminRequiredMixin, CreateView):
    model = Train
    form_class = TrainForm
    template_name = 'trains/train_form.html'
    success_url = reverse_lazy('schedule:train_list')


class TrainUpdateView(AdminRequiredMixin, UpdateView):
    model = Train
    form_class = TrainForm
    template_name = 'trains/train_form.html'
    success_url = reverse_lazy('schedule:train_list')


class TrainDeleteView(AdminRequiredMixin, DeleteView):
    model = Train
    success_url = reverse_lazy('schedule:train_list')
    template_name = 'trains/train_confirm_delete.html'


def train_stops_edit(request, pk):
    """Редактирование остановок поезда через formset."""
    train = get_object_or_404(Train, pk=pk)
    if request.method == 'POST':
        formset = RouteStopFormSet(request.POST, instance=train)
        if formset.is_valid():
            formset.save()
            messages.success(request, 'Остановки сохранены.')
            return redirect('schedule:train_detail', pk=train.pk)
    else:
        formset = RouteStopFormSet(instance=train)
    return render(request, 'trains/routestop_formset.html', {
        'train': train,
        'formset': formset,
    })


# ---------- Админка: станции ----------

class StationListView(AdminRequiredMixin, ListView):
    model = Station
    template_name = 'trains/station_list.html'
    context_object_name = 'stations'
    paginate_by = 50


class StationCreateView(AdminRequiredMixin, CreateView):
    model = Station
    form_class = StationForm
    template_name = 'trains/station_form.html'
    success_url = reverse_lazy('schedule:station_list')


class StationUpdateView(AdminRequiredMixin, UpdateView):
    model = Station
    form_class = StationForm
    template_name = 'trains/station_form.html'
    success_url = reverse_lazy('schedule:station_list')


class StationDeleteView(AdminRequiredMixin, DeleteView):
    model = Station
    success_url = reverse_lazy('schedule:station_list')
    template_name = 'trains/station_confirm_delete.html'


# ---------- Админка: маршруты ----------

class RouteStopListView(AdminRequiredMixin, ListView):
    model = RouteStop
    template_name = 'trains/routestop_list.html'
    context_object_name = 'stops'
    paginate_by = 50

    def get_queryset(self):
        return RouteStop.objects.select_related('train', 'station').order_by('train__number', 'stop_order')


class RouteStopDeleteView(AdminRequiredMixin, DeleteView):
    model = RouteStop
    success_url = reverse_lazy('schedule:routestop_list')
    template_name = 'trains/routestop_confirm_delete.html'


# ---------- Импорт ----------

class ImportView(AdminRequiredMixin, View):
    template_name = 'trains/import_csv.html'

    def get(self, request):
        return render(request, self.template_name, {'form': CsvImportForm()})

    def post(self, request):
        form = CsvImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                result = import_schedule(request.FILES['file'])
                messages.success(
                    request,
                    f"Импорт завершён: поездов +{result['created_trains']}, "
                    f"станций +{result['created_stations']}, "
                    f"остановок {result['created_stops']}.",
                )
                for err in result['errors'][:20]:
                    messages.warning(request, err)
                return redirect('schedule:list')
            except Exception as exc:  # noqa: BLE001
                messages.error(request, f'Ошибка импорта: {exc}')
        return render(request, self.template_name, {'form': form})