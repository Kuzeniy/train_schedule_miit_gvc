import django_filters
from django import forms
from .models import RouteStop, WEEKDAY_CHOICES


class ScheduleFilter(django_filters.FilterSet):
    date = django_filters.DateFilter(
        method='filter_by_date',
        label='Дата',
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control form-control-sm',
        })
    )
    station = django_filters.CharFilter(
        field_name='station__name',
        lookup_expr='icontains',
        label='Станция',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-sm',
            'placeholder': 'Название станции',
        })
    )
    train_number = django_filters.CharFilter(
        field_name='train__number',
        lookup_expr='icontains',
        label='№ поезда',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-sm',
            'placeholder': 'Номер поезда',
        })
    )
    weekday = django_filters.ChoiceFilter(
        choices=[('', '— любой —')] + list(WEEKDAY_CHOICES),
        method='filter_by_weekday',
        label='День недели',
        widget=forms.Select(attrs={
            'class': 'form-select form-select-sm',
        })
    )

    class Meta:
        model = RouteStop
        fields = ['date', 'station', 'train_number', 'weekday']

    def filter_by_date(self, qs, name, value):
        # По дате определяем день недели и фильтруем по массиву
        from .models import ISO_TO_KEY
        key = ISO_TO_KEY[value.isoweekday()]
        return qs.filter(days_of_week__contains=[key])

    def filter_by_weekday(self, qs, name, value):
        if not value:
            return qs
        return qs.filter(days_of_week__contains=[value])