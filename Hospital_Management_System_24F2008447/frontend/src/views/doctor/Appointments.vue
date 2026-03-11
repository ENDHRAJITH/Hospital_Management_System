<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-calendar-check me-2 text-primary"></i>Appointments</h4>
    <div class="card p-3">
      <div class="d-flex gap-2 mb-3">
        <select v-model="filterStatus" class="form-select" style="max-width:180px">
          <option value="">All Status</option>
          <option>Booked</option><option>Completed</option><option>Cancelled</option>
        </select>
      </div>
      <div class="table-responsive">
        <table class="table table-hover">
          <thead class="table-light">
            <tr><th>Patient</th><th>Date</th><th>Time</th><th>Reason</th><th>Status</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-for="a in filtered" :key="a.id">
              <td class="fw-semibold">{{ a.patient_name }}</td>
              <td>{{ a.date }}</td>
              <td>{{ a.time }}</td>
              <td class="text-muted small">{{ a.reason || '-' }}</td>
              <td><span class="badge" :class="statusClass(a.status)">{{ a.status }}</span></td>
              <td>
                <button v-if="a.status === 'Booked'" class="btn btn-sm btn-success me-1" @click="openComplete(a)">
                  <i class="bi bi-check-lg"></i> Complete
                </button>
                <button v-if="a.status === 'Booked'" class="btn btn-sm btn-outline-danger" @click="cancelAppt(a.id)">
                  <i class="bi bi-x-lg"></i>
                </button>
                <button v-if="a.status === 'Completed'" class="btn btn-sm btn-outline-info" @click="viewTreatment(a)">
                  <i class="bi bi-eye"></i> View
                </button>
              </td>
            </tr>
            <tr v-if="filtered.length === 0"><td colspan="6" class="text-center text-muted">No appointments found</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Complete Appointment Modal -->
    <div v-if="completeModal" class="modal d-block" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Complete Appointment — {{ selectedAppt?.patient_name }}</h5>
            <button class="btn-close" @click="completeModal=false"></button>
          </div>
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger">{{ formError }}</div>
            <div class="mb-3">
              <label class="form-label">Diagnosis *</label>
              <textarea v-model="treatForm.diagnosis" class="form-control" rows="3" placeholder="Enter diagnosis..."></textarea>
            </div>
            <div class="mb-3">
              <label class="form-label">Prescription</label>
              <textarea v-model="treatForm.prescription" class="form-control" rows="2" placeholder="Medicines, dosage..."></textarea>
            </div>
            <div class="mb-3">
              <label class="form-label">Doctor Notes</label>
              <textarea v-model="treatForm.doctor_notes" class="form-control" rows="2" placeholder="Additional notes..."></textarea>
            </div>
            <div class="mb-3">
              <label class="form-label">Next Visit Date</label>
              <input v-model="treatForm.next_visit" type="date" class="form-control" />
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="completeModal=false">Cancel</button>
            <button class="btn btn-success" @click="submitComplete" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>Mark as Completed
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- View Treatment Modal -->
    <div v-if="viewModal && selectedAppt" class="modal d-block" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Treatment Details</h5>
            <button class="btn-close" @click="viewModal=false"></button>
          </div>
          <div class="modal-body">
            <p><strong>Patient:</strong> {{ selectedAppt.patient_name }}</p>
            <p><strong>Date:</strong> {{ selectedAppt.date }} {{ selectedAppt.time }}</p>
            <hr />
            <p><strong>Diagnosis:</strong> {{ selectedAppt.treatment?.diagnosis }}</p>
            <p><strong>Prescription:</strong> {{ selectedAppt.treatment?.prescription || '-' }}</p>
            <p><strong>Notes:</strong> {{ selectedAppt.treatment?.doctor_notes || '-' }}</p>
            <p><strong>Next Visit:</strong> {{ selectedAppt.treatment?.next_visit || '-' }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../../api'

const appointments = ref([])
const filterStatus = ref('')
const completeModal = ref(false)
const viewModal = ref(false)
const selectedAppt = ref(null)
const formError = ref('')
const saving = ref(false)
const treatForm = ref({ diagnosis: '', prescription: '', doctor_notes: '', next_visit: '' })

const filtered = computed(() => appointments.value.filter(a => !filterStatus.value || a.status === filterStatus.value))

function statusClass(s) { return s === 'Booked' ? 'bg-primary' : s === 'Completed' ? 'bg-success' : 'bg-danger' }

async function load() {
  try {
    const res = await api.get('/doctor/appointments')
    appointments.value = res.data
  } catch (error) {
    console.error('Failed to load appointments:', error)
    appointments.value = []
  }
}

function openComplete(a) {
  selectedAppt.value = a
  treatForm.value = { diagnosis: '', prescription: '', doctor_notes: '', next_visit: '' }
  formError.value = ''
  completeModal.value = true
}

function viewTreatment(a) { selectedAppt.value = a; viewModal.value = true }

async function submitComplete() {
  if (!treatForm.value.diagnosis) { formError.value = 'Diagnosis is required'; return }
  saving.value = true
  try {
    await api.put(`/doctor/appointments/${selectedAppt.value.id}/complete`, treatForm.value)
    completeModal.value = false
    load()
  } catch (e) {
    formError.value = e.response?.data?.error || 'Error'
  } finally { saving.value = false }
}

async function cancelAppt(id) {
  if (confirm('Cancel this appointment?')) {
    try {
      await api.put(`/doctor/appointments/${id}/cancel`)
      load()
    } catch (e) {
      alert(e.response?.data?.error || 'Error cancelling appointment')
    }
  }
}

onMounted(load)
</script>
