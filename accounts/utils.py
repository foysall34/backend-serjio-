from django.utils.timesince import timesince
from django.utils.timezone import now


def time_ago(dt):
    return timesince(dt, now()).split(",")[0] + " ago"
