<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-people me-2 text-primary"></i>My Patients</h4>
    <div class="card p-3">
      <input v-model="search" class="form-control mb-3" placeholder="Search patients..." />
      <div class="row g-3">
        <div class="col-md-4" v-for="p in filtered" :key="p.id">
          <div class="card p-3 h-100 border">
            <div class="d-flex align-items-center mb-2">
              <div class="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center me-3" style="width:40px;height:40px;font-size:1.1rem">
                {{ p.full_name[0] }}
              </div>
              <div>
                <div class="fw-semibold">{{ p.full_name }}</div>
                <div class="text-muted small">{{ p.gender || 'N/A' }} · {{ p.blood_group || 'N/A' }}</div>
              </div>
            </div>
            <div class="small text-muted">{{ p.phone || 'No phone' }}</div>
            <button class="btn btn-sm btn-outline-primary mt-2" @click="viewHistory(p)">
              <i class="bi bi-clock-history me-1"></i>View History
            </button>
          </div>
        </div>
        <div v-if="filtered.length === 0" class="col-12 text-center text-muted py-4">No patients assigned yet</div>
      </div>
    </div>

    <!-- History Modal -->
    <div v-if="historyModal && selected" class="modal d-block" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Patient History: {{ selected.full_name }}</h5>
            <button class="btn-close" @click="historyModal=false"></button>
          </div>
          <div class="modal-body">
            <div class="row mb-3">
              <div class="col-md-6"><strong>Blood Group:</strong> {{ selected.blood_group || '-' }}</div>
              <div class="col-md-6"><strong>Medical History:</strong> {{ selected.medical_history || '-' }}</div>
            </div>
            <h6>Appointment History</h6>
            <div v-if="history.length === 0" class="text-muted">No history with this patient</div>
            <div v-for="a in history" :key="a.id" class="card p-3 mb-2 border">
              <div class="d-flex justify-content-between">
                <div>
                  <strong>{{ a.date }} {{ a.time }}</strong>
                  <span class="badge ms-2" :class="a.status==='Completed' ? 'bg-success' : 'bg-danger'">{{ a.status }}</span>
                </div>
              </div>
              <div v-if="a.treatment" class="mt-2 small">
                <div><strong>Diagnosis:</strong> {{ a.treatment.diagnosis }}</div>
                <div><strong>Prescription:</strong> {{ a.treatment.prescription || '-' }}</div>
                <div><strong>Notes:</strong> {{ a.treatment.doctor_notes || '-' }}</div>
                <div v-if="a.treatment.next_visit"><strong>Next Visit:</strong> {{ a.treatment.next_visit }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../../api'

const patients = ref([])
const search = ref('')
const selected = ref(null)
const history = ref([])
const historyModal = ref(false)

const filtered = computed(() => {
  const q = search.value.toLowerCase()
  return patients.value.filter(p => p.full_name.toLowerCase().includes(q))
})

async function viewHistory(p) {
  selected.value = p
  try {
    const res = await api.get(`/doctor/patients/${p.id}/history`)
    history.value = res.data.appointments
    historyModal.value = true
  } catch (error) {
    console.error('Failed to load patient history:', error)
    history.value = []
  }
}

onMounted(async () => {
  try {
    const res = await api.get('/doctor/patients')
    patients.value = res.data
  } catch (error) {
    console.error('Failed to load patients:', error)
    patients.value = []
  }
})
</script>
