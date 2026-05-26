import api from "@/lib/api";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";

export function useStudents(classroomId: number) {
  return useQuery({
    queryKey: ["students", classroomId],
    queryFn: async () => (await api.get(`/classrooms/${classroomId}/students`)).data,
    enabled: !!classroomId,
  });
}

export function useStudentAnalytics(studentId: number) {
  return useQuery({
    queryKey: ["studentAnalytics", studentId],
    queryFn: async () => (await api.get(`/analytics/student/${studentId}`)).data,
    enabled: !!studentId,
  });
}

export function useCreateStudent(classroomId: number) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (data: { student_name: string; roll_number?: string; gender?: string }) =>
      (await api.post(`/classrooms/${classroomId}/students`, data)).data,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["students", classroomId] }),
  });
}

export function useStudentNotes(studentId: number) {
  return useQuery({
    queryKey: ["notes", studentId],
    queryFn: async () => (await api.get(`/notes/student/${studentId}`)).data,
    enabled: !!studentId,
  });
}

export function useAddNote() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (data: { student_id: number; content: string; note_type: string }) =>
      (await api.post("/notes", data)).data,
    onSuccess: (_, vars) => qc.invalidateQueries({ queryKey: ["notes", vars.student_id] }),
  });
}
