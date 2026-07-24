from django.contrib.postgres.fields import ArrayField
from django.db import models


WEEKDAY_CHOICES = (
    ('mon', 'Пн'),
    ('tue', 'Вт'),
    ('wed', 'Ср'),
    ('thu', 'Чт'),
    ('fri', 'Пт'),
    ('sat', 'Сб'),
    ('sun', 'Вс'),
)
WEEKDAY_KEYS = [c[0] for c in WEEKDAY_CHOICES]

# ISO weekday (Monday=1) -> ключ
ISO_TO_KEY = {1: 'mon', 2: 'tue', 3: 'wed', 4: 'thu',
              5: 'fri', 6: 'sat', 7: 'sun'}


class Station(models.Model):
    name = models.CharField(max_length=128, verbose_name='Название')
    code = models.CharField(max_length=16, unique=True, verbose_name='Код')

    class Meta:
        verbose_name = 'Станция'
        verbose_name_plural = 'Станции'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'


class Train(models.Model):
    number = models.CharField(max_length=16, unique=True, verbose_name='Номер поезда')
    name = models.CharField(max_length=128, blank=True, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        verbose_name = 'Поезд'
        verbose_name_plural = 'Поезда'
        ordering = ['number']

    def __str__(self):
        return f'№ {self.number}' + (f' «{self.name}»' if self.name else '')


class RouteStop(models.Model):
    """
    Одна строка расписания: поезд + станция + время + дни недели.
    stop_order определяет порядок остановок в маршруте.
    """
    train = models.ForeignKey(
        Train, on_delete=models.CASCADE, related_name='stops', verbose_name='Поезд'
    )
    station = models.ForeignKey(
        Station, on_delete=models.PROTECT, related_name='stops', verbose_name='Станция'
    )
    stop_order = models.PositiveSmallIntegerField(verbose_name='Порядок остановки')

    arrival_time = models.DateTimeField(null=True, blank=True, verbose_name='Прибытие')
    departure_time = models.DateTimeField(null=True, blank=True, verbose_name='Отправление')

    days_of_week = ArrayField(
        models.CharField(max_length=3, choices=WEEKDAY_CHOICES),
        default=list,
        size=7,
        verbose_name='Дни недели',
    )

    class Meta:
        verbose_name = 'Остановка маршрута'
        verbose_name_plural = 'Остановки маршрутов'
        ordering = ['train', 'stop_order']
        constraints = [
            models.UniqueConstraint(
                fields=['train', 'stop_order'],
                name='uniq_train_stop_order',
            ),
        ]

    def __str__(self):
        return f'{self.train.number} → {self.station.name} ({self.stop_order})'

    @property
    def days_display(self) -> str:
        labels = dict(WEEKDAY_CHOICES)
        return ' '.join(labels.get(d, d) for d in self.days_of_week)