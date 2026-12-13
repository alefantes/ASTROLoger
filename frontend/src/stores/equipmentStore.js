//ASTROLoger\frontend\src\stores\equipmentStore.js

import { defineStore } from 'pinia'
import axios from 'axios'
const API = '/api/v1'
export const useEquipmentStore = defineStore('equipment', {
  state: () => ({ items: [], loading: false, error: null }),
  actions: {
    async fetchEquipment() { this.loading=true; try { const res=await axios.get(`${API}/equipment/`); this.items=res.data } catch(e){ this.error=e.message } finally { this.loading=false } },
    async addEquipment(data) { const res=await axios.post(`${API}/equipment/`, data); this.items.push(res.data); return res.data },
    async updateEquipment(id, data) { const res=await axios.put(`${API}/equipment/${id}`, data); const idx=this.items.findIndex(i=>i.id===id); if(idx!==-1) this.items[idx]=res.data; return res.data },
    async deleteEquipment(id) { await axios.delete(`${API}/equipment/${id}`); this.items=this.items.filter(i=>i.id!==id) }
  }
})
