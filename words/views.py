import random
from django.shortcuts import get_object_or_404, render, redirect
from django.db.models import Q
from .models import SentenceQuiz, Word
from django.core.paginator import Paginator  

def home(request):
    return render(request, "words/base.html")

def word_list(request):
    # 검색어 처리
    query = request.GET.get("q", "")
    qs = Word.objects.all().order_by("-created_at")  # 최신순 정렬

    if query:
        qs = qs.filter(Q(english__icontains=query) | Q(korean__icontains=query))

    # 페이지네이션 (10개씩)
    paginator = Paginator(qs, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "words/word_list.html", {
        "page_obj": page_obj,
        "query": query,
    })


def word_detail(request, pk):
    word = get_object_or_404(Word, pk=pk)
    return render(request, "words/word_detail.html", {"word": word})

def quiz_home(request):
    request.session.setdefault("asked_ids", [])
    return render(request, "words/quiz_home.html")

def quiz_question(request):
    asked_ids = request.session.get("asked_ids", [])
    direction = request.GET.get("direction") or request.session.get("quiz_direction", "en2ko")
    # direction을 세션에 저장 (홈에서 선택 시)
    if "direction" in request.GET:
        request.session["quiz_direction"] = direction

    if Word.objects.count() < 4:
        return render(request, "words/quiz_error.html", {"msg": "퀴즈를 위해 최소 4개 이상의 단어가 필요합니다."})

    candidates = Word.objects.exclude(pk__in=asked_ids)
    if not candidates.exists():
        asked_ids = []
        request.session["asked_ids"] = asked_ids
        candidates = Word.objects.all()

    question_word = candidates.order_by("?").first()
    if direction == "ko2en":
        distractors = Word.objects.exclude(pk=question_word.pk).order_by("?")[:3]
        options = [question_word.english] + [d.english for d in distractors]
        random.shuffle(options)
        correct_index = options.index(question_word.english)
        # 유의어(영어) 리스트
        synonyms = question_word.synonyms.all()
    else:
        distractors = Word.objects.exclude(pk=question_word.pk).order_by("?")[:3]
        options = [question_word.korean] + [d.korean for d in distractors]
        random.shuffle(options)
        correct_index = options.index(question_word.korean)
        synonyms = None

    request.session["current_question"] = {
        "word_id": question_word.pk,
        "options": options,
        "correct_index": correct_index,
        "direction": direction,
    }
    asked_ids.append(question_word.pk)
    request.session["asked_ids"] = asked_ids

    return render(request, "words/quiz_question.html", {
        "direction": direction,
        "english": question_word.english,
        "korean": question_word.korean,
        "options": options,
        "synonyms": synonyms,
    })

def quiz_answer(request):
    if request.method != "POST":
        return redirect("words:quiz_question")

    chosen = request.POST.get("choice")
    try:
        chosen_index = int(chosen)
    except (TypeError, ValueError):
        return redirect("words:quiz_question")

    state = request.session.get("current_question")
    if not state:
        return redirect("words:quiz_question")

    word = get_object_or_404(Word, pk=state["word_id"])
    is_correct = (chosen_index == state["correct_index"])

    word.memorized = True if is_correct else False
    word.save(update_fields=["memorized"])

    request.session["current_question"] = None

    return render(request, "words/quiz_result.html", {
        "word": word,
        "is_correct": is_correct,
        "correct_meaning": word.korean,
    })

def sentence_quiz_home(request):
    quizzes = SentenceQuiz.objects.all()
    return render(request, "words/sentence_quiz_home.html", {"quizzes": quizzes})

def sentence_quiz_add(request):
    if request.method == "POST":
        pre_text = request.POST.get("pre_text")
        answer_text = request.POST.get("answer_text")  # 텍스트 입력으로 받은 정답
        post_text = request.POST.get("post_text")
        options = request.POST.getlist("options")  # 여러 input[name="options"] 값들을 리스트로 가져옴

        # SentenceQuiz 객체 생성
        quiz = SentenceQuiz.objects.create(
            pre_text=pre_text,
            answer=answer_text,
            post_text=post_text,
            options=options,
        )

        return redirect("words:sentence_quiz_home")

    # GET 요청일 때는 입력 폼만 보여줌
    return render(request, "words/sentence_quiz_add.html")


def sentence_quiz_edit(request, pk):
    quiz = get_object_or_404(SentenceQuiz, pk=pk)

    if request.method == "POST":
        quiz.pre_text = request.POST.get("pre_text")
        quiz.answer = request.POST.get("answer")
        quiz.post_text = request.POST.get("post_text")
        # options 리스트를 받아서 빈 값은 제외
        options = [opt.strip() for opt in request.POST.getlist("options") if opt.strip()]
        quiz.options = options

        quiz.save()
        return redirect("words:sentence_quiz_home")

    return render(request, "words/sentence_quiz_edit.html", {"quiz": quiz})


def sentence_quiz_play(request):
    # 아직 풀지 않은 문제 중 가장 오래된 것 하나 가져오기
    quiz = SentenceQuiz.objects.filter(solved__isnull=True).order_by("created_at").first()

    if not quiz:
        # 모든 문제를 다 풀었을 경우
        return render(request, "words/sentence_quiz_error.html", {"msg": "풀지 않은 문제가 없습니다."})

    if request.method == "POST":
        chosen = request.POST.get("choice")
        try:
            chosen_index = int(chosen)
        except (TypeError, ValueError):
            return redirect("words:sentence_quiz_play")

        options = quiz.options
        is_correct = (options[chosen_index] == quiz.answer)

        # 정답 여부에 따라 solved 필드 갱신
        quiz.solved = True if is_correct else False
        quiz.save(update_fields=["solved"])

        return render(request, "words/sentence_quiz_result.html", {
            "quiz": quiz,
            "is_correct": is_correct,
            "correct_answer": quiz.answer,
        })

    return render(request, "words/sentence_quiz_play.html", {"quiz": quiz})
