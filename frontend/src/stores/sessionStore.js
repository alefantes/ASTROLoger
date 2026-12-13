//ASTROLoger\frontend\src\stores\sessionStore.js


import { defineStore } from 'pinia'
import axios from 'axios'
const API = '/api/v1'
export const useSessionStore = defineStore('session', {
  state: () => ({ items: [], loading: false, error: null }),
  actions: {
    async fetchSessions() { this.loading=true; try { const res=await axios.get(`${API}/sessions/`); this.items=res.data } catch(e){ this.error=e.message } finally { this.loading=false } },
    async fetchSessionById(id) { const res=await axios.get(`${API}/sessions/${id}`); return res.data },
    async addSession(data) { const res=await axios.post(`${API}/sessions/`, data); this.items.push(res.data); return res.data },
    async updateSession(id, data) { const res=await axios.put(`${API}/sessions/${id}`, data); const idx=this.items.findIndex(i=>i.id===id); if(idx!==-1) this.items[idx]=res.data; return res.data },
    async deleteSession(id) { await axios.delete(`${API}/sessions/${id}`); this.items=this.items.filter(i=>i.id!==id) },
    setSessionPhotos(sessionId, photos) {
      const index = this.items.findIndex(s => s.id === sessionId)
      if (index !== -1) {
        this.items[index] = { ...this.items[index], photos }
      }
    },
	
	async toggleFavorite(id) {
	  try {
		const res = await axios.patch(`${API}/sessions/${id}/favorite`)
		const updated = res.data
		const index = this.items.findIndex(s => s.id === updated.id)
		if (index !== -1) {
		  this.items[index].is_favorite = updated.is_favorite
		}
		return true
	  } catch (e) {
		console.error(e)
		return false
	  }
	}
	
	
  }
})
