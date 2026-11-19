import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { createHoliday, deleteHoliday, fetchHolidays } from './api'

export function useHolidays(year: number) {
  return useQuery({
    queryKey: ['holidays', year],
    queryFn: ({ signal }) => fetchHolidays(year, signal),
    placeholderData: keepPreviousData,
  })
}

/** Ngày lễ quyết định ngày nào phải check-in và cách tính ngày nghỉ phép nên làm mới cả hai. */
function useRefreshAfterHolidayChange() {
  const queryClient = useQueryClient()
  return () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: ['holidays'] }),
      queryClient.invalidateQueries({ queryKey: ['checkins'] }),
      queryClient.invalidateQueries({ queryKey: ['leave-preview'] }),
    ])
}

export function useCreateHoliday() {
  const refresh = useRefreshAfterHolidayChange()
  return useMutation({ mutationFn: createHoliday, onSuccess: refresh })
}

export function useDeleteHoliday() {
  const refresh = useRefreshAfterHolidayChange()
  return useMutation({ mutationFn: deleteHoliday, onSuccess: refresh })
}
