
from django.shortcuts import render
import json

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, get_object_or_404
from .models import DiagnosticSession, DiagnosticStep
from django.core.paginator import Paginator

from .services import run_diagnosis 
from .questions import SYMPTOM_QUESTIONS, CONTEXT_QUESTIONS, QUESTION_TEXT


# ---------- Загрузка правил CLIPS с явной UTF-8 ----------
def _render_next(request, session, facts, parent_step):
    result = run_diagnosis(facts)

    if result["diagnoses"]:
        session.finished = True
        session.final_diagnosis = "; ".join(result["diagnoses"])
        session.save()
        return render(request, "result.html", {"diagnoses": result["diagnoses"]})

    if not result["asks"]:
        session.finished = True
        session.final_diagnosis = "Не удалось поставить диагноз по собранным фактам."
        session.save()
        return render(request, "result.html", {"diagnoses": [session.final_diagnosis]})

    qid = result["asks"][0]
    return render(request, "question.html", {
        "session_id": session.id,
        "qid": qid,
        "question_text": QUESTION_TEXT.get(qid, qid),
        "facts": json.dumps(facts),
        "parent_step": parent_step,
    })



@login_required
def start_session(request):
    session = DiagnosticSession.objects.create(user=request.user)
    return render(request, "diagnose.html", {"session_id": session.id})

@login_required
def diagnose(request, session_id):
    session = get_object_or_404(DiagnosticSession, id=session_id, user=request.user)

    if request.method == "GET":
        # Первый вопрос: запускаем CLIPS без фактов
        return _render_next(request, session, facts=[], parent_step=None)

    # POST: пользователь ответил
    qid = request.POST["qid"]
    answer = request.POST["answer"]
    facts = json.loads(request.POST.get("facts", "[]"))
    parent_id = request.POST.get("parent_step") or None

    # Добавляем новый факт
    if qid in CONTEXT_QUESTIONS:
        if answer == "yes":
            facts.append(f"context {qid}")
        else:
            facts.append(f"not-symptom {qid}")  # отрицание контекста
    else:
        if answer == "yes":
            facts.append(f"symptom {qid}")
        else:
            facts.append(f"not-symptom {qid}")

    # Сохраняем шаг
    step = DiagnosticStep.objects.create(
        session=session,
        parent_id=parent_id,
        question_id=qid,
        question_text="",  # можно подставить из справочника
        answer=answer,
        facts_snapshot=facts,
    )

    return _render_next(request, session, facts, parent_step=step.id)
@login_required
def session_history_api(request, session_id):
    session = get_object_or_404(DiagnosticSession, id=session_id, user=request.user)

    page = int(request.GET.get("page", 1))
    size = int(request.GET.get("size", 50))

    steps_qs = session.steps.order_by("created_at")
    paginator = Paginator(steps_qs, size)
    page_obj = paginator.get_page(page)

    steps = [
        {
            "id": s.id,
            "parent": s.parent_id,
            "question_id": s.question_id,
            "question_text": s.question_text,
            "answer": s.answer,
            "facts_snapshot": s.facts_snapshot,
            "created_at": s.created_at.isoformat(),
        }
        for s in page_obj
    ]

    return JsonResponse({
        "session": {
            "id": session.id,
            "created_at": session.created_at.isoformat(),
            "finished": session.finished,
            "final_diagnosis": session.final_diagnosis,
        },
        "steps": steps,
        "page": page_obj.number,
        "pages": paginator.num_pages,
        "total": paginator.count,
    })

@login_required
def api_start(request):
    session = DiagnosticSession.objects.create(user=request.user)
    return JsonResponse({"session_id": session.id})

@login_required
def api_diagnose(request, session_id):
    session = get_object_or_404(DiagnosticSession, id=session_id, user=request.user)

    if request.method == "GET":
        facts = []
        parent_step = None
    else:
        data = json.loads(request.body)
        qid = data["qid"]
        answer = data["answer"]
        facts = data.get("facts", [])
        parent_id = data.get("parent_step") or None

        if qid in CONTEXT_QUESTIONS:
            facts.append(f"context {qid}" if answer == "yes" else f"not-symptom {qid}")
        else:
            facts.append(f"symptom {qid}" if answer == "yes" else f"not-symptom {qid}")

        step = DiagnosticStep.objects.create(
            session=session, parent_id=parent_id,
            question_id=qid, question_text=QUESTION_TEXT.get(qid, qid),
            answer=answer, facts_snapshot=facts,
        )
        parent_step = step.id

    result = run_diagnosis(facts)  # {"diagnoses": [...], "asks": [...]}

    if result["diagnoses"]:
        session.finished = True
        session.final_diagnosis = "; ".join(result["diagnoses"])
        session.save()
        return JsonResponse({
            "type": "result",
            "diagnoses": result["diagnoses"],
            "session_id": session.id,
        })

    qid = result["asks"][0]
    return JsonResponse({
        "type": "question",
        "qid": qid,
        "question_text": QUESTION_TEXT.get(qid, qid),
        "facts": facts,
        "parent_step": parent_step,
    })