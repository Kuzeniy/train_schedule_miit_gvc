from django import forms
from django.forms import inlineformset_factory
from .models import Train, Station, RouteStop, WEEKDAY_CHOICES


class TrainForm(forms.ModelForm):
    class Meta:
        model = Train
        fields = ['number', 'name', 'description']
        widgets = {
            'number': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class StationForm(forms.ModelForm):
    class Meta:
        model = Station
        fields = ['code', 'name']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }


class RouteStopForm(forms.ModelForm):
    days_of_week = forms.MultipleChoiceField(
        choices=WEEKDAY_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='Дни',
    )

    class Meta:
        model = RouteStop
        fields = ['station', 'stop_order', 'arrival_time', 'departure_time', 'days_of_week']
        widgets = {
            'station': forms.Select(attrs={'class': 'form-select'}),
            'stop_order': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'arrival_time': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'}
            ),
            'departure_time': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'}
            ),
        }


RouteStopFormSet = inlineformset_factory(
    Train, RouteStop,
    form=RouteStopForm,
    extra=2,
    can_delete=True,
)


class CsvImportForm(forms.Form):
    file = forms.FileField(
        label='Файл CSV или XLSX',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.csv,.xlsx'}),
    )