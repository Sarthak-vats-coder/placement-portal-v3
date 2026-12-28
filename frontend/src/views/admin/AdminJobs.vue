<template>
  <div class="dashboard-page admin-records">
    <header class="dashboard-heading">
      <div>
        <h1>Job posts</h1>
        <p class="dashboard-intro">Review openings submitted by recruiting companies.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/admin/dashboard">Back to overview</RouterLink>
    </header>

    <div v-if="loading" class="view-state" role="status">Loading job posts.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>
    <DataTable v-else class="admin-register" title="Job posts" :columns="columns" :rows="jobs">
      <template #active_status="{ row }">
          <span class="badge" :class="row.active_status ? 'bg-success' : 'bg-secondary'">{{ row.active_status ? 'Active' : 'Closed' }}</span>
        </template>
        <template #approval_status="{ row }">
          <span class="status-badge" :class="`status-${row.approval_status.toLowerCase()}`">{{ row.approval_status.charAt(0) + row.approval_status.slice(1).toLowerCase() }}</span>
        </template>
      <template #actions="{ row }">
        <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/job/${row.id}`">View</RouterLink>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import "./admin-records.css"
import { onMounted, ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'

const jobs = ref([])
const loading = ref(true)
const loadError = ref('')
const columns = [
  { key: 'title', label: 'Job title' },
  { key: 'company_name', label: 'Company' },
  { key: 'position', label: 'Position' },
  { key: 'active_status', label: 'Status' },
  { key: 'approval_status', label: 'Approval' },
  { key: 'actions', label: 'Actions' },
]

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    jobs.value = (await api.get('/admin/jobs')).data.job_posts || []
  } catch {
    loadError.value = 'Unable to load job posts.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>
