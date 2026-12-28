<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>Search opportunities</h1>
        <p class="dashboard-intro">Find jobs by title, company, position or required skills.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/student/jobs">Browse all jobs</RouterLink>
    </header>
    <form class="filter-bar search-workspace" @submit.prevent="search">
      <label>
        <span>Search jobs</span>
        <input v-model.trim="query" type="search" class="form-control" placeholder="Job title, company or skill" required>
      </label>
      <button class="btn btn-primary text-nowrap" type="submit" :disabled="loading || !query">Search</button>
    </form>
    <div v-if="loading" class="view-state" role="status">Searching jobs.</div>
    <div v-else-if="error" class="view-state" role="alert">{{ error }}</div>
    <DataTable v-else-if="searched" title="Job posts" :columns="columns" :rows="jobs">
      <template #actions="{ row }">
        <RouterLink class="btn btn-sm btn-outline-primary" :to="`/student/job/${row.id}`">View</RouterLink>
      </template>
    </DataTable>
    <div v-else class="view-state">Enter a title, company or skill to find matching opportunities.</div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'

const query = ref('')
const jobs = ref([])
const loading = ref(false)
const searched = ref(false)
const error = ref('')
const columns = [
  { key: 'title', label: 'Job title' },
  { key: 'company_name', label: 'Company' },
  { key: 'position', label: 'Position' },
  { key: 'actions', label: 'Actions' },
]

async function search() {
  if (loading.value || !query.value) return
  loading.value = true
  error.value = ''
  try {
    jobs.value = (await api.get('/student/search', { params: { query: query.value } })).data.job_posts || []
    searched.value = true
  } catch {
    error.value = 'Unable to search for jobs. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.search-workspace { display:flex; flex-wrap:wrap; align-items:flex-end; gap:var(--space-md); padding:var(--space-lg); border:1px solid var(--color-rule); background:var(--color-paper-2); border-radius:var(--radius-card); }
.search-workspace label { flex:1; min-width:min(100%,16rem); }
.search-workspace label span { display:block; margin-bottom:var(--space-xs); }
</style>
