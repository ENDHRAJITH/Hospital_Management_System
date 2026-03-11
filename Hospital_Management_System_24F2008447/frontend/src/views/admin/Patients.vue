<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-people me-2 text-primary"></i>Manage Patients</h4>
    <div class="card p-3">
      <input v-model="search" class="form-control mb-3" placeholder="Search patients by name, phone or email..." />
      <div class="table-responsive">
        <table class="table table-hover">
          <thead class="table-light">
            <tr><th>Name</th><th>Email</th><th>Phone</th><th>Blood Group</th><th>Gender</th><th>Status</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-for="p in filtered" :key="p.id">
              <td class="fw-semibold">{{ p.full_name }}</td>
              <td>{{ p.email }}</td>
              <td>{{ p.phone || '-' }}</td>
              <td>{{ p.blood_group || '-' }}</td>
              <td>{{ p.gender || '-' }}</td>
              <td><span class="badge" :class="p.is_active ? 'bg-success' : 'bg-secondary'">{{ p.is_active ? 'Active' : 'Blacklisted' }}</span></td>
              <td>
                <button class="btn btn-sm btn-outline-primary me-1" @click="viewPatient(p)"><i class="bi bi-eye"></i></button>
                <button v-if="p.is_active" class="btn btn-sm btn-outline-danger" @click="deactivate(p.id)">Blacklist</button>
                <button v-else class="btn btn-sm btn-outline-success" @click="activate(p.id)">Restore</button>
              </td>
            </tr>
            <tr v-if="filtered.length === 0"><td colspan="7" class="text-center text-muted">No patients found</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Detail Modal -->
    <div v-if="selected" class="modal d-block" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Patient: {{ selected.full_name }}</h5>
            <button class="btn-close" @click="selected=null"></button>
          </div>
          <div class="modal-body">
            <dl class="row">
              <dt class="col-sm-4">Email</dt><dd class="col-sm-8">{{ selected.email }}</dd>
              <dt class="col-sm-4">Phone</dt><dd class="col-sm-8">{{ selected.phone || '-' }}</dd>
              <dt class="col-sm-4">Gender</dt><dd class="col-sm-8">{{ selected.gender || '-' }}</dd>
              <dt class="col-sm-4">Blood Group</dt><dd class="col-sm-8">{{ selected.blood_group || '-' }}</dd>
              <dt class="col-sm-4">Address</dt><dd class="col-sm-8">{{ selected.address || '-' }}</dd>
              <dt class="col-sm-4">Emergency</dt><dd class="col-sm-8">{{ selected.emergency_contact || '-' }}</dd>
              <dt class="col-sm-4">Medical History</dt><dd class="col-sm-8">{{ selected.medical_history || '-' }}</dd>
            </dl>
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

const filtered = computed(() => {
  const q = search.value.toLowerCase()
  return patients.value.filter(p =>
    p.full_name.toLowerCase().includes(q) ||
    (p.email || '').toLowerCase().includes(q) ||
    (p.phone || '').includes(q)
  )
})

async function load() {
  try {
    const res = await api.get('/admin/patients')
    patients.value = res.data
  } catch (error) {
    console.error('Failed to load patients:', error)
    patients.value = []
  }
}

function viewPatient(p) { selected.value = p }

async function deactivate(id) {
  if (confirm('Blacklist this patient?')) {
    try {
      await api.put(`/admin/patients/${id}/deactivate`)
      load()
    } catch (e) {
      alert(e.response?.data?.error || 'Error blacklisting patient')
    }
  }
}
async function activate(id) {
  try {
    await api.put(`/admin/patients/${id}/activate`)
    load()
  } catch (e) {
    alert(e.response?.data?.error || 'Error restoring patient')
  }
}

onMounted(load)
</script>
