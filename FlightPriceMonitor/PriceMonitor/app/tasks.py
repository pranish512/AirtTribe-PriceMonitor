import requests
from celery import shared_task
from django.conf import settings

from .models import NotificationLog, PriceAlert


@shared_task
def check_prices():
    """Runs on a schedule (Celery Beat, every 60s).

    Fetches the current price for every distinct active-alert route from the
    internal mock feed and fires send_notification for any alert whose
    threshold is met.
    """
    active_alerts = PriceAlert.objects.filter(status=PriceAlert.Status.ACTIVE)
    routes = active_alerts.values_list('origin', 'destination').distinct()

    for origin, destination in routes:
        route = f'{origin}-{destination}'

        # Backend-to-backend call to our own mock price endpoint.
        try:
            response = requests.get(
                settings.PRICE_FEED_URL,
                params={'route': route},
                timeout=10,
            )
        except requests.RequestException:
            continue

        if response.status_code != 200:
            continue

        current_price = response.json().get('price')
        if current_price is None:
            continue

        route_alerts = active_alerts.filter(origin=origin, destination=destination)
        for alert in route_alerts:
            if current_price <= float(alert.threshold_price):
                # Fire asynchronously so Beat is never blocked.
                send_notification.delay(alert.id, current_price)


@shared_task
def send_notification(alert_id, triggered_price):
    """Runs asynchronously (via .delay()). Writes a NotificationLog and marks
    the alert TRIGGERED so it does not fire again."""
    alert = PriceAlert.objects.get(id=alert_id)
    message = (
        f'Price alert triggered! {alert.origin}-{alert.destination} '
        f'is now ₹{triggered_price} - below your threshold of '
        f'₹{alert.threshold_price}'
    )
    NotificationLog.objects.create(
        alert=alert,
        triggered_price=triggered_price,
        message=message,
    )
    alert.status = PriceAlert.Status.TRIGGERED
    alert.save(update_fields=['status'])
