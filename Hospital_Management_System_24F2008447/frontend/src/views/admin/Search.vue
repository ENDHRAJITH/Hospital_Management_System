<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-search me-2 text-primary"></i>Search</h4>
    <div class="card p-4 mb-4">
      <div class="row g-2">
        <div class="col-md-8">
          <input v-model="query" class="form-control form-control-lg" placeholder="Search by name, specialization, phone or email..." @keyup.enter="doSearch" />
        </div>
        <div class="col-md-2">
          <select v-model="searchType" class="form-select form-select-lg">
            <option value="all">All</option>
            <option value="doctor">Doctors</option>
            <option value="patient">Patients</option>
          </select>
        </div>
        <div class="col-md-2">
          <button class="btn btn-primary btn-lg w-100" @click="doSearch" :disabled="loading">
            <span v-if="loading" class="spinner-border spinner-border-sm"></span>
            <span v-else><i class="bi bi-search"></i> Search</span>
          </button>
        </div>
      </div>
    </div>

    <div v-if="results.doctors?.length">
      <h6 class="fw-bold mb-2">Doctors ({{ results.doctors.length }})</h6>
      <div class="table-responsive mb-4">
        <table class="table table-hover card">
          <thead class="table-light"><tr><th>Name</th><th>Specialization</th><th>Department</th><th>Experience</th><th>Phone</th></tr></thead>
          <tbody>
            <tr v-for="d in results.doctors" :key="d.id">
              <td class="fw-semibold">{{ d.full_name }}</td>
              <td>{{ d.specialization }}</td>
              <td>{{ d.department_name || '-' }}</td>
              <td>{{ d.experience_years }} yrs</td>
              <td>{{ d.phone || '-' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="results.patients?.length">
      <h6 class="fw-bold mb-2">Patients ({{ results.patients.length }})</h6>
      <div class="table-responsive">
        <table class="table table-hover card">
          <thead class="table-light"><tr><th>Name</th><th>Email</th><th>Phone</th><th>Blood Group</th><th>Status</th></tr></thead>
          <tbody>
            <tr v-for="p in results.patients" :key="p.id">
              <td class="fw-semibold">{{ p.full_name }}</td>
              <td>{{ p.email }}</td>
              <td>{{ p.phone || '-' }}</td>
              <td>{{ p.blood_group || '-' }}</td>
              <td><span class="badge" :class="p.is_active ? 'bg-success' : 'bg-secondary'">{{ p.is_active ? 'Active' : 'Inactive' }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="searched && !results.doctors?.length && !results.patients?.length" class="text-center text-muted py-5">
      <i class="bi bi-search fs-1"></i>
      <p class="mt-2">No results found for "{{ query }}"</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '../../api'

const query = ref('')
const searchType = ref('all')
const results = ref({})
const loading = ref(false)
const searched = ref(false)

async function doSearch() {
  if (!query.value.trim()) return
  loading.value = true
  searched.value = true
  try {
    const res = await api.get('/admin/search', { params: { q: query.value, type: searchType.value } })
    results.value = res.data
  } catch (error) {
    console.error('Search failed:', error)
    results.value = {}
  } finally { loading.value = false }
}
</script>
