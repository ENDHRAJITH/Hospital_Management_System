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
          <label class="form-label">Specialization</label>
          <input v-model="form.specialization" class="form-control" />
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
          <textarea v-model="form.bio" class="form-control" rows="3"></textarea>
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
const form = ref({ full_name: '', specialization: '', qualification: '', experience_years: 0, phone: '', bio: '' })

onMounted(() => {
  const p = auth.profile
  if (p) form.value = { full_name: p.full_name, specialization: p.specialization, qualification: p.qualification || '', experience_years: p.experience_years || 0, phone: p.phone || '', bio: p.bio || '' }
})

async function save() {
  saving.value = true; error.value = ''; success.value = ''
  try {
    await api.put('/doctor/profile', form.value)
    success.value = 'Profile updated!'
    auth.fetchMe()
  } catch (e) { error.value = 'Error updating profile' }
  finally { saving.value = false }
}
</script>
