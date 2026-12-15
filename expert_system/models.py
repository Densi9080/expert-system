from django.db import models

# Create your models here.
# models.py
from django.contrib.auth.models import User

class DiagnosticSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="diagnostic_sessions")
    final_chain = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    finished = models.BooleanField(default=False)
    final_diagnosis = models.TextField(blank=True)

class DiagnosticStep(models.Model):
    session = models.ForeignKey(DiagnosticSession, on_delete=models.CASCADE, related_name="steps")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="children")
    question_id = models.CharField(max_length=100)   # например, "ping-fails"
    fired_rules = models.JSONField(default=list)
    question_text = models.TextField()
    answer = models.CharField(max_length=10)          # "yes" / "no"
    facts_snapshot = models.JSONField(default=list)  # все факты на этот момент
    created_at = models.DateTimeField(auto_now_add=True)