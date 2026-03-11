<template>
  <div>
    <h4 class="fw-bold mb-4">
      <i class="bi bi-speedometer2 me-2 text-primary"></i>
      Welcome, {{ data.patient?.full_name || 'Patient' }}!
    </h4>

    <!-- Departments -->
    <h6 class="fw-bold mb-2">Specializations Available</h6>
    <div class="d-flex flex-wrap gap-2 mb-4">
      <router-link v-for="d in data.departments" :key="d.id" :to="`/patient/doctors?spec=${d.name}`" class="badge bg-primary text-decoration-none fs-6 px-3 py-2">
        {{ d.name }}
      </router-link>
    </div>

    <div class="row g-3">
      <div class="col-md-7">
        <div class="card p-3">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h6 class="fw-bold mb-0">Upcoming Appointments</h6>
            <router-link to="/patient/doctors" class="btn btn-sm btn-primary">
              <i class="bi bi-plus-lg me-1"></i>Book New
            </router-link>
          </div>
          <div v-if="!data.upcoming_appointments?.length" class="text-muted text-center py-3">
            No upcoming appointments
          </div>
          <div v-for="a in data.upcoming_appointments" :key="a.id" class="d-flex justify-content-between align-items-center py-2 border-bottom">
            <div>
              <div class="fw-semibold">Dr. {{ a.doctor_name }}</div>
              <div class="text-muted small">{{ a.doctor_specialization }} — {{ a.date }} at {{ a.time }}</div>
            </div>
            <span class="badge bg-primary">{{ a.status }}</span>
          </div>
        </div>
      </div>
      <div class="col-md-5">
        <div class="card p-3">
          <h6 class="fw-bold mb-3">Recent Treatment History</h6>
          <div v-if="!data.past_appointments?.length" class="text-muted text-center py-3">No past appointments</div>
          <div v-for="a in data.past_appointments?.slice(0,4)" :key="a.id" class="py-2 border-bottom">
            <div class="d-flex justify-content-between">
              <div class="fw-semibold small">Dr. {{ a.doctor_name }}</div>
              <span class="badge bg-success">Completed</span>
            </div>
            <div class="text-muted small">{{ a.date }}</div>
            <div v-if="a.treatment" class="small mt-1 text-truncate">{{ a.treatment.diagnosis }}</div>
          </div>
          <router-link to="/patient/history" class="btn btn-sm btn-outline-primary mt-2 w-100">View All History</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const data = ref({ departments: [], upcoming_appointments: [], past_appointments: [] })

onMounted(async () => {
  try {
    const res = await api.get('/patient/dashboard')
    data.value = res.data
  } catch (error) {
    console.error('Failed to load dashboard:', error)
    data.value = { departments: [], upcoming_appointments: [], past_appointments: [] }
  }
})
</script>
