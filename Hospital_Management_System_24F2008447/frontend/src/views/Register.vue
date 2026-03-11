<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-light py-4">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-md-6">
          <div class="text-center mb-4">
            <i class="bi bi-hospital fs-1 text-primary"></i>
            <h2 class="fw-bold text-primary mt-2">Create Patient Account</h2>
          </div>
          <div class="card p-4">
            <div v-if="error" class="alert alert-danger">{{ error }}</div>
            <div v-if="success" class="alert alert-success">{{ success }}</div>
            <div class="row g-3">
              <div class="col-md-6">
                <label class="form-label">Username *</label>
                <input v-model="form.username" type="text" class="form-control"
                  :class="{'is-invalid': errors.username}" placeholder="Choose a username" />
                <div class="invalid-feedback">{{ errors.username }}</div>
              </div>
              <div class="col-md-6">
                <label class="form-label">Full Name *</label>
                <input v-model="form.full_name" type="text" class="form-control"
                  :class="{'is-invalid': errors.full_name}" placeholder="Your full name" />
                <div class="invalid-feedback">{{ errors.full_name }}</div>
              </div>
              <div class="col-12">
                <label class="form-label">Email *</label>
                <input v-model="form.email" type="email" class="form-control"
                  :class="{'is-invalid': errors.email}" placeholder="your@email.com" />
                <div class="invalid-feedback">{{ errors.email }}</div>
              </div>
              <div class="col-md-6">
                <label class="form-label">Password *</label>
                <input v-model="form.password" type="password" class="form-control"
                  :class="{'is-invalid': errors.password}" placeholder="Min 6 characters" />
                <div class="invalid-feedback">{{ errors.password }}</div>
              </div>
              <div class="col-md-6">
                <label class="form-label">Phone</label>
                <input v-model="form.phone" type="tel" class="form-control" placeholder="Phone number" />
              </div>
              <div class="col-md-6">
                <label class="form-label">Gender</label>
                <select v-model="form.gender" class="form-select">
                  <option value="">Select</option>
                  <option>Male</option>
                  <option>Female</option>
                  <option>Other</option>
                </select>
              </div>
              <div class="col-md-6">
                <label class="form-label">Blood Group</label>
                <select v-model="form.blood_group" class="form-select">
                  <option value="">Select</option>
                  <option v-for="bg in bloodGroups" :key="bg">{{ bg }}</option>
                </select>
              </div>
            </div>
            <button class="btn btn-primary w-100 mt-4 py-2" @click="register" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
              Create Account
            </button>
            <p class="text-center mt-3 mb-0">
              Already have an account?
              <router-link to="/login" class="text-primary fw-semibold">Sign In</router-link>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import api from '../api'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const error = ref('')
const success = ref('')
const errors = ref({})
const bloodGroups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
const form = ref({ username: '', email: '', password: '', full_name: '', phone: '', gender: '', blood_group: '' })

function validate() {
  errors.value = {}
  if (!form.value.username || form.value.username.length < 3) errors.value.username = 'Min 3 characters'
  if (!form.value.email || !form.value.email.includes('@')) errors.value.email = 'Valid email required'
  if (!form.value.password || form.value.password.length < 6) errors.value.password = 'Min 6 characters'
  if (!form.value.full_name) errors.value.full_name = 'Full name is required'
  return Object.keys(errors.value).length === 0
}

async function register() {
  if (!validate()) return
  loading.value = true
  error.value = ''
  try {
    const res = await api.post('/auth/register', form.value)
    auth.setAuth(res.data.token, res.data.user, res.data.profile)
    router.push('/patient/dashboard')
  } catch (e) {
    error.value = e.response?.data?.error || 'Registration failed'
  } finally {
    loading.value = false
  }
}
</script>
