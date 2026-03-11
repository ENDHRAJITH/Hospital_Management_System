<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-download me-2 text-primary"></i>Export Treatment Data</h4>
    <div class="card p-4" style="max-width:600px">
      <p class="text-muted mb-4">
        Export your complete treatment history as a CSV file. This includes all appointments, diagnoses, prescriptions, and doctor notes.
      </p>
      <div v-if="error" class="alert alert-danger">{{ error }}</div>

      <button class="btn btn-primary mb-4" @click="triggerExport" :disabled="exporting">
        <span v-if="exporting" class="spinner-border spinner-border-sm me-2"></span>
        <i v-else class="bi bi-file-earmark-spreadsheet me-2"></i>
        Start Export
      </button>

      <h6 class="fw-bold mb-3">Export Jobs</h6>
      <div v-if="jobs.length === 0" class="text-muted">No export jobs yet</div>
      <div v-for="job in jobs" :key="job.id" class="d-flex justify-content-between align-items-center p-3 border rounded mb-2">
        <div>
          <div class="fw-semibold small">Export #{{ job.id }}</div>
          <div class="text-muted small">{{ new Date(job.created_at).toLocaleString() }}</div>
        </div>
        <div class="d-flex align-items-center gap-2">
          <span class="badge" :class="statusClass(job.status)">{{ job.status }}</span>
          <button v-if="job.status === 'pending' || job.status === 'processing'" class="btn btn-sm btn-outline-secondary" @click="checkStatus(job.id)">
            <i class="bi bi-arrow-clockwise"></i>
          </button>
          <button v-if="job.status === 'completed'" class="btn btn-sm btn-success" @click="downloadFile(job.id)" :disabled="downloading[job.id]">
            <span v-if="downloading[job.id]" class="spinner-border spinner-border-sm me-1"></span>
            <i v-else class="bi bi-download me-1"></i>Download
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const jobs = ref([])
const exporting = ref(false)
const downloading = ref({})
const error = ref('')

function statusClass(s) {
  return { pending: 'bg-warning', processing: 'bg-info', completed: 'bg-success', failed: 'bg-danger' }[s] || 'bg-secondary'
}

async function triggerExport() {
  exporting.value = true; error.value = ''
  try {
    const res = await api.post('/patient/export')
    jobs.value.unshift({ id: res.data.job_id, status: 'pending', created_at: new Date().toISOString() })
  } catch (e) {
    error.value = e.response?.data?.error || 'Export failed'
  } finally { exporting.value = false }
}

async function checkStatus(jobId) {
  try {
    const res = await api.get(`/patient/export/status/${jobId}`)
    const idx = jobs.value.findIndex(j => j.id === jobId)
    if (idx !== -1) jobs.value[idx] = res.data
  } catch (e) {
    error.value = 'Failed to check export status'
  }
}

async function downloadFile(jobId) {
  downloading.value[jobId] = true
  try {
    const response = await api.get(`/patient/export/download/${jobId}`, {
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `patient_treatments_${jobId}.csv`)
    document.body.appendChild(link)
    link.click()
    link.parentNode.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (e) {
    error.value = e.response?.data?.error || 'Download failed'
  } finally {
    downloading.value[jobId] = false
  }
}

onMounted(async () => {
  // No endpoint to list all jobs, so just start empty
})
</script>
