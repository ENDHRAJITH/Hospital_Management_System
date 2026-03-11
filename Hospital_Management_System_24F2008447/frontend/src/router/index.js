import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../store/auth'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: () => import('../views/Login.vue'), meta: { guest: true } },
  { path: '/register', component: () => import('../views/Register.vue'), meta: { guest: true } },

  // Admin
  { path: '/admin', component: () => import('../views/admin/AdminLayout.vue'),
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', component: () => import('../views/admin/Dashboard.vue') },
      { path: 'doctors', component: () => import('../views/admin/Doctors.vue') },
      { path: 'patients', component: () => import('../views/admin/Patients.vue') },
      { path: 'appointments', component: () => import('../views/admin/Appointments.vue') },
      { path: 'departments', component: () => import('../views/admin/Departments.vue') },
      { path: 'search', component: () => import('../views/admin/Search.vue') },
    ]
  },

  // Doctor
  { path: '/doctor', component: () => import('../views/doctor/DoctorLayout.vue'),
    meta: { requiresAuth: true, role: 'doctor' },
    children: [
      { path: '', redirect: '/doctor/dashboard' },
      { path: 'dashboard', component: () => import('../views/doctor/Dashboard.vue') },
      { path: 'appointments', component: () => import('../views/doctor/Appointments.vue') },
      { path: 'patients', component: () => import('../views/doctor/Patients.vue') },
      { path: 'availability', component: () => import('../views/doctor/Availability.vue') },
      { path: 'profile', component: () => import('../views/doctor/Profile.vue') },
    ]
  },

  // Patient
  { path: '/patient', component: () => import('../views/patient/PatientLayout.vue'),
    meta: { requiresAuth: true, role: 'patient' },
    children: [
      { path: '', redirect: '/patient/dashboard' },
      { path: 'dashboard', component: () => import('../views/patient/Dashboard.vue') },
      { path: 'doctors', component: () => import('../views/patient/Doctors.vue') },
      { path: 'appointments', component: () => import('../views/patient/Appointments.vue') },
      { path: 'history', component: () => import('../views/patient/History.vue') },
      { path: 'profile', component: () => import('../views/patient/Profile.vue') },
      { path: 'export', component: () => import('../views/patient/Export.vue') },
    ]
  },

  { path: '/:pathMatch(.*)*', redirect: '/login' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    return next('/login')
  }
  if (to.meta.guest && auth.isLoggedIn) {
    const role = auth.user?.role
    if (role === 'admin') return next('/admin/dashboard')
    if (role === 'doctor') return next('/doctor/dashboard')
    if (role === 'patient') return next('/patient/dashboard')
  }
  if (to.meta.role && auth.user?.role !== to.meta.role) {
    const role = auth.user?.role
    if (role === 'admin') return next('/admin/dashboard')
    if (role === 'doctor') return next('/doctor/dashboard')
    if (role === 'patient') return next('/patient/dashboard')
    return next('/login')
  }
  next()
})

export default router
