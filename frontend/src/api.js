import axios from 'axios'

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({ baseURL: BASE })

export const recommendCrop = (data)       => api.post('/api/crop/recommend', data)
export const predictYield  = (data)       => api.post('/api/yield/predict', data)
export const recommendFert = (data)       => api.post('/api/fertilizer/recommend', data)
export const detectDisease = (formData)   => api.post('/api/disease/detect', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
export const getCrops      = ()           => api.get('/api/crop/crops')
export const getYieldCrops = ()           => api.get('/api/yield/crops')
export const getFertOptions= ()           => api.get('/api/fertilizer/options')