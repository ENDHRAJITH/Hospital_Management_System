import { defineStore } from 'pinia'
import api from '../api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('hms_token') || null,
    user: JSON.parse(localStorage.getItem('hms_user') || 'null'),
    profile: JSON.parse(localStorage.getItem('hms_profile') || 'null'),
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    isAdmin: (state) => state.user?.role === 'admin',
    isDoctor: (state) => state.user?.role === 'doctor',
    isPatient: (state) => state.user?.role === 'patient',
  },
  actions: {
    setAuth(token, user, profile) {
      this.token = token
      this.user = user
      this.profile = profile
      localStorage.setItem('hms_token', token)
      localStorage.setItem('hms_user', JSON.stringify(user))
      localStorage.setItem('hms_profile', JSON.stringify(profile))
    },
    logout() {
      this.token = null
      this.user = null
      this.profile = null
      localStorage.removeItem('hms_token')
      localStorage.removeItem('hms_user')
      localStorage.removeItem('hms_profile')
    },
    async fetchMe() {
      try {
        const res = await api.get('/auth/me')
        this.user = res.data.user
        this.profile = res.data.profile
        localStorage.setItem('hms_user', JSON.stringify(res.data.user))
        localStorage.setItem('hms_profile', JSON.stringify(res.data.profile))
      } catch (e) {
        this.logout()
      }
    }
  }
})
