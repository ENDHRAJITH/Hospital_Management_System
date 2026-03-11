<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-calendar-check me-2 text-primary"></i>My Appointments</h4>
    <div class="card p-3">
      <div v-if="success" class="alert alert-success">{{ success }}</div>
      <div class="table-responsive">
        <table class="table table-hover">
          <thead class="table-light">
            <tr><th>Doctor</th><th>Specialization</th><th>Date</th><th>Time</th><th>Reason</th><th>Status</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-for="a in appointments" :key="a.id">
              <td class="fw-semibold">Dr. {{ a.doctor_name }}</td>
              <td>{{ a.doctor_specialization }}</td>
              <td>{{ a.date }}</td>
              <td>{{ a.time }}</td>
              <td class="text-muted small">{{ a.reason || '-' }}</td>
              <td><span class="badge" :class="statusClass(a.status)">{{ a.status }}</span></td>
              <td>
                <button v-if="a.status === 'Booked'" class="btn btn-sm btn-outline-warning me-1" @click="openReschedule(a)">Reschedule</button>
                <button v-if="a.status === 'Booked'" class="btn btn-sm btn-outline-danger" @click="cancelAppt(a.id)">Cancel</button>
              </td>
            </tr>
            <tr v-if="appointments.length === 0"><td colspan="7" class="text-center text-muted">No appointments found</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Reschedule Modal -->
    <div v-if="rescheduleModal && selected" class="modal d-block" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Reschedule Appointment</h5>
            <button class="btn-close" @click="rescheduleModal=false"></button>
          </div>
          <div class="modal-body">
            <div v-if="reschedError" class="alert alert-danger">{{ reschedError }}</div>
            <p class="text-muted">Current: Dr. {{ selected.doctor_name }} on {{ selected.date }} at {{ selected.time }}</p>
            <div class="mb-3">
              <label class="form-label">New Date</label>
              <input v-model="reschedForm.date" type="date" class="form-control" :min="today" @change="loadReschedSlots" />
            </div>
            <div class="mb-3" v-if="reschedSlots.length">
              <label class="form-label">New Time Slot</label>
              <div class="d-flex flex-wrap gap-2">
                <button v-for="slot in reschedSlots" :key="slot.time"
                  class="btn btn-sm"
                  :class="slot.available ? (reschedForm.time === slot.time ? 'btn-primary' : 'btn-outline-primary') : 'btn-outline-secondary'"
                  :disabled="!slot.available"
                  @click="reschedForm.time = slot.time">
                  {{ slot.time }}
                </button>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="rescheduleModal=false">Cancel</button>
            <button class="btn btn-warning" @click="submitReschedule" :disabled="!reschedForm.date || !reschedForm.time">Reschedule</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const appointments = ref([])
const success = ref('')
const rescheduleModal = ref(false)
const selected = ref(null)
const reschedForm = ref({ date: '', time: '' })
const reschedSlots = ref([])
const reschedError = ref('')
const today = new Date().toISOString().split('T')[0]

function statusClass(s) { return s === 'Booked' ? 'bg-primary' : s === 'Completed' ? 'bg-success' : 'bg-danger' }

async function load() {
  const res = await api.get('/patient/appointments')
  appointments.value = res.data
}

function openReschedule(a) {
  selected.value = a
  reschedForm.value = { date: a.date, time: '' }
  reschedSlots.value = []
  reschedError.value = ''
  rescheduleModal.value = true
}

async function loadReschedSlots() {
  if (!reschedForm.value.date || !selected.value) return
  try {
    const res = await api.get(`/patient/doctors/${selected.value.doctor_id}/slots`, { params: { date: reschedForm.value.date } })
    reschedSlots.value = res.data.slots
  } catch (e) {
    reschedError.value = 'Failed to load available slots'
  }
}

async function submitReschedule() {
  reschedError.value = ''
  try {
    await api.put(`/patient/appointments/${selected.value.id}`, reschedForm.value)
    rescheduleModal.value = false
    success.value = 'Appointment rescheduled!'
    setTimeout(() => success.value = '', 3000)
    load()
  } catch (e) { reschedError.value = e.response?.data?.error || 'Error' }
}

async function cancelAppt(id) {
  if (confirm('Cancel this appointment?')) {
    try {
      await api.put(`/patient/appointments/${id}/cancel`)
      success.value = 'Appointment cancelled'
      setTimeout(() => success.value = '', 3000)
      load()
    } catch (e) {
      success.value = ''
      alert(e.response?.data?.error || 'Error cancelling appointment')
    }
  }
}

onMounted(load)
</script>
