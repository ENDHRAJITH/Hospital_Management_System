<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h4 class="fw-bold mb-0"><i class="bi bi-building-cross me-2 text-primary"></i>Departments</h4>
      <button class="btn btn-primary" @click="openAdd"><i class="bi bi-plus-lg me-1"></i>Add Department</button>
    </div>
    <div class="row g-3">
      <div class="col-md-4" v-for="d in departments" :key="d.id">
        <div class="card p-3 h-100">
          <div class="d-flex justify-content-between align-items-start">
            <div>
              <h6 class="fw-bold">{{ d.name }}</h6>
              <p class="text-muted small mb-1">{{ d.description || 'No description' }}</p>
              <span class="badge bg-info">{{ d.doctors_count }} doctors</span>
            </div>
            <div>
              <button class="btn btn-sm btn-outline-primary me-1" @click="openEdit(d)"><i class="bi bi-pencil"></i></button>
              <button class="btn btn-sm btn-outline-danger" @click="deleteDept(d.id)"><i class="bi bi-trash"></i></button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showModal" class="modal d-block" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ editMode ? 'Edit' : 'Add' }} Department</h5>
            <button class="btn-close" @click="showModal=false"></button>
          </div>
          <div class="modal-body">
            <div v-if="formError" class="alert alert-danger">{{ formError }}</div>
            <div class="mb-3">
              <label class="form-label">Name *</label>
              <input v-model="form.name" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label">Description</label>
              <textarea v-model="form.description" class="form-control" rows="2"></textarea>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showModal=false">Cancel</button>
            <button class="btn btn-primary" @click="save">Save</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const departments = ref([])
const showModal = ref(false)
const editMode = ref(false)
const editId = ref(null)
const formError = ref('')
const form = ref({ name: '', description: '' })

async function load() {
  try {
    const r = await api.get('/admin/departments')
    departments.value = r.data
  } catch (error) {
    console.error('Failed to load departments:', error)
    departments.value = []
  }
}
function openAdd() { editMode.value = false; form.value = { name: '', description: '' }; formError.value = ''; showModal.value = true }
function openEdit(d) { editMode.value = true; editId.value = d.id; form.value = { name: d.name, description: d.description || '' }; showModal.value = true }

async function save() {
  if (!form.value.name) { formError.value = 'Name required'; return }
  try {
    if (editMode.value) await api.put(`/admin/departments/${editId.value}`, form.value)
    else await api.post('/admin/departments', form.value)
    showModal.value = false; load()
  } catch (e) { formError.value = e.response?.data?.error || 'Error' }
}

async function deleteDept(id) {
  if (confirm('Delete this department?')) {
    try {
      await api.delete(`/admin/departments/${id}`)
      load()
    } catch (e) {
      alert(e.response?.data?.error || 'Error deleting department')
    }
  }
}

onMounted(load)
</script>
