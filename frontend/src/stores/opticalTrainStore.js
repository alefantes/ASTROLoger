//ASTROLoger\frontend\src\stores\opticalTrainStore.js

import { defineStore } from 'pinia'
import axios from 'axios'

const API = '/api/v1'

export const useOpticalTrainStore = defineStore('opticalTrain', {
  state: () => ({
    items: [],
    loading: false,
    error: null
  }),
  actions: {
    async fetchTrains() {
      this.loading = true
      try {
        const res = await axios.get(`${API}/optical_trains/`)
        this.items = res.data
      } catch (e) {
        this.error = e.message
      } finally {
        this.loading = false
      }
    },
    async addTrain(data) {
      const res = await axios.post(`${API}/optical_trains/`, data)
      this.items.push(res.data)
      return res.data
    },
    async updateTrain(id, data) {
      const res = await axios.put(`${API}/optical_trains/${id}`, data)
      const idx = this.items.findIndex(i => i.id === id)
      if (idx !== -1) this.items[idx] = res.data
      return res.data
    },
    async deleteTrain(id) {
      await axios.delete(`${API}/optical_trains/${id}`)
      this.items = this.items.filter(i => i.id !== id)
    }
  }
})