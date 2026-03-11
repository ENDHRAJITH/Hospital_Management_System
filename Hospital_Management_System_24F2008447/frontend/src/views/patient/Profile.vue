<template>
  <div>
    <h4 class="fw-bold mb-4"><i class="bi bi-person-circle me-2 text-primary"></i>My Profile</h4>
    <div class="card p-4" style="max-width:600px">
      <div v-if="success" class="alert alert-success">{{ success }}</div>
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <div class="row g-3">
        <div class="col-md-6">
          <label class="form-label">Full Name</label>
          <input v-model="form.full_name" class="form-control" />
        </div>
        <div class="col-md-6">
          <label class="form-label">Phone</label>
          <input v-model="form.phone" class="form-control" />
        </div>
        <div class="col-md-6">
          <label class="form-label">Gender</label>
          <select v-model="form.gender" class="form-select">
            <option value="">Select</option>
            <option>Male</option><option>Female</option><option>Other</option>
          </select>
        </div>
        <div class="col-md-6">
          <label class="form-label">Date of Birth</label>
          <input v-model="form.date_of_birth" type="date" class="form-control" />
        </div>
        <div class="col-md-6">
          <label class="form-label">Blood Group</label>
          <select v-model="form.blood_group" class="form-select">
            <option value="">Select</option>
            <option v-for="bg in bloodGroups" :key="bg">{{ bg }}</option>
          </select>
        </div>
        <div class="col-md-6">
          <label class="form-label">Emergency Contact</label>
          <input v-model="form.emergency_contact" class="form-control" />
        </div>
        <div class="col-12">
          <label class="form-label">Address</label>
          <textarea v-model="form.address" class="form-control" rows="2"></textarea>
        </div>
        <div class="col-12">
          <label class="form-label">Medical History / Allergies</label>
          <textarea v-model="form.medical_history" class="form-control" rows="2" placeholder="Known allergies, chronic conditions..."></textarea>
        </div>
      </div>
      <button class="btn btn-primary mt-3" @click="save" :disabled="saving">
        <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>Update Profile
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../../store/auth'
import api from '../../api'

const auth = useAuthStore()
const success = ref('')
const error = ref('')
const saving = ref(false)
const bloodGroups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
const form = ref({ full_name: '', phone: '', gender: '', date_of_birth: '', blood_group: '', emergency_contact: '', address: '', medical_history: '' })

onMounted(() => {
  const p = auth.profile
  if (p) {
    form.value = {
      full_name: p.full_name || '',
      phone: p.phone || '',
      gender: p.gender || '',
      date_of_birth: p.date_of_birth || '',
      blood_group: p.blood_group || '',
      emergency_contact: p.emergency_contact || '',
      address: p.address || '',
      medical_history: p.medical_history || ''
    }
  }
})

async function save() {
  saving.value = true; error.value = ''; success.value = ''
  try {
    await api.put('/patient/profile', form.value)
    success.value = 'Profile updated successfully!'
    auth.fetchMe()
  } catch (e) { error.value = 'Error updating profile' }
  finally { saving.value = false }
}
</script>
