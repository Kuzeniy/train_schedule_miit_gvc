from django import forms
from django.contrib.postgres.forms import SimpleArrayField
from .models import WEEKDAY_CHOICES


class WeekdayCheckboxWidget(forms.CheckboxSelectMultiple):
    """Виджет с чекбоксами для выбора дней недели."""
    
    def __init__(self, attrs=None):
        super().__init__(attrs, choices=WEEKDAY_CHOICES)


class WeekdayArrayField(SimpleArrayField):
    """Поле для ArrayField с виджетом чекбоксов."""
    
    def __init__(self, *args, **kwargs):
        kwargs['widget'] = WeekdayCheckboxWidget
        super().__init__(*args, **kwargs)