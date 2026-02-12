import dayjs from 'dayjs'

export function formatDate(date: string | Date | undefined): string {
  if (!date) return ''
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

export function formatDateOnly(date: string | Date | undefined): string {
  if (!date) return ''
  return dayjs(date).format('YYYY-MM-DD')
}

export function formatTime(date: string | Date | undefined): string {
  if (!date) return ''
  return dayjs(date).format('HH:mm')
}

export function formatDuration(startDate: string | Date, endDate: string | Date): string {
  const start = dayjs(startDate)
  const end = dayjs(endDate)
  const diffMinutes = end.diff(start, 'minute')

  if (diffMinutes < 60) {
    return `${diffMinutes}分钟`
  }

  const hours = Math.floor(diffMinutes / 60)
  const minutes = diffMinutes % 60

  if (minutes === 0) {
    return `${hours}小时`
  }

  return `${hours}小时${minutes}分钟`
}

export function isOverdue(dueDate: string | undefined, completed: boolean, hasRepeat: boolean): boolean {
  if (!dueDate || completed || hasRepeat) return false
  return dayjs(dueDate).isBefore(dayjs())
}

export function getRepeatDisplay(repeat: { type: string; weekdays?: number[] } | undefined): string {
  if (!repeat || repeat.type === 'none') return ''

  if (repeat.type === 'daily') {
    return '每天'
  }

  if (repeat.type === 'weekly' && repeat.weekdays) {
    const weekdayLabels = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    const days = repeat.weekdays.map(d => weekdayLabels[d]).join('、')
    return `每周${days}`
  }

  return ''
}

export function getUserTimezone(): string {
  const offset = -new Date().getTimezoneOffset()
  const hours = Math.floor(Math.abs(offset) / 60)
  const minutes = Math.abs(offset) % 60
  const sign = offset >= 0 ? '+' : '-'
  return `${sign}${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}`
}
