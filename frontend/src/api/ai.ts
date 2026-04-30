import client from './client'
import { getUserTimezone } from '@/utils/datetime'
import type { AiPlanningRequest, AiPlanningResponse } from '@/types/ai'

export async function createAiPlan(
  payload: Omit<AiPlanningRequest, 'timezone'> & { timezone?: string }
): Promise<AiPlanningResponse> {
  const response = await client.post(
    '/api/v1/ai/plan',
    {
      ...payload,
      timezone: payload.timezone || getUserTimezone(),
    },
    {
      timeout: 90000,
    }
  )

  return response.data
}
