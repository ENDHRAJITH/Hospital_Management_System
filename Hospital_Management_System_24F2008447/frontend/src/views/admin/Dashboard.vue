<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-speedometer2 me-2 text-primary"></i>Admin Dashboard</h4>

    <div class="row g-3 mb-4">
      <div class="col-md-3" v-for="stat in stats" :key="stat.label">
        <div class="card p-3 stat-card h-100">
          <div class="d-flex align-items-center">
            <div class="rounded-circle p-3 me-3" :class="stat.bg">
              <i :class="stat.icon" class="fs-4 text-white"></i>
            </div>
            <div>
              <div class="text-muted small">{{ stat.label }}</div>
              <div class="fw-bold fs-4">{{ stat.value }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row g-3">
      <div class="col-md-6">
        <div class="card p-3">
          <h6 class="fw-bold mb-3">Appointment Status</h6>
          <canvas ref="chartRef" height="200"></canvas>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card p-3">
          <h6 class="fw-bold mb-3">Recent Appointments</h6>
          <div v-if="recentAppts.length === 0" class="text-muted">No appointments yet</div>
          <div v-for="a in recentAppts.slice(0,5)" :key="a.id" class="d-flex justify-content-between align-items-center py-2 border-bottom">
            <div>
              <div class="fw-semibold small">{{ a.patient_name }}</div>
              <div class="text-muted small">Dr. {{ a.doctor_name }} — {{ a.date }} {{ a.time }}</div>
            </div>
            <span class="badge" :class="statusClass(a.status)">{{ a.status }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import api from '../../api'

const data = ref({})
const recentAppts = ref([])
const chartRef = ref(null)
let chartInstance = null

const stats = computed(() => [
  { label: 'Total Doctors', value: data.value.total_doctors || 0, icon: 'bi bi-person-badge', bg: 'bg-primary' },
  { label: 'Total Patients', value: data.value.total_patients || 0, icon: 'bi bi-people', bg: 'bg-success' },
  { label: 'Total Appointments', value: data.value.total_appointments || 0, icon: 'bi bi-calendar-check', bg: 'bg-info' },
  { label: 'Completed', value: data.value.completed || 0, icon: 'bi bi-check-circle', bg: 'bg-warning' },
])

function statusClass(s) {
  return s === 'Booked' ? 'bg-primary' : s === 'Completed' ? 'bg-success' : 'bg-danger'
}

async function load() {
  try {
    const [dashRes, apptRes] = await Promise.all([
      api.get('/admin/dashboard'),
      api.get('/admin/appointments')
    ])
    data.value = dashRes.data
    recentAppts.value = apptRes.data.slice(0, 10)

    if (chartRef.value && window.Chart) {
      if (chartInstance) chartInstance.destroy()
      chartInstance = new window.Chart(chartRef.value, {
        type: 'doughnut',
        data: {
          labels: ['Booked', 'Completed', 'Cancelled'],
          datasets: [{
            data: [data.value.booked || 0, data.value.completed || 0, data.value.cancelled || 0],
            backgroundColor: ['#0d6efd', '#198754', '#dc3545']
          }]
        },
        options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
      })
    }
  } catch (error) {
    console.error('Failed to load dashboard:', error)
    data.value = {}
    recentAppts.value = []
  }
}

onMounted(load)
</script>
