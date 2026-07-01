import { createRouter, createWebHistory } from 'vue-router'
import PromptevalDetail from '@/components/PromptevalDetail.vue'
import MainPage from '../views/MainPage.vue'
import RAGevalDetail from '../components/RAGevalDetail.vue'

const routes = [
    { path: '/', name: 'Home', component: MainPage },
    { path: '/prompt-eval/:id', name: 'PromptevalDetail', component: PromptevalDetail },
    { path: '/rag-eval/:id', name: 'RAGevalDetail', component: RAGevalDetail }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

export default router
