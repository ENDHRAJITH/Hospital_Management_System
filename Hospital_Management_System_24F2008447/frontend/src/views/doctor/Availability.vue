<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-calendar3 me-2 text-primary"></i>My Availability</h4>
    <p class="text-muted mb-4">Set your availability for the next 7 days.</p>
    <div class="card p-4 mb-4">
      <h6 class="fw-bold mb-3">Add / Update Availability</h6>
      <div v-if="formError" class="alert alert-danger">{{ formError }}</div>
      <div v-if="formSuccess" class="alert alert-success">{{ formSuccess }}</div>
      <div class="row g-3">
        <div class="col-md-3">
          <label class="form-label">Date *</label>
          <input v-model="form.date" type="date" class="form-control" :min="today" :max="maxDate" />
        </div>
        <div class="col-md-3">
          <label class="form-label">Start Time *</label>
          <input v-model="form.start_time" type="time" class="form-control" />
        </div>
        <div class="col-md-3">
          <label class="form-label">End Time *</label>
          <input v-model="form.end_time" type="time" class="form-control" />
        </div>
        <div class="col-md-3">
          <label class="form-label">Max Appointments</label>
          <input v-model.number="form.max_appointments" type="number" class="form-control" min="1" max="50" />
        </div>
      </div>
      <button class="btn btn-primary mt-3" @click="save" :disabled="saving">
        <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>
        Save Availability
      </button>
    </div>

    <div class="card p-3">
      <h6 class="fw-bold mb-3">Current Schedule (Next 7 Days)</h6>
      <div v-if="availabilities.length === 0" class="text-muted">No availability set for next 7 days</div>
      <div class="row g-3">
        <div class="col-md-4" v-for="a in availabilities" :key="a.id">
          <div class="card border p-3">
            <div class="d-flex justify-content-between align-items-start">
              <div>
                <div class="fw-bold">{{ formatDate(a.date) }}</div>
                <div class="text-muted small">{{ a.start_time }} — {{ a.end_time }}</div>
                <div class="text-muted small">Max: {{ a.max_appointments }} appointments</div>
              </div>
              <div class="d-flex gap-1">
                <span class="badge" :class="a.is_available ? 'bg-success' : 'bg-secondary'">
                  {{ a.is_available ? 'Available' : 'Unavailable' }}
                </span>
                <button class="btn btn-sm btn-outline-danger" @click="remove(a.id)">
                  <i class="bi bi-trash"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const availabilities = ref([])
const formError = ref('')
const formSuccess = ref('')
const saving = ref(false)
const today = new Date().toISOString().split('T')[0]
const maxDate = new Date(Date.now() + 7 * 86400000).toISOString().split('T')[0]
const form = ref({ date: '', start_time: '09:00', end_time: '17:00', max_appointments: 10 })

function formatDate(d) {
  return new Date(d).toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })
}

async function load() {
  try {
    const res = await api.get('/doctor/availability')
    availabilities.value = res.data
  } catch (error) {
    console.error('Failed to load availability:', error)
    availabilities.value = []
  }
}

async function save() {
  formError.value = ''; formSuccess.value = ''
  if (!form.value.date || !form.value.start_time || !form.value.end_time) {
    formError.value = 'Date, start and end time required'; return
  }
  if (form.value.start_time >= form.value.end_time) {
    formError.value = 'End time must be after start time'; return
  }
  saving.value = true
  try {
    await api.post('/doctor/availability', form.value)
    formSuccess.value = 'Availability saved!'
    form.value = { date: '', start_time: '09:00', end_time: '17:00', max_appointments: 10 }
    load()
  } catch (e) {
    formError.value = e.response?.data?.error || 'Error'
  } finally { saving.value = false }
}

async function remove(id) {
  if (confirm('Remove this availability?')) {
    try {
      await api.delete(`/doctor/availability/${id}`)
      load()
    } catch (e) {
      alert(e.response?.data?.error || 'Error removing availability')
    }
  }
}

onMounted(load)
</script>
