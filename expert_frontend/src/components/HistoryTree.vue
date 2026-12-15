<template>
  <div class="history">
    <h2>История шагов</h2>
    <p v-if="steps.length === 0">Шагов пока нет.</p>
    <ul v-else>
      <li v-for="s in steps" :key="s.id" class="step">
        <div class="row">
          <span class="qid">#{{ s.id }}</span>
          <span class="question">{{ s.question_text || s.question_id }}</span>
        </div>
        <div class="row">
          <span class="answer" :class="s.answer">{{ s.answer === "yes" ? "Да" : "Нет" }}</span>
          <span v-if="s.parent" class="parent">→ родитель #{{ s.parent }}</span>
        </div>

        <details v-if="s.fired_rules && s.fired_rules.length">
          <summary>Сработавшие правила ({{ s.fired_rules.length }})</summary>
          <ol class="rules">
            <li v-for="(r, i) in s.fired_rules" :key="i">
              <span class="rule-name">{{ r.rule }}</span>
              <span class="salience">salience {{ r.salience }}</span>
            </li>
          </ol>
        </details>

        <details>
          <summary>Факты на шаге</summary>
          <pre>{{ JSON.stringify(s.facts_snapshot, null, 2) }}</pre>
        </details>
      </li>
    </ul>
  </div>
</template>

<script setup>
defineProps({ steps: { type: Array, default: () => [] } });
</script>

<style scoped>
.history { margin-top: 24px; }
.step { border: 1px solid #ddd; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
.row { display: flex; gap: 10px; align-items: center; margin-bottom: 4px; }
.qid { color: #888; font-size: 12px; }
.question { font-weight: 600; }
.answer { padding: 2px 8px; border-radius: 4px; font-size: 12px; }
.answer.yes { background: #dcfce7; color: #166534; }
.answer.no { background: #fee2e2; color: #991b1b; }
.parent { color: #666; font-size: 12px; }
pre { background: #f5f5f5; padding: 8px; border-radius: 6px; overflow: auto; font-size: 12px; }
.rules { margin: 8px 0 0; padding-left: 20px; font-size: 13px; }
.rule-name { font-family: monospace; }
.salience { color: #888; font-size: 11px; margin-left: 8px; }
</style>