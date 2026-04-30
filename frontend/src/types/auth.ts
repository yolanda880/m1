export interface User {
  id: string
  email: string
  username: string
  avatar_url?: string | null
  created_at: string
}

export interface AuthResponse {
  access_token: string
  token_type: 'bearer'
  user: User
}
