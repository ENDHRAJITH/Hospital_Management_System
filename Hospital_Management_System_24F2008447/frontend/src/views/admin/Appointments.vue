<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-calendar-check me-2 text-primary"></i>All Appointments</h4>
    <div class="card p-3">
      <div class="d-flex gap-2 mb-3">
        <input v-model="search" class="form-control" placeholder="Search by patient or doctor..." />
        <select v-model="filterStatus" class="form-select" style="width:160px">
          <option value="">All Status</option>
          <option>Booked</option><option>Completed</option><option>Cancelled</option>
        </select>
      </div>
      <div class="table-responsive">
        <table class="table table-hover">
          <thead class="table-light">
            <tr><th>Patient</th><th>Doctor</th><th>Specialization</th><th>Date</th><th>Time</th><th>Status</th><th>Reason</th></tr>
          </thead>
          <tbody>
            <tr v-for="a in filtered" :key="a.id">
              <td>{{ a.patient_name }}</td>
              <td>Dr. {{ a.doctor_name }}</td>
              <td>{{ a.doctor_specialization }}</td>
              <td>{{ a.date }}</td>
              <td>{{ a.time }}</td>
              <td><span class="badge" :class="statusClass(a.status)">{{ a.status }}</span></td>
              <td class="text-muted small">{{ a.reason || '-' }}</td>
            </tr>
            <tr v-if="filtered.length === 0"><td colspan="7" class="text-center text-muted">No appointments found</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../../api'

const appointments = ref([])
const search = ref('')
const filterStatus = ref('')

const filtered = computed(() => appointments.value.filter(a => {
  const q = search.value.toLowerCase()
  const matchQ = !q || a.patient_name?.toLowerCase().includes(q) || a.doctor_name?.toLowerCase().includes(q)
  const matchS = !filterStatus.value || a.status === filterStatus.value
  return matchQ && matchS
}))

function statusClass(s) {
  return s === 'Booked' ? 'bg-primary' : s === 'Completed' ? 'bg-success' : 'bg-danger'
}

async function load() {
  try {
    const res = await api.get('/admin/appointments')
    appointments.value = res.data
  } catch (error) {
    console.error('Failed to load appointments:', error)
    appointments.value = []
  }
}

onMounted(load)
</script>
