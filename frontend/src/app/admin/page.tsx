"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import RoleGuard from "@/components/RoleGuard";
import Navbar from "@/components/Navbar";

interface Stats {
  total_teachers: number;
  total_classrooms: number;
  total_students: number;
  total_grade_entries: number;
}

interface User {
  id: number;
  full_name: string;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export default function AdminPage() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [users, setUsers] = useState<User[]>([]);

  useEffect(() => {
    api.get("/admin/stats").then((r) => setStats(r.data)).catch(() => {});
    api.get("/admin/users").then((r) => setUsers(r.data)).catch(() => {});
  }, []);

  const toggleUser = async (userId: number) => {
    await api.put(`/admin/users/${userId}/deactivate`);
    const res = await api.get("/admin/users");
    setUsers(res.data);
  };

  return (
    <RoleGuard role="admin">
      <Navbar />
      <div className="p-6 max-w-5xl mx-auto">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Admin Panel</h1>

        {stats && (
          <div className="grid grid-cols-4 gap-4 mb-8">
            <div className="bg-white rounded-lg border border-gray-200 p-4">
              <p className="text-3xl font-bold text-blue-600">{stats.total_teachers}</p>
              <p className="text-xs text-gray-500">Teachers</p>
            </div>
            <div className="bg-white rounded-lg border border-gray-200 p-4">
              <p className="text-3xl font-bold text-green-600">{stats.total_classrooms}</p>
              <p className="text-xs text-gray-500">Classrooms</p>
            </div>
            <div className="bg-white rounded-lg border border-gray-200 p-4">
              <p className="text-3xl font-bold text-purple-600">{stats.total_students}</p>
              <p className="text-xs text-gray-500">Students</p>
            </div>
            <div className="bg-white rounded-lg border border-gray-200 p-4">
              <p className="text-3xl font-bold text-orange-600">{stats.total_grade_entries}</p>
              <p className="text-xs text-gray-500">Grade Entries</p>
            </div>
          </div>
        )}

        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Teachers</h2>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-2 px-3 font-medium text-gray-600">Name</th>
                <th className="text-left py-2 px-3 font-medium text-gray-600">Email</th>
                <th className="text-left py-2 px-3 font-medium text-gray-600">Role</th>
                <th className="text-left py-2 px-3 font-medium text-gray-600">Status</th>
                <th className="text-left py-2 px-3 font-medium text-gray-600">Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id} className="border-b border-gray-100">
                  <td className="py-2 px-3">{u.full_name}</td>
                  <td className="py-2 px-3">{u.email}</td>
                  <td className="py-2 px-3 capitalize">{u.role}</td>
                  <td className="py-2 px-3">
                    <span className={`px-2 py-0.5 rounded-full text-xs ${u.is_active ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"}`}>
                      {u.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                  <td className="py-2 px-3">
                    <button onClick={() => toggleUser(u.id)} className="text-xs text-blue-600 hover:underline">
                      {u.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </RoleGuard>
  );
}
