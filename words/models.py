from django.db import models
from django.urls import reverse

# 품사 모델
class PartOfSpeech(models.Model):
      code = models.CharField(max_length=16, unique=True)
      label = models.CharField(max_length=32)

      def __str__(self):
            return self.label


class Word(models.Model):
      english = models.CharField(max_length=128, unique=True)
      korean = models.CharField(max_length=256)
      part_of_speech = models.ManyToManyField(PartOfSpeech, blank=True)
      description = models.TextField(blank=True)  # 예문/설명
      memorized = models.BooleanField(null=True, blank=True)  # True/False/None(미응시)

      # 자기참조 M2M: 유의어/파생어/합성어/어원
      synonyms = models.ManyToManyField(
            "self", symmetrical=False, related_name="synonym_of", blank=True
      )
      derivatives = models.ManyToManyField(
            "self", symmetrical=False, related_name="derivative_of", blank=True
      )
      compounds = models.ManyToManyField(
            "self", symmetrical=False, related_name="compound_of", blank=True
      )
      etymologies = models.ManyToManyField(
            "self", symmetrical=False, related_name="etymology_of", blank=True
      )

      created_at = models.DateTimeField(auto_now_add=True)

      def __str__(self):
            return self.english

      def get_absolute_url(self):
            return reverse("words:detail", args=[self.pk])

# --- Word 클래스 정의 이후에 SentenceQuiz 정의 ---

class SentenceQuiz(models.Model):
      pre_text = models.TextField("앞 문장")
      answer = models.CharField("정답", max_length=128) 
      options = models.JSONField("보기", default=list, blank=True)
      post_text = models.TextField("뒷 문장")
      solved = models.BooleanField(null=True, blank=True)  # True/False/None(아직 안 품)
      created_at = models.DateTimeField(auto_now_add=True)

      def __str__(self):
            return f"{self.pre_text} ____ {self.post_text}"

# --- 시그널은 파일 맨 아래에 위치해야 함 ---
from django.db.models.signals import m2m_changed
from django.dispatch import receiver


# 유의어/파생어/합성어 양방향 자동 동기화
def _sync_bidirectional(field_name):
      def handler(sender, instance, action, reverse, model, pk_set, **kwargs):
            if action == "post_add":
                  for pk in pk_set:
                        other = model.objects.get(pk=pk)
                        related_manager = getattr(other, field_name)
                        if instance.pk not in related_manager.values_list('pk', flat=True):
                              related_manager.add(instance)
      return handler

for field in ["synonyms", "derivatives", "compounds"]:
      receiver(m2m_changed, sender=getattr(Word, field).through)(_sync_bidirectional(field))


