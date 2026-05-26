import api from "@/lib/api";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";

export function useClassrooms() {
  return useQuery({
    queryKey: ["classrooms"],
    queryFn: async () => (await api.get("/classrooms")).data,
  });
}

export function useClassroom(id: number) {
  return useQuery({
    queryKey: ["classroom", id],
    queryFn: async () => (await api.get(`/classrooms/${id}`)).data,
    enabled: !!id,
  });
}

export function useClassAnalytics(id: number) {
  return useQuery({
    queryKey: ["classAnalytics", id],
    queryFn: async () => (await api.get(`/analytics/class/${id}`)).data,
    enabled: !!id,
  });
}

export function useCreateClassroom() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (data: { name: string; academic_year?: string; grade_level?: string }) =>
      (await api.post("/classrooms", data)).data,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["classrooms"] }),
  });
}

export function useDeleteClassroom() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: number) => await api.delete(`/classrooms/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["classrooms"] }),
  });
}

export function useSubjects(classroomId: number) {
  return useQuery({
    queryKey: ["subjects", classroomId],
    queryFn: async () => (await api.get(`/classrooms/${classroomId}/subjects`)).data,
    enabled: !!classroomId,
  });
}

export function useCreateSubject(classroomId: number) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (data: { name: string; max_marks?: number }) =>
      (await api.post(`/classrooms/${classroomId}/subjects`, data)).data,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["subjects", classroomId] }),
  });
}

export function useAtRisk(classroomId: number) {
  return useQuery({
    queryKey: ["atRisk", classroomId],
    queryFn: async () => (await api.get(`/analytics/class/${classroomId}/at-risk`)).data,
    enabled: !!classroomId,
  });
}

export function useDistribution(classroomId: number, subjectId: number) {
  return useQuery({
    queryKey: ["distribution", classroomId, subjectId],
    queryFn: async () => (await api.get(`/analytics/class/${classroomId}/distribution/${subjectId}`)).data,
    enabled: !!classroomId && !!subjectId,
  });
}
