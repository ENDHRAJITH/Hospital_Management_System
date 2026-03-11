<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h4 class="fw-bold mb-0"><i class="bi bi-person-badge me-2 text-primary"></i>Manage Doctors</h4>
      <button class="btn btn-primary" @click="openAdd">
        <i class="bi bi-plus-lg me-1"></i>Add Doctor
      </button>
    </div>

    <div class="card p-3">
      <input v-model="search" class="form-control mb-3" placeholder="Search by name or specialization..." />
      <div class="table-responsive">
        <table class="table table-hover">
          <thead class="table-light">
            <tr><th>Name</th><th>Specialization</th><th>Department</th><th>Experience</th><th>Phone</th><th>Status</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-for="doc in filtered" :key="doc.id">
              <td class="fw-semibold">{{ doc.full_name }}</td>
              <td>{{ doc.specialization }}</td>
              <td>{{ doc.department_name || '-' }}</td>
              <td>{{ doc.experience_years }} yrs</td>
              <td>{{ doc.phone || '-' }}</td>
              <td><span class="badge" :class="doc.is_active ? 'bg-success' : 'bg-secondary'">{{ doc.is_active ? 'Active' : 'Inactive' }}</span></td>
              <td>
                <button class="btn btn-sm btn-outline-primary me-1" @click="openEdit(doc)"><i class="bi bi-pencil"></i></button>
                <button v-if="doc.is_active" class="btn btn-sm btn-outline-danger" @click="deactivate(doc.id)"><i class="bi bi-person-x"></i></button>
                <button v-else class="btn btn-sm btn-outline-success" @click="activate(doc.id)"><i class="bi bi-person-check"></i></button>
              </td>
            </tr>
            <tr v-if="filtered.length === 0"><td colspan="7" class="text-center text-muted">No doctors found</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal d-block" tabindex="-1" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ editMode ? 'Edit Doctor' : 'Add Doctor' }}</h5>
            <button class="btn-close" @click="showModal=false"></button>
          </div>
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger">{{ formError }}</div>
            <div class="row g-3">
              <div class="col-md-6" v-if="!editMode">
                <label class="form-label">Username *</label>
                <input v-model="form.username" class="form-control" />
              </div>
              <div class="col-md-6" v-if="!editMode">
                <label class="form-label">Password *</label>
                <input v-model="form.password" type="password" class="form-control" />
              </div>
              <div class="col-md-6">
                <label class="form-label">Full Name *</label>
                <input v-model="form.full_name" class="form-control" />
              </div>
              <div class="col-md-6">
                <label class="form-label">Email *</label>
                <input v-model="form.email" type="email" class="form-control" />
              </div>
              <div class="col-md-6">
                <label class="form-label">Specialization *</label>
                <input v-model="form.specialization" class="form-control" />
              </div>
              <div class="col-md-6">
                <label class="form-label">Department</label>
                <select v-model="form.department_id" class="form-select">
                  <option value="">None</option>
                  <option v-for="d in departments" :key="d.id" :value="d.id">{{ d.name }}</option>
                </select>
              </div>
              <div class="col-md-6">
                <label class="form-label">Qualification</label>
                <input v-model="form.qualification" class="form-control" />
              </div>
              <div class="col-md-6">
                <label class="form-label">Experience (years)</label>
                <input v-model.number="form.experience_years" type="number" class="form-control" />
              </div>
              <div class="col-md-6">
                <label class="form-label">Phone</label>
                <input v-model="form.phone" class="form-control" />
              </div>
              <div class="col-12">
                <label class="form-label">Bio</label>
                <textarea v-model="form.bio" class="form-control" rows="2"></textarea>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showModal=false">Cancel</button>
            <button class="btn btn-primary" @click="save" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>Save
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../../api'

const doctors = ref([])
const departments = ref([])
const search = ref('')
const showModal = ref(false)
const editMode = ref(false)
const editId = ref(null)
const formError = ref('')
const saving = ref(false)

const emptyForm = { username: '', email: '', password: '', full_name: '', specialization: '', department_id: '', qualification: '', experience_years: 0, phone: '', bio: '' }
const form = ref({ ...emptyForm })

const filtered = computed(() => {
  const q = search.value.toLowerCase()
  return doctors.value.filter(d => d.full_name.toLowerCase().includes(q) || d.specialization.toLowerCase().includes(q))
})

async function load() {
  try {
    const [docRes, deptRes] = await Promise.all([api.get('/admin/doctors'), api.get('/admin/departments')])
    doctors.value = docRes.data
    departments.value = deptRes.data
  } catch (error) {
    console.error('Failed to load doctors:', error)
    doctors.value = []
    departments.value = []
  }
}

function openAdd() { editMode.value = false; form.value = { ...emptyForm }; formError.value = ''; showModal.value = true }
function openEdit(doc) {
  editMode.value = true; editId.value = doc.id
  form.value = { ...doc, password: '' }
  formError.value = ''; showModal.value = true
}

async function save() {
  formError.value = ''
  if (!form.value.full_name || !form.value.specialization) { formError.value = 'Name and specialization required'; return }
  saving.value = true
  try {
    if (editMode.value) {
      await api.put(`/admin/doctors/${editId.value}`, form.value)
    } else {
      if (!form.value.username || !form.value.password || !form.value.email) { formError.value = 'Username, email and password required'; saving.value = false; return }
      await api.post('/admin/doctors', form.value)
    }
    showModal.value = false
    load()
  } catch (e) {
    formError.value = e.response?.data?.error || 'Error saving doctor'
  } finally {
    saving.value = false
  }
}

async function deactivate(id) {
  if (confirm('Deactivate this doctor?')) {
    try {
      await api.delete(`/admin/doctors/${id}`)
      load()
    } catch (e) {
      alert(e.response?.data?.error || 'Error deactivating doctor')
    }
  }
}
async function activate(id) {
  try {
    await api.put(`/admin/doctors/${id}/activate`)
    load()
  } catch (e) {
    alert(e.response?.data?.error || 'Error activating doctor')
  }
}

onMounted(load)
</script>
