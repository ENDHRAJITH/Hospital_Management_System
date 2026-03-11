<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-search me-2 text-primary"></i>Find Doctors</h4>

    <div class="card p-3 mb-4">
      <div class="row g-2">
        <div class="col-md-5">
          <input v-model="searchName" class="form-control" placeholder="Search by doctor name..." @input="search" />
        </div>
        <div class="col-md-5">
          <input v-model="searchSpec" class="form-control" placeholder="Search by specialization..." @input="search" />
        </div>
        <div class="col-md-2">
          <button class="btn btn-primary w-100" @click="search">Search</button>
        </div>
      </div>
    </div>

    <div v-if="loading" class="text-center py-4"><div class="spinner-border text-primary"></div></div>

    <div class="row g-3" v-else>
      <div class="col-md-6" v-for="doc in doctors" :key="doc.id">
        <div class="card p-3 h-100">
          <div class="d-flex align-items-start mb-2">
            <div class="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center me-3 flex-shrink-0" style="width:50px;height:50px;font-size:1.2rem">
              {{ doc.full_name[0] }}
            </div>
            <div class="flex-grow-1">
              <h6 class="fw-bold mb-1">Dr. {{ doc.full_name }}</h6>
              <div class="text-primary small">{{ doc.specialization }}</div>
              <div class="text-muted small">{{ doc.qualification || '' }} {{ doc.experience_years ? `· ${doc.experience_years} yrs exp` : '' }}</div>
              <div v-if="doc.department_name" class="badge bg-light text-dark border mt-1">{{ doc.department_name }}</div>
            </div>
          </div>
          <p v-if="doc.bio" class="text-muted small mb-2">{{ doc.bio }}</p>
          <div class="mb-2">
            <strong class="small">Available Days:</strong>
            <div v-if="doc.availability.length === 0" class="text-muted small">No availability set</div>
            <div class="d-flex flex-wrap gap-1 mt-1">
              <span v-for="a in doc.availability" :key="a.id" class="badge bg-success small">
                {{ formatDate(a.date) }}
              </span>
            </div>
          </div>
          <button class="btn btn-primary btn-sm mt-auto" @click="openBook(doc)" :disabled="doc.availability.length === 0">
            <i class="bi bi-calendar-plus me-1"></i>Book Appointment
          </button>
        </div>
      </div>
      <div v-if="doctors.length === 0 && !loading" class="col-12 text-center text-muted py-5">
        <i class="bi bi-person-badge fs-1"></i>
        <p class="mt-2">No doctors found. Try different search terms.</p>
      </div>
    </div>

    <!-- Book Modal -->
    <div v-if="bookModal" class="modal d-block" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Book Appointment — Dr. {{ selectedDoc?.full_name }}</h5>
            <button class="btn-close" @click="bookModal=false"></button>
          </div>
          <div class="modal-body">
            <div v-if="bookError" class="alert alert-danger">{{ bookError }}</div>
            <div v-if="bookSuccess" class="alert alert-success">{{ bookSuccess }}</div>
            <div class="mb-3">
              <label class="form-label">Select Date *</label>
              <select v-model="bookForm.date" class="form-select" @change="loadSlots">
                <option value="">Choose available date</option>
                <option v-for="a in selectedDoc?.availability" :key="a.id" :value="a.date">
                  {{ formatDate(a.date) }} ({{ a.start_time }} - {{ a.end_time }})
                </option>
              </select>
            </div>
            <div class="mb-3" v-if="slots.length">
              <label class="form-label">Select Time Slot *</label>
              <div class="d-flex flex-wrap gap-2">
                <button v-for="slot in slots" :key="slot.time"
                  class="btn btn-sm"
                  :class="slot.available ? (bookForm.time === slot.time ? 'btn-primary' : 'btn-outline-primary') : 'btn-outline-secondary'"
                  :disabled="!slot.available"
                  @click="bookForm.time = slot.time">
                  {{ slot.time }}
                </button>
              </div>
            </div>
            <div class="mb-3">
              <label class="form-label">Reason for Visit</label>
              <textarea v-model="bookForm.reason" class="form-control" rows="2" placeholder="Brief reason..."></textarea>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="bookModal=false">Cancel</button>
            <button class="btn btn-primary" @click="confirmBook" :disabled="booking || !bookForm.date || !bookForm.time">
              <span v-if="booking" class="spinner-border spinner-border-sm me-1"></span>
              Confirm Booking
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../../api'

const route = useRoute()
const doctors = ref([])
const loading = ref(false)
const searchName = ref('')
const searchSpec = ref(route.query.spec || '')
const bookModal = ref(false)
const selectedDoc = ref(null)
const bookForm = ref({ date: '', time: '', reason: '' })
const slots = ref([])
const bookError = ref('')
const bookSuccess = ref('')
const booking = ref(false)

function formatDate(d) {
  return new Date(d + 'T00:00:00').toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })
}

async function search() {
  loading.value = true
  try {
    const res = await api.get('/patient/doctors', { params: { name: searchName.value, specialization: searchSpec.value } })
    doctors.value = res.data
  } catch (error) {
    console.error('Failed to search doctors:', error)
    doctors.value = []
  } finally { loading.value = false }
}

function openBook(doc) {
  selectedDoc.value = doc
  bookForm.value = { date: '', time: '', reason: '' }
  slots.value = []
  bookError.value = ''
  bookSuccess.value = ''
  bookModal.value = true
}

async function loadSlots() {
  if (!bookForm.value.date) return
  try {
    const res = await api.get(`/patient/doctors/${selectedDoc.value.id}/slots`, { params: { date: bookForm.value.date } })
    slots.value = res.data.slots
    bookForm.value.time = ''
  } catch (e) {
    bookError.value = e.response?.data?.error || 'Failed to load available slots'
  }
}

async function confirmBook() {
  bookError.value = ''; booking.value = true
  try {
    await api.post('/patient/appointments', {
      doctor_id: selectedDoc.value.id,
      date: bookForm.value.date,
      time: bookForm.value.time,
      reason: bookForm.value.reason
    })
    bookSuccess.value = 'Appointment booked successfully!'
    setTimeout(() => { bookModal.value = false }, 1500)
  } catch (e) {
    bookError.value = e.response?.data?.error || 'Booking failed'
  } finally { booking.value = false }
}

onMounted(search)
</script>
