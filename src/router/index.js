import { createRouter, createWebHashHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView
  },
  {
    path: '/encrypt',
    name: 'encrypt',
    component: () => import('../views/Encrypt.vue')
  },
  {
    path: '/decrypt',
    name: 'decrypt',
    component: () => import('../views/Decrypt.vue')
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

export default router
