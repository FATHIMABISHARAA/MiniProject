from django.contrib import admin
from .models import theatre_manager, theatre, screen, movie, show

# Register your models with customized admin interfaces
@admin.register(theatre_manager)
class TheatreManagerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'address', 'phone')
    search_fields = ('name', 'email')
    ordering = ('name',)

@admin.register(theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'phone', 'theatre_manager')
    search_fields = ('name', 'address')
    list_filter = ('theatre_manager',)

@admin.register(screen)
class ScreenAdmin(admin.ModelAdmin):
    list_display = ('name', 'theatre', 'no_of_rows', 'no_of_columns')
    search_fields = ('name', 'theatre__name')
    list_filter = ('theatre',)

@admin.register(movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'director', 'release_date', 'runtime_in_minutes', 'hero', 'heroine'
    )
    search_fields = ('name', 'director', 'hero', 'heroine', 'genre', 'language')
    list_filter = ('release_date', 'genre', 'language')
    ordering = ('-release_date',)
    readonly_fields = ('thumbnail_image_preview', 'slideshow_image_preview')
    fieldsets = (
        (None, {
            'fields': ('name', 'hero', 'heroine', 'director', 'description')
        }),
        ('Details', {
            'fields': ('genre', 'language', 'release_date', 'runtime_in_minutes', 'trailer')
        }),
        ('Images', {
            'fields': ('thumbnail_image', 'thumbnail_image_preview', 
                       'slideshow_image', 'slideshow_image_preview')
        }),
    )

    # Method to display image previews
    def thumbnail_image_preview(self, obj):
        if obj.thumbnail_image:
            return f'<img src="{obj.thumbnail_image.url}" width="100" />'
        return "(No Image)"
    thumbnail_image_preview.allow_tags = True  # To render HTML in the admin interface
    thumbnail_image_preview.short_description = "Thumbnail Preview"

    def slideshow_image_preview(self, obj):
        if obj.slideshow_image:
            return f'<img src="{obj.slideshow_image.url}" width="100" />'
        return "(No Image)"
    slideshow_image_preview.allow_tags = True
    slideshow_image_preview.short_description = "Slideshow Preview"

@admin.register(show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ('date', 'time', 'price', 'movie', 'theatre', 'screen')
    search_fields = ('movie__name', 'theatre__name', 'screen__name')
    list_filter = ('date', 'theatre', 'movie')
    ordering = ('-date', 'time')
