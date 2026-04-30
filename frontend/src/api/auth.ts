import client from './client'
import type { AuthResponse, User } from '@/types/auth'

export async function register(payload: {
  email: string
  username: string
  password: string
}): Promise<AuthResponse> {
  const response = await client.post('/api/v1/auth/register', payload)
  return response.data
}

export async function login(payload: {
  account: string
  password: string
}): Promise<AuthResponse> {
  const response = await client.post('/api/v1/auth/login', payload)
  return response.data
}

export async function me(): Promise<User> {
  const response = await client.get('/api/v1/auth/me')
  return response.data
}

export async function updateProfile(payload: {
  username: string
  avatar_url?: string | null
}): Promise<User> {
  const response = await client.put('/api/v1/auth/profile', payload)
  return response.data
}

export async function changePassword(payload: {
  current_password: string
  new_password: string
}): Promise<void> {
  await client.put('/api/v1/auth/password', payload)
}
