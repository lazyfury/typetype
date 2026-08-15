from django.contrib import admin
from .models import Paragraph, Sentence, WordIpa, Lexeme


class SentenceInline(admin.TabularInline):
    model = Sentence
    extra = 0
    fields = ("sort_order", "text", "zh")


class WordIpaInline(admin.TabularInline):
    model = WordIpa
    extra = 0
    fields = ("word", "ipa")


@admin.register(Paragraph)
class ParagraphAdmin(admin.ModelAdmin):
    list_display = ("sort_order", "title")
    ordering = ("sort_order",)
    inlines = [SentenceInline]


@admin.register(Sentence)
class SentenceAdmin(admin.ModelAdmin):
    list_display = ("id", "paragraph", "sort_order", "text")
    list_filter = ("paragraph",)
    inlines = [WordIpaInline]


@admin.register(Lexeme)
class LexemeAdmin(admin.ModelAdmin):
    list_display = ("word", "pos", "zh")
    search_fields = ("word", "zh")
    ordering = ("word",)
