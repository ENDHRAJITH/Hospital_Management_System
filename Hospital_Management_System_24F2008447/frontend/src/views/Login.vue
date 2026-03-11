<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-light">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-md-5">
          <div class="text-center mb-4">
            <i class="bi bi-hospital fs-1 text-primary"></i>
            <h2 class="fw-bold text-primary mt-2">Hospital Management System</h2>
            <p class="text-muted">Sign in to your account</p>
          </div>
          <div class="card p-4">
            <div v-if="error" class="alert alert-danger alert-dismissible">
              {{ error }}
              <button type="button" class="btn-close" @click="error=''"></button>
            </div>
            <div class="mb-3">
              <label class="form-label">Username</label>
              <div class="input-group">
                <span class="input-group-text"><i class="bi bi-person"></i></span>
                <input v-model="form.username" type="text" class="form-control"
                  placeholder="Enter username" required @keyup.enter="login" />
              </div>
            </div>
            <div class="mb-4">
              <label class="form-label">Password</label>
              <div class="input-group">
                <span class="input-group-text"><i class="bi bi-lock"></i></span>
                <input v-model="form.password" :type="showPass ? 'text' : 'password'"
                  class="form-control" placeholder="Enter password" @keyup.enter="login" />
                <button class="btn btn-outline-secondary" type="button" @click="showPass=!showPass">
                  <i :class="showPass ? 'bi-eye-slash' : 'bi-eye'" class="bi"></i>
                </button>
              </div>
            </div>
            <button class="btn btn-primary w-100 py-2" @click="login" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
              Sign In
            </button>
            <hr />
            <p class="text-center mb-0">
              New patient?
              <router-link to="/register" class="text-primary fw-semibold">Register here</router-link>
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
const form = ref({ username: '', password: '' })
const error = ref('')
const loading = ref(false)
const showPass = ref(false)

async function login() {
  if (!form.value.username || !form.value.password) {
    error.value = 'Please enter username and password'
    return
  }
  loading.value = true
  error.value = ''
  try {
    const res = await api.post('/auth/login', form.value)
    auth.setAuth(res.data.token, res.data.user, res.data.profile)
    const role = res.data.user.role
    if (role === 'admin') router.push('/admin/dashboard')
    else if (role === 'doctor') router.push('/doctor/dashboard')
    else router.push('/patient/dashboard')
  } catch (e) {
    error.value = e.response?.data?.error || 'Login failed'
  } finally {
    loading.value = false
  }
}
</script>
