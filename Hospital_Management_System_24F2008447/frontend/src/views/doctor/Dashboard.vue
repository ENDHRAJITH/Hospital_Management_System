<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-speedometer2 me-2 text-primary"></i>Doctor Dashboard</h4>

    <div class="row g-3 mb-4">
      <div class="col-md-3" v-for="s in statCards" :key="s.label">
        <div class="card p-3">
          <div class="d-flex align-items-center">
            <div class="rounded-circle p-3 me-3" :class="s.bg">
              <i :class="s.icon" class="fs-4 text-white"></i>
            </div>
            <div>
              <div class="text-muted small">{{ s.label }}</div>
              <div class="fw-bold fs-4">{{ s.value }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row g-3">
      <div class="col-md-7">
        <div class="card p-3">
          <h6 class="fw-bold mb-3">Today's Appointments</h6>
          <div v-if="data.today_appointments?.length === 0" class="text-muted">No appointments today</div>
          <div v-for="a in data.today_appointments" :key="a.id" class="d-flex justify-content-between align-items-center py-2 border-bottom">
            <div>
              <div class="fw-semibold">{{ a.patient_name }}</div>
              <div class="text-muted small">{{ a.time }} — {{ a.reason || 'General consultation' }}</div>
            </div>
            <span class="badge" :class="statusClass(a.status)">{{ a.status }}</span>
          </div>
        </div>
      </div>
      <div class="col-md-5">
        <div class="card p-3">
          <h6 class="fw-bold mb-3">Week Overview</h6>
          <div v-for="a in data.week_appointments?.slice(0,6)" :key="a.id" class="d-flex justify-content-between py-1 border-bottom">
            <div class="small">
              <span class="fw-semibold">{{ a.patient_name }}</span>
              <span class="text-muted ms-2">{{ a.date }} {{ a.time }}</span>
            </div>
            <span class="badge" :class="statusClass(a.status)">{{ a.status }}</span>
          </div>
          <div v-if="!data.week_appointments?.length" class="text-muted small">No appointments this week</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../../api'

const data = ref({ stats: {} })

const statCards = computed(() => [
  { label: "Today's Appointments", value: data.value.stats?.today_count || 0, icon: 'bi bi-calendar-day', bg: 'bg-primary' },
  { label: 'This Week', value: data.value.stats?.week_count || 0, icon: 'bi bi-calendar-week', bg: 'bg-info' },
  { label: 'Total Patients', value: data.value.stats?.total_patients || 0, icon: 'bi bi-people', bg: 'bg-success' },
  { label: 'Specialization', value: data.value.doctor?.specialization || '-', icon: 'bi bi-award', bg: 'bg-warning' },
])

function statusClass(s) { return s === 'Booked' ? 'bg-primary' : s === 'Completed' ? 'bg-success' : 'bg-danger' }

onMounted(async () => {
  try {
    const res = await api.get('/doctor/dashboard')
    data.value = res.data
  } catch (error) {
    console.error('Failed to load doctor dashboard:', error)
    data.value = { stats: {} }
  }
})
</script>
