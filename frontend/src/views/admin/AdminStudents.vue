<template>
  <div class="dashboard-page admin-records">
    <header class="dashboard-heading">
      <div>
        <h1>Students</h1>
        <p class="dashboard-intro">Review registered students and their account status.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/admin/dashboard">Back to overview</RouterLink>
    </header>

    <div v-if="loading" class="view-state" role="status">Loading students.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>
    <DataTable v-else class="admin-register" title="Students" :columns="columns" :rows="students">
      <template #is_blacklisted="{ row }">
          <span class="badge" :class="row.is_blacklisted ? 'bg-danger' : 'bg-success'">
            {{ row.is_blacklisted ? 'Blacklisted' : 'Active' }}
          </span>
        </template>
      <template #actions="{ row }">
        <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/students/${row.id}`">View</RouterLink>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import "./admin-records.css"
import { onMounted, ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'

const students = ref([])
const loading = ref(true)
const loadError = ref('')
const columns = [
  { key: 'name', label: 'Student' },
  { key: 'email', label: 'Email' },
  { key: 'is_blacklisted', label: 'Status' },
  { key: 'actions', label: 'Actions' },
]

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    students.value = (await api.get('/admin/students')).data.students || []
  } catch {
    loadError.value = 'Unable to load students.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>
