from django import forms
from django.contrib import admin
from .models import Station, Train, RouteStop, WEEKDAY_CHOICES
from .widgets import WeekdayArrayField


class RouteStopInline(admin.TabularInline):
    model = RouteStop
    extra = 1
    autocomplete_fields = ['station']
    
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == 'days_of_week':
            return WeekdayArrayField(
                base_field=forms.ChoiceField(choices=WEEKDAY_CHOICES),
                required=False,
                label='Дни недели',
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    search_fields = ('code', 'name')


@admin.register(Train)
class TrainAdmin(admin.ModelAdmin):
    list_display = ('number', 'name')
    search_fields = ('number', 'name')
    inlines = [RouteStopInline]


@admin.register(RouteStop)
class RouteStopAdmin(admin.ModelAdmin):
    list_display = ('train', 'station', 'stop_order', 'arrival_time', 'departure_time', 'days_display')
    list_filter = ('days_of_week', 'station')
    autocomplete_fields = ['train', 'station']
    
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == 'days_of_week':
            return WeekdayArrayField(
                base_field=forms.ChoiceField(choices=WEEKDAY_CHOICES),
                required=False,
                label='Дни недели',
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)