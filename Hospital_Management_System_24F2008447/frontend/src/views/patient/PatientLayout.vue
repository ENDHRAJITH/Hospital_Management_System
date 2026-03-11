<template>
  <div class="d-flex">
    <div class="sidebar d-flex flex-column p-3" style="width:240px;min-height:100vh">
      <div class="text-white text-center mb-4 pt-2">
        <i class="bi bi-person-heart fs-2"></i>
        <div class="fw-bold mt-1">Patient Portal</div>
        <small class="opacity-75">{{ auth.profile?.full_name || auth.user?.username }}</small>
      </div>
      <nav class="nav flex-column flex-grow-1">
        <router-link to="/patient/dashboard" class="nav-link" active-class="active">
          <i class="bi bi-speedometer2"></i> Dashboard
        </router-link>
        <router-link to="/patient/doctors" class="nav-link" active-class="active">
          <i class="bi bi-search"></i> Find Doctors
        </router-link>
        <router-link to="/patient/appointments" class="nav-link" active-class="active">
          <i class="bi bi-calendar-check"></i> Appointments
        </router-link>
        <router-link to="/patient/history" class="nav-link" active-class="active">
          <i class="bi bi-clock-history"></i> Treatment History
        </router-link>
        <router-link to="/patient/export" class="nav-link" active-class="active">
          <i class="bi bi-download"></i> Export Data
        </router-link>
        <router-link to="/patient/profile" class="nav-link" active-class="active">
          <i class="bi bi-person-circle"></i> Profile
        </router-link>
      </nav>
      <button class="btn btn-outline-light btn-sm mt-auto" @click="logout">
        <i class="bi bi-box-arrow-left me-2"></i>Logout
      </button>
    </div>
    <div class="flex-grow-1 p-4">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '../../store/auth'
import { useRouter } from 'vue-router'
const auth = useAuthStore()
const router = useRouter()
function logout() { auth.logout(); router.push('/login') }
</script>
