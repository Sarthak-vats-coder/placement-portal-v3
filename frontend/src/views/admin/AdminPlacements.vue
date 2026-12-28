<template>
  <div class="dashboard-page admin-records">
    <header class="dashboard-heading">
      <div>
        <h1>Placements</h1>
        <p class="dashboard-intro">Track confirmed employment and joining dates.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/admin/dashboard">Back to overview</RouterLink>
    </header>

    <div v-if="loading" class="view-state" role="status">Loading placements.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>
    <DataTable v-else class="admin-register" title="Placements" :columns="columns" :rows="placements">
      
      <template #actions="{ row }">
        <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/placement/${row.id}`">View</RouterLink>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import "./admin-records.css"
import { onMounted, ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'

const placements = ref([])
const loading = ref(true)
const loadError = ref('')
const columns = [
  { key: 'student_name', label: 'Student' },
  { key: 'company_name', label: 'Company' },
  { key: 'position', label: 'Position' },
  { key: 'salary', label: 'Salary' },
  { key: 'joining_date', label: 'Joining date' },
  { key: 'actions', label: 'Actions' },
]

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    placements.value = (await api.get('/admin/placements')).data.placements || []
  } catch {
    loadError.value = 'Unable to load placements.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>
