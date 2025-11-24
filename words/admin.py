from django.contrib import admin
from .models import Word, PartOfSpeech, SentenceQuiz


@admin.register(SentenceQuiz)
class SentenceQuizAdmin(admin.ModelAdmin):
    list_display = ("__str__", "answer", "solved", "created_at")
    search_fields = ("pre_text", "post_text", "answer__english")
    list_filter = ("solved",)
from django.contrib import admin


from .models import Word, PartOfSpeech
@admin.register(PartOfSpeech)
class PartOfSpeechAdmin(admin.ModelAdmin):
    list_display = ("code", "label")
    search_fields = ("code", "label")

@admin.register(Word)
class WordAdmin(admin.ModelAdmin):
    list_display = ("english", "korean", "memorized")
    search_fields = ("english", "korean", "description")
    list_filter = ("part_of_speech", "memorized")
    filter_horizontal = ("synonyms", "derivatives", "compounds", "etymologies")

