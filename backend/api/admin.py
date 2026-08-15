from django.contrib import admin
from .models import Course, Article, Paragraph, Sentence, WordIpa, Lexeme, GenerationJob, TypingStat


class SentenceInline(admin.TabularInline):
    model = Sentence
    extra = 0
    fields = ("sort_order", "text", "zh")


class WordIpaInline(admin.TabularInline):
    model = WordIpa
    extra = 0
    fields = ("word", "ipa")


class ParagraphInline(admin.TabularInline):
    model = Paragraph
    extra = 0
    fields = ("sort_order", "title")


class ArticleInline(admin.TabularInline):
    model = Article
    extra = 0
    fields = ("sort_order", "title")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("sort_order", "title", "owner")
    ordering = ("sort_order",)
    inlines = [ArticleInline]


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("sort_order", "title", "course", "user")
    list_filter = ("course", "user")
    ordering = ("course__sort_order", "sort_order")
    inlines = [ParagraphInline]


@admin.register(Paragraph)
class ParagraphAdmin(admin.ModelAdmin):
    list_display = ("sort_order", "title", "article")
    list_filter = ("article",)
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


@admin.register(GenerationJob)
class GenerationJobAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "progress", "stats", "created_at")
    list_filter = ("status",)
    readonly_fields = ("text", "error", "step")


@admin.register(TypingStat)
class TypingStatAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "word_ok", "word_tot", "char_ok", "char_tot", "duration", "created_at")
    list_filter = ("user",)
