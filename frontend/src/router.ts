import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import TodoFormView from '@/views/TodoFormView.vue'
import CalendarView from '@/views/CalendarView.vue'
import ReviewView from '@/views/ReviewView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/todo/new',
      name: 'todo-new',
      component: TodoFormView
    },
    {
      path: '/todo/:id/edit',
      name: 'todo-edit',
      component: TodoFormView
    },
    {
      path: '/calendar',
      name: 'calendar',
      component: CalendarView
    },
    {
      path: '/review',
      name: 'review',
      component: ReviewView
    }
  ]
})

export default router

