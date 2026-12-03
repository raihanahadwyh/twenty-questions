export interface Me {
  email: string
  username: string
  player_id: string
  joined: string
}

export interface Line {
  who: 'you' | 'host'
  text: string
}

export interface Game {
  game_id: string
  category: string
  history: Line[]
  used: number
  max: number
  remaining: number
  status: 'active' | 'won' | 'lost' | 'abandoned'
  hinted: boolean
  hint_ready: boolean
  score: number
  answer: string | null
  message: string | null
}

export interface GameSummary {
  game_id: string
  category: string
  status: Game['status']
  used: number
  score: number
  started_at: string
  completed_at: string | null
  answer: string | null
}

export interface Stats {
  games_played: number
  wins: number
  losses: number
  abandoned: number
  active: number
  win_rate: number
  avg_moves: number | null
  points: number
  rank: number | null
}

export interface BoardRow {
  rank: number
  player_id: string
  username: string
  games_played: number
  wins: number
  win_rate: number
  avg_moves: number | null
  points: number
}

export interface Rules {
  max_questions: number
  hint_after: number
  max_line: number
  win_points: number
  bonus_per_unused: number
  categories: string[]
}
