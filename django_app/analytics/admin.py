from django.contrib import admin
from .models import URL, Click


@admin.register(URL)
class URLAdmin(admin.ModelAdmin):
    list_display = ['id', 'short_code', 'original_url_truncated', 'created_at', 'click_count', 'is_active']
    list_filter = ['created_at', 'is_active']
    search_fields = ['short_code', 'original_url']
    readonly_fields = ['created_at', 'click_count']

    def original_url_truncated(self, obj):
        return obj.original_url[:50] + '...' if len(obj.original_url) > 50 else obj.original_url

    original_url_truncated.short_description = 'Original URL'

    def click_count(self, obj):
        # Updated to use the new method
        return obj.click_count()

    click_count.short_description = 'Clicks'


@admin.register(Click)
class ClickAdmin(admin.ModelAdmin):
    list_display = ['id', 'get_short_code', 'clicked_at', 'ip_address', 'country']
    list_filter = ['clicked_at', 'country']
    search_fields = ['url_id', 'ip_address']
    readonly_fields = ['clicked_at', 'get_short_code']

    def get_short_code(self, obj):
        try:
            url = URL.objects.get(id=obj.url_id)
            return url.short_code
        except URL.DoesNotExist:
            return "N/A"

    get_short_code.short_description = 'Short Code'