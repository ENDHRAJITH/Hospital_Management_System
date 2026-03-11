<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-clock-history me-2 text-primary"></i>Treatment History</h4>
    <div v-if="history.length === 0" class="text-center text-muted py-5">
      <i class="bi bi-clipboard-x fs-1"></i>
      <p class="mt-2">No treatment history found</p>
    </div>
    <div v-for="a in history" :key="a.id" class="card p-4 mb-3">
      <div class="d-flex justify-content-between align-items-start mb-3">
        <div>
          <h6 class="fw-bold mb-1">Dr. {{ a.doctor_name }}</h6>
          <div class="text-muted">{{ a.doctor_specialization }}</div>
        </div>
        <div class="text-end">
          <div class="fw-semibold">{{ a.date }}</div>
          <div class="text-muted small">{{ a.time }}</div>
          <span class="badge bg-success">Completed</span>
        </div>
      </div>
      <div v-if="a.treatment" class="row g-3">
        <div class="col-md-4">
          <div class="p-3 bg-light rounded">
            <div class="small text-muted mb-1"><i class="bi bi-clipboard2-pulse me-1"></i>Diagnosis</div>
            <div>{{ a.treatment.diagnosis }}</div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="p-3 bg-light rounded">
            <div class="small text-muted mb-1"><i class="bi bi-capsule me-1"></i>Prescription</div>
            <div>{{ a.treatment.prescription || 'None prescribed' }}</div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="p-3 bg-light rounded">
            <div class="small text-muted mb-1"><i class="bi bi-journal-text me-1"></i>Doctor Notes</div>
            <div>{{ a.treatment.doctor_notes || 'No notes' }}</div>
          </div>
        </div>
        <div class="col-12" v-if="a.treatment.next_visit">
          <div class="alert alert-info mb-0 py-2">
            <i class="bi bi-calendar-event me-2"></i>
            <strong>Next Visit Suggested:</strong> {{ a.treatment.next_visit }}
          </div>
        </div>
      </div>
      <div v-if="a.reason" class="mt-2 text-muted small">
        <strong>Reason for visit:</strong> {{ a.reason }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const history = ref([])
onMounted(async () => {
  try {
    const res = await api.get('/patient/history')
    history.value = res.data
  } catch (error) {
    console.error('Failed to load history:', error)
    history.value = []
  }
})
</script>
