from rest_framework import serializers

from .models import PriceAlert


class PriceAlertSerializer(serializers.ModelSerializer):
    """Serializer for creating and listing a user's price alerts.

    `user` is never accepted from the request body -- it is set from
    request.user in the view's perform_create().
    """

    class Meta:
        model = PriceAlert
        fields = [
            'id', 'origin', 'destination', 'threshold_price',
            'status', 'created_at',
        ]
        read_only_fields = ['id', 'status', 'created_at']
