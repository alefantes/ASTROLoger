//ASTROLoger\frontend\src\router\index.js

import { createRouter, createWebHistory } from 'vue-router'
import SessionsView from '../views/SessionsView.vue'
import EquipmentView from '../views/EquipmentView.vue'
import CalendarView from '../views/CalendarView.vue'
import SettingsView from '../views/SettingsView.vue'
import LightPollutionMap from '../views/LightPollutionMap.vue'
import SkyMapView from '../views/SkyMapView.vue'
import SessionView from '../views/SessionView.vue'
import FavoritesView from '../views/FavoritesView.vue'
import FitsViewerView from '../views/FitsViewerView.vue'


const routes = [
  { path: '/', component: SessionsView },
  { path: '/sessions', component: SessionsView },
  { path: '/sessions/:id', component: SessionView },
  { path: '/sessions/:id/edit', component: SessionsView },
  { path: '/equipment', component: EquipmentView },
  { path: '/calendar', component: CalendarView },
  { path: '/settings', component: SettingsView },
  { path: '/light-map', component: LightPollutionMap },
  { path: '/sky-map', component: SkyMapView },
  { path: '/favorites', component: FavoritesView },
  { path: '/fits-viewer', component: FitsViewerView }
]

if (import.meta.env.DEV) {
  routes.push({
    path: '/elements/:element?',
    component: () => import('../views/ElementsView.vue')
  })
}

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
