<template>
  <div class="dashboard-page admin-records">
    <header class="dashboard-heading">
      <div>
        <h1>Companies</h1>
        <p class="dashboard-intro">Manage recruiting partners and registration approvals.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/admin/dashboard">Back to overview</RouterLink>
    </header>

    <div v-if="loading" class="view-state" role="status">Loading companies.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>
    <DataTable v-else class="admin-register" title="Companies" :columns="columns" :rows="companies">
      <template #approval_status="{ row }">
          <span class="status-badge" :class="`status-${row.approval_status.toLowerCase()}`">{{ row.approval_status.charAt(0) + row.approval_status.slice(1).toLowerCase() }}</span>
        </template>
        <template #is_blacklisted="{ row }">
          <span class="badge" :class="row.is_blacklisted ? 'bg-danger' : 'bg-success'">{{ row.is_blacklisted ? 'Blacklisted' : 'Active' }}</span>
        </template>
      <template #actions="{ row }">
        <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/company/${row.id}`">View</RouterLink>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import "./admin-records.css"
import { onMounted, ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'

const companies = ref([])
const loading = ref(true)
const loadError = ref('')
const columns = [
  { key: 'name', label: 'Company' },
  { key: 'email', label: 'Email' },
  { key: 'approval_status', label: 'Approval' },
  { key: 'is_blacklisted', label: 'Account status' },
  { key: 'actions', label: 'Actions' },
]

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    companies.value = (await api.get('/admin/companies')).data.companies || []
  } catch {
    loadError.value = 'Unable to load companies.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>
