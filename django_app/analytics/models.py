from django.db import models
from django.utils import timezone

class URL(models.Model):
    id = models.AutoField(primary_key=True)
    original_url = models.TextField()
    short_code = models.CharField(max_length=10, unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    user_id = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.short_code} -> {self.original_url[:50]}"

    def click_count(self):
        # Use the new method to count clicks
        return Click.objects.filter(url_id=self.id).count()

    class Meta:
        db_table = 'urls'
        managed = False

class Click(models.Model):
    id = models.AutoField(primary_key=True)
    url_id = models.IntegerField()  # This replaced the ForeignKey
    clicked_at = models.DateTimeField(default=timezone.now)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    referrer = models.TextField(blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Click ID: {self.id} on URL: {self.url_id}"

    class Meta:
        db_table = 'clicks'
        managed = False