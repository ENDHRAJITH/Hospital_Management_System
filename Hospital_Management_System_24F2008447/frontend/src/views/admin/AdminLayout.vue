<template>
  <div class="d-flex">
    <!-- Sidebar -->
    <div class="sidebar d-flex flex-column p-3" style="width:240px;min-height:100vh">
      <div class="text-white text-center mb-4 pt-2">
        <i class="bi bi-hospital fs-2"></i>
        <div class="fw-bold mt-1">HMS Admin</div>
        <small class="opacity-75">{{ auth.user?.username }}</small>
      </div>
      <nav class="nav flex-column flex-grow-1">
        <router-link to="/admin/dashboard" class="nav-link" active-class="active">
          <i class="bi bi-speedometer2"></i> Dashboard
        </router-link>
        <router-link to="/admin/doctors" class="nav-link" active-class="active">
          <i class="bi bi-person-badge"></i> Doctors
        </router-link>
        <router-link to="/admin/patients" class="nav-link" active-class="active">
          <i class="bi bi-people"></i> Patients
        </router-link>
        <router-link to="/admin/appointments" class="nav-link" active-class="active">
          <i class="bi bi-calendar-check"></i> Appointments
        </router-link>
        <router-link to="/admin/departments" class="nav-link" active-class="active">
          <i class="bi bi-building-cross"></i> Departments
        </router-link>
        <router-link to="/admin/search" class="nav-link" active-class="active">
          <i class="bi bi-search"></i> Search
        </router-link>
      </nav>
      <button class="btn btn-outline-light btn-sm mt-auto" @click="logout">
        <i class="bi bi-box-arrow-left me-2"></i>Logout
      </button>
    </div>
    <!-- Main content -->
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
