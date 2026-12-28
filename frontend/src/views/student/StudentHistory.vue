<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>My applications</h1>
        <p class="dashboard-intro">Track your submitted applications and recruitment progress.</p>
      </div>
      <button class="btn btn-outline-primary text-nowrap" :disabled="exporting || loading || !!loadError || !applications.length" @click="exportCSV">
        <i class="bi bi-file-earmark-arrow-down me-2" aria-hidden="true"></i>
        {{ exporting ? 'Preparing export.' : 'Export CSV' }}
      </button>
    </header>

    <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
    <p v-if="exportError" class="alert alert-danger" role="alert">{{ exportError }}</p>

    <div v-if="loading" class="view-state" role="status">Loading applications.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>

    <template v-else>
      <div class="filter-bar history-filters">
        <label>
          <span>Filter by status</span>
          <select v-model="statusFilter" class="form-select">
            <option value="">All statuses</option>
            <option v-for="(label, status) in statusLabels" :key="status" :value="status">{{ label }}</option>
          </select>
        </label>
        <p role="status">{{ filteredApplications.length }} results</p>
      </div>

      <DataTable title="Applications" :columns="columns" :rows="filteredApplications">
        <template #status="{ row }">
          <span class="status-badge" :class="`status-${row.status.toLowerCase()}`">{{ statusLabels[row.status] || row.status }}</span>
        </template>
        <template #application_date="{ row }">{{ formatDate(row.application_date) }}</template>
        
        <template #actions="{ row }">
          <RouterLink class="btn btn-sm btn-outline-primary" :to="`/student/application/${row.id}`">View</RouterLink>
        </template>
      </DataTable>

      <div v-if="!applications.length" class="view-state">
        <RouterLink class="btn btn-outline-primary" to="/student/jobs">Browse jobs</RouterLink>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'

const loading = ref(true)
const loadError = ref('')
const exporting = ref(false)
const exportError = ref('')
const message = ref('')
const applications = ref([])
const statusFilter = ref('')

const statusLabels = {
  APPLIED: 'Applied',
  SHORTLISTED: 'Shortlisted',
  INTERVIEW_SCHEDULED: 'Interview scheduled',
  SELECTED: 'Selected',
  PLACED: 'Placed',
  REJECTED: 'Rejected',
}
const columns = [
  { key: 'job_title', label: 'Job title' },
  { key: 'company_name', label: 'Company' },
  { key: 'job_position', label: 'Position' },
  { key: 'status', label: 'Status' },
  { key: 'application_date', label: 'Applied' },
  { key: 'actions', label: 'Actions' },
]
const filteredApplications = computed(() => applications.value.filter(
  application => !statusFilter.value || application.status === statusFilter.value
))

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(date)
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    applications.value = (await api.get('/student/history')).data.applications || []
  } catch {
    loadError.value = 'Unable to load applications.'
  } finally {
    loading.value = false
  }
}

async function exportCSV() {
  if (exporting.value) return
  exporting.value = true
  exportError.value = ''
  message.value = ''
  try {
    const { data } = await api.post('/student/export-csv')
    if (data.download_url) {
      const response = await api.get(data.download_url, { responseType: 'blob' })
      const url = URL.createObjectURL(response.data)
      const link = document.createElement('a')
      link.href = url
      link.download = 'application-history.csv'
      document.body.appendChild(link)
      link.click()
      link.remove()
      setTimeout(() => URL.revokeObjectURL(url), 1000)
      message.value = 'CSV downloaded.'
    } else {
      message.value = data.message || 'CSV export queued. Check your email for the download link.'
    }
  } catch {
    exportError.value = 'Unable to export applications. Please try again.'
  } finally {
    exporting.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.history-filters { padding:var(--space-md) var(--space-lg); border-block:1px solid var(--color-rule); display:flex; justify-content:space-between; align-items:flex-end; }
.history-filters label { min-width:min(100%,15rem); }
.history-filters p { color:var(--color-cool); font-family:var(--font-outlier); font-variant-numeric:tabular-nums; margin-bottom:var(--space-xs); font-size:var(--text-sm); }
</style>
